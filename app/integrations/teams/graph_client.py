from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from urllib import error, parse, request

from app.config import get_settings


@dataclass(frozen=True)
class TeamsGraphConfig:
    tenant_id: str
    client_id: str
    client_secret: str
    online_meeting_user_id: str
    scope: str = "https://graph.microsoft.com/.default"

    @property
    def is_configured(self) -> bool:
        return all(
            [
                self.tenant_id,
                self.client_id,
                self.client_secret,
                self.online_meeting_user_id,
            ]
        )


def get_teams_graph_config() -> TeamsGraphConfig:
    settings = get_settings()
    return TeamsGraphConfig(
        tenant_id=settings["teams_tenant_id"],
        client_id=settings["teams_client_id"],
        client_secret=settings["teams_client_secret"],
        online_meeting_user_id=settings["teams_online_meeting_user_id"],
        scope=settings["teams_graph_scope"],
    )


def _token_request_body(config: TeamsGraphConfig) -> bytes:
    payload = {
        "client_id": config.client_id,
        "client_secret": config.client_secret,
        "scope": config.scope,
        "grant_type": "client_credentials",
    }
    return parse.urlencode(payload).encode("utf-8")


@lru_cache(maxsize=1)
def get_graph_access_token() -> str:
    config = get_teams_graph_config()
    if not config.is_configured:
        raise RuntimeError("Teams Graph config is incomplete")

    token_url = f"https://login.microsoftonline.com/{config.tenant_id}/oauth2/v2.0/token"
    req = request.Request(
        token_url,
        data=_token_request_body(config),
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )

    with request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
        token = payload.get("access_token")
        if not token:
            raise RuntimeError("Graph token response did not include access_token")
        return token


def _graph_request(method: str, url: str, body: dict | None = None) -> dict:
    token = get_graph_access_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = request.Request(url, data=data, headers=headers, method=method)
    with request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def create_online_meeting(subject: str, start: str | None = None, end: str | None = None) -> dict:
    config = get_teams_graph_config()
    if not config.is_configured:
        raise RuntimeError("Teams Graph config is incomplete")

    body = {"subject": subject}
    if start:
        body["startDateTime"] = start
    if end:
        body["endDateTime"] = end

    url = f"https://graph.microsoft.com/v1.0/users/{config.online_meeting_user_id}/onlineMeetings"
    try:
        return _graph_request("POST", url, body)
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8") if exc.fp else str(exc)
        raise RuntimeError(f"Graph create meeting failed: {detail}") from exc


def build_bot_manifest_hints() -> dict:
    settings = get_settings()
    return {
        "bot_app_id": settings["teams_bot_app_id"],
        "webhook_url": settings["teams_webhook_url"],
        "tenant_id": settings["teams_tenant_id"],
    }
