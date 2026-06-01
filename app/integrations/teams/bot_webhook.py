from __future__ import annotations


def inspect_incoming_call_notification(payload: dict) -> dict:
    if not payload:
        return {
            "mode": "legacy_or_empty",
            "action": "return_204_and_wait_for_graph_callback",
        }

    if "value" in payload or "notifications" in payload or "@odata.type" in payload:
        return {
            "mode": "graph_notification",
            "action": "accepted",
        }

    return {
        "mode": "legacy_or_unknown",
        "action": "return_204_and_wait_for_graph_callback",
    }
