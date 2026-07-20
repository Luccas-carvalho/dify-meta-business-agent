from core.resources import Resources
from tests.conftest import FakeClient


def call(fc):
    return fc.calls[-1]


def test_check_eligibility():
    fc = FakeClient(return_value={"is_eligible": True})
    assert Resources(fc).check_eligibility() == {"is_eligible": True}
    assert call(fc) == {"method": "GET", "path": "agent_eligibility", "body": None, "query": None}


def test_start_onboarding_default_channel():
    fc = FakeClient()
    Resources(fc).start_onboarding()
    assert call(fc)["method"] == "POST"
    assert call(fc)["path"] == "agent_onboarding"
    assert call(fc)["query"] == {"channel": "whatsapp"}


def test_list_skills_without_agent_id_has_no_query():
    fc = FakeClient()
    Resources(fc).list_skills()
    assert call(fc) == {"method": "GET", "path": "agent_config/skills", "body": None, "query": None}


def test_list_skills_with_agent_id():
    fc = FakeClient()
    Resources(fc).list_skills(agent_id="A1")
    assert call(fc)["query"] == {"agent_id": "A1"}


def test_create_skill_maps_body():
    fc = FakeClient()
    Resources(fc).create_skill({"title": "t", "skill": "s", "junk": 1})
    assert call(fc)["method"] == "POST"
    assert call(fc)["path"] == "agent_config/skills"
    assert call(fc)["body"] == {"title": "t", "skill": "s"}


def test_update_skill_path_and_body():
    fc = FakeClient()
    Resources(fc).update_skill("SK1", {"skill": "new"})
    assert call(fc)["method"] == "PUT"
    assert call(fc)["path"] == "agent_config/skills/SK1"
    assert call(fc)["body"] == {"skill": "new"}


def test_delete_skill():
    fc = FakeClient()
    Resources(fc).delete_skill("SK1")
    assert call(fc) == {"method": "DELETE", "path": "agent_config/skills/SK1", "body": None, "query": None}


def test_get_business_info():
    fc = FakeClient()
    Resources(fc).get_business_info()
    assert call(fc)["method"] == "GET"
    assert call(fc)["path"] == "agent_config/business_info"


def test_update_business_info_maps_body():
    fc = FakeClient()
    Resources(fc).update_business_info({"description": "d", "email": "a@b.com"})
    assert call(fc)["method"] == "PUT"
    assert call(fc)["path"] == "agent_config/business_info"
    assert call(fc)["body"] == {"description": "d", "contact_info": {"email": "a@b.com"}}


def test_create_faq():
    fc = FakeClient()
    Resources(fc).create_faq("q?", "a.")
    assert call(fc)["method"] == "POST"
    assert call(fc)["path"] == "agent_config/faq"
    assert call(fc)["body"] == {"question": "q?", "answer": "a."}


def test_get_settings():
    fc = FakeClient()
    Resources(fc).get_settings()
    assert call(fc) == {"method": "GET", "path": "agent_config/settings", "body": None, "query": None}


def test_update_settings_maps_body():
    fc = FakeClient()
    Resources(fc).update_settings({"rollout_enabled": True})
    assert call(fc)["method"] == "PUT"
    assert call(fc)["path"] == "agent_config/settings"
    assert call(fc)["body"] == {"rollout": {"enabled": True}}


def test_run_agent_test_without_conversation():
    fc = FakeClient()
    Resources(fc).run_agent_test("hi")
    assert call(fc)["method"] == "POST"
    assert call(fc)["path"] == "agent_test"
    assert call(fc)["body"] == {"user_msg": "hi"}


def test_run_agent_test_with_conversation():
    fc = FakeClient()
    Resources(fc).run_agent_test("hi", conversation_id="C1")
    assert call(fc)["body"] == {"user_msg": "hi", "conversation_id": "C1"}


def test_release_thread_control_uses_root_relative_path():
    fc = FakeClient(phone_number_id="PNID")
    Resources(fc).release_thread_control("5511999999999")
    assert call(fc)["method"] == "POST"
    assert call(fc)["path"] == "~/business/whatsapp/phone_numbers/PNID/thread_control"
    assert call(fc)["body"] == {
        "messaging_product": "whatsapp", "action": "release", "to": "5511999999999",
    }


def test_resources_from_credentials_builds_client():
    from core import resources_from_credentials
    r = resources_from_credentials({
        "access_token": "TOK", "phone_number_id": "PNID",
    })
    assert r.client.access_token == "TOK"
    assert r.client.phone_number_id == "PNID"
    assert r.client.api_version == "2.0.0"
    assert r.client.base_url == "https://api.facebook.com"


def test_resources_from_credentials_respects_overrides():
    from core import resources_from_credentials
    r = resources_from_credentials({
        "access_token": "T", "phone_number_id": "P",
        "api_version": "1.0.0", "base_url": "https://mock.local/",
    })
    assert r.client.api_version == "1.0.0"
    assert r.client.base_url == "https://mock.local"
