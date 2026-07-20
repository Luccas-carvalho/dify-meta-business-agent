"""Domain -> Meta payload mappers. Mirrors ezchat BizAI Mappers (whitelist + shape)."""

SKILL_FIELDS = ("title", "description", "skill")


def map_skill(payload):
    """agent_config/skills: v2 field is `skill` (not `instruction`)."""
    return {k: payload[k] for k in SKILL_FIELDS if payload.get(k) is not None}


def map_business_info(payload):
    """agent_config/business_info (full-replace PUT). Nests contact_info."""
    out = {}
    if payload.get("description"):
        out["description"] = payload["description"]
    contact = {}
    for key in ("email", "hours_of_operation", "address"):
        if payload.get(key):
            contact[key] = payload[key]
    if contact:
        out["contact_info"] = contact
    return out


def map_settings(payload):
    """agent_config/settings: nested rollout/handoff/followup + ai_audience."""
    out = {}
    if payload.get("rollout_enabled") is not None:
        out["rollout"] = {"enabled": bool(payload["rollout_enabled"])}

    handoff = {}
    if payload.get("handoff_enabled") is not None:
        handoff["enabled"] = bool(payload["handoff_enabled"])
    if payload.get("handoff_message"):
        handoff["message"] = payload["handoff_message"]
    if handoff:
        out["handoff"] = handoff

    followup = {}
    if payload.get("followup_enabled") is not None:
        followup["enabled"] = bool(payload["followup_enabled"])
    if payload.get("followup_interval_seconds") is not None:
        followup["followup_interval_in_seconds"] = int(payload["followup_interval_seconds"])
    if payload.get("followup_message"):
        followup["message"] = payload["followup_message"]
    if followup:
        out["followup"] = followup

    if payload.get("ai_audience"):
        out["ai_audience"] = payload["ai_audience"]
    return out
