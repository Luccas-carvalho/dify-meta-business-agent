import json
import pytest
import requests

from core.client import MetaBusinessAgentClient
from core.errors import (
    ApiError, ClientError, RateLimitError, TransportError, InvalidResponseError,
)
from tests.conftest import FakeResponse, FakeSession


def make(session, api_version="2.0.0"):
    return MetaBusinessAgentClient(
        access_token="TOK", phone_number_id="PNID",
        api_version=api_version, base_url="https://api.facebook.com",
        session=session,
    )


def test_build_url_normal():
    c = make(FakeSession())
    assert c._build_url("agent_config/skills") == "https://api.facebook.com/PNID/agent_config/skills"


def test_build_url_root_relative_skips_phone_number_id():
    c = make(FakeSession())
    assert c._build_url("~/business/whatsapp/phone_numbers/PNID/thread_control") == \
        "https://api.facebook.com/business/whatsapp/phone_numbers/PNID/thread_control"


def test_headers_include_bearer_and_api_version():
    s = FakeSession(FakeResponse(json_body={"ok": True}))
    make(s).request("GET", "agent_eligibility")
    h = s.calls[0]["headers"]
    assert h["Authorization"] == "Bearer TOK"
    assert h["X-API-Version"] == "2.0.0"
    assert h["Accept"] == "application/json"
    assert "Content-Type" not in h  # GET, no body


def test_post_sends_content_type_and_empty_body_as_object():
    s = FakeSession(FakeResponse(json_body={"ok": True}))
    make(s).request("POST", "agent_test", body=None)
    assert s.calls[0]["headers"]["Content-Type"] == "application/json"
    assert s.calls[0]["data"] == "{}"  # empty POST body => {} not []


def test_post_serializes_body():
    s = FakeSession(FakeResponse(json_body={"ok": True}))
    make(s).request("POST", "agent_config/skills", body={"skill": "x"})
    assert json.loads(s.calls[0]["data"]) == {"skill": "x"}


def test_query_params_forwarded():
    s = FakeSession(FakeResponse(json_body={"ok": True}))
    make(s).request("GET", "agent_onboarding", query={"channel": "whatsapp"})
    assert s.calls[0]["params"] == {"channel": "whatsapp"}


def test_200_returns_parsed_json():
    s = FakeSession(FakeResponse(json_body={"is_eligible": True}))
    assert make(s).request("GET", "agent_eligibility") == {"is_eligible": True}


def test_204_returns_empty_dict():
    s = FakeSession(FakeResponse(status_code=204, text=""))
    assert make(s).request("DELETE", "agent_config/skills/1") == {}


def test_429_raises_rate_limit():
    s = FakeSession(FakeResponse(status_code=429, json_body={"error": {"message": "slow down"}}))
    with pytest.raises(RateLimitError):
        make(s).request("GET", "agent_eligibility")


def test_4xx_raises_client_error_with_status():
    s = FakeSession(FakeResponse(status_code=400, json_body={"error": {"message": "bad"}}))
    with pytest.raises(ClientError) as ei:
        make(s).request("GET", "agent_eligibility")
    assert ei.value.status_code == 400


def test_5xx_raises_api_error():
    s = FakeSession(FakeResponse(status_code=500, text="Internal Server Error"))
    with pytest.raises(ApiError):
        make(s).request("GET", "agent_eligibility")


def test_non_json_2xx_raises_invalid_response():
    s = FakeSession(FakeResponse(status_code=200, text="<html>nope</html>"))
    with pytest.raises(InvalidResponseError):
        make(s).request("GET", "agent_eligibility")


def test_network_failure_raises_transport_error():
    s = FakeSession(exc=requests.ConnectionError("boom"))
    with pytest.raises(TransportError):
        make(s).request("GET", "agent_eligibility")
