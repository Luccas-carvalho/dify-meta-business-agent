from core.mappers import map_skill, map_business_info, map_settings


def test_map_skill_whitelists_and_drops_none():
    out = map_skill({"title": "T", "description": "D", "skill": "body", "junk": 1, "empty": None})
    assert out == {"title": "T", "description": "D", "skill": "body"}


def test_map_business_info_nests_contact():
    out = map_business_info({
        "description": "We sell shoes",
        "email": "a@b.com",
        "hours_of_operation": "9-5",
        "address": "Main St",
        "junk": "x",
    })
    assert out == {
        "description": "We sell shoes",
        "contact_info": {"email": "a@b.com", "hours_of_operation": "9-5", "address": "Main St"},
    }


def test_map_business_info_omits_empty_contact():
    assert map_business_info({"description": "d"}) == {"description": "d"}


def test_map_settings_builds_nested_objects():
    out = map_settings({
        "rollout_enabled": True,
        "handoff_enabled": True,
        "handoff_message": "hold on",
        "followup_enabled": False,
        "followup_interval_seconds": 3600,
        "followup_message": "still there?",
        "ai_audience": "ALLOWLISTED_ONLY",
    })
    assert out == {
        "rollout": {"enabled": True},
        "handoff": {"enabled": True, "message": "hold on"},
        "followup": {"enabled": False, "followup_interval_in_seconds": 3600, "message": "still there?"},
        "ai_audience": "ALLOWLISTED_ONLY",
    }


def test_map_settings_omits_unset_groups():
    assert map_settings({"rollout_enabled": True}) == {"rollout": {"enabled": True}}
