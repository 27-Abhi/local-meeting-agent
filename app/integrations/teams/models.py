from pydantic import BaseModel, Field


class TeamsBotConfig(BaseModel):
    tenant_id: str | None = None
    client_id: str | None = None
    client_secret: str | None = None
    bot_app_id: str | None = None
    bot_app_password: str | None = None
    service_url: str | None = None
    graph_scopes: list[str] = Field(default_factory=list)
