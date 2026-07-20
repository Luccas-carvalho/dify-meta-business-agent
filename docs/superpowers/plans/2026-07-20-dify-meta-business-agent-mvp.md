# Meta Business Agent — Dify Tool Provider (MVP) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship a Dify tool-provider plugin that wraps Meta's Business Agent (WhatsApp, v2) config/operate API, mirroring ezchat's `Integrations/BizAI/` client, with ~13 MVP tools.

**Architecture:** A framework-agnostic `core/` package (HTTP client + resources + mappers + errors, pure Python, no Dify imports) wrapped by thin Dify tool classes. Isolation makes a later n8n TS port a straight re-expression. All business logic lives in the tested `core/`; tools are 10-line adapters.

**Tech Stack:** Python 3.12, `dify_plugin~=0.10.0` SDK, `requests`, `pytest` (for `core/` only). Packaged as `.difypkg`.

**Source of truth:** `/Users/luccas/Documents/ezchat/admin-back/app/Integrations/BizAI/` (BizAiApiBridge, Resources, Mappers) + Meta docs `developers.facebook.com/documentation/meta-business-agent/reference/`. Spec: `docs/superpowers/specs/2026-07-20-dify-meta-business-agent-design.md`.

**Testing note:** The live Meta API is capability-gated and cannot be reached. Validation = exhaustive unit tests on the pure `core/` (fake HTTP transport) + fidelity to ezchat. Tool `.py` files are deliberately thin (untestable SDK-runtime glue), so correctness lives in `core/`. Plugin is labeled experimental/unverified.

**Git:** Repo already initialized at `/Users/luccas/Documents/Github/dify-meta-business-agent`, branch `feat/mvp-tool-provider`. **All commits: NO co-author line, author = Luccas only.** `commit.gpgsign` is disabled locally in Task 1.

---

## File Structure

```
dify-meta-business-agent/
├── manifest.yaml                       # plugin manifest (type: plugin, category tool)
├── main.py                             # Plugin(DifyPluginEnv()).run()
├── requirements.txt                    # dify_plugin~=0.10.0, requests
├── .env.example                        # remote-debug template
├── .gitignore                          # .env, __pycache__, *.difypkg, .venv
├── _assets/
│   └── icon.svg                        # monochrome placeholder (no emoji)
├── core/                               # PURE — no `dify_plugin` imports
│   ├── __init__.py                     # resources_from_credentials()
│   ├── errors.py                       # exception hierarchy
│   ├── client.py                       # MetaBusinessAgentClient (url/headers/request/parse)
│   ├── mappers.py                      # map_skill / map_business_info / map_settings
│   └── resources.py                    # Resources: one method per Meta endpoint
├── provider/
│   ├── meta_business_agent.yaml        # identity + credentials + tools list
│   └── meta_business_agent.py          # MetaBusinessAgentProvider._validate_credentials
├── tools/
│   ├── _helpers.py                     # error_text()
│   ├── check_eligibility.{yaml,py}
│   ├── start_onboarding.{yaml,py}
│   ├── list_skills.{yaml,py}
│   ├── create_skill.{yaml,py}
│   ├── update_skill.{yaml,py}
│   ├── delete_skill.{yaml,py}
│   ├── get_business_info.{yaml,py}
│   ├── update_business_info.{yaml,py}
│   ├── create_faq.{yaml,py}
│   ├── get_settings.{yaml,py}
│   ├── update_settings.{yaml,py}
│   ├── run_agent_test.{yaml,py}
│   └── release_thread_control.{yaml,py}
└── tests/                              # pytest, core only
    ├── conftest.py                     # FakeResponse / FakeSession / FakeClient
    ├── test_client.py
    ├── test_mappers.py
    └── test_resources.py
```

---

## Task 1: Scaffold project

**Files:**
- Create: `manifest.yaml`, `main.py`, `requirements.txt`, `.env.example`, `.gitignore`, `_assets/icon.svg`, `core/__init__.py` (empty for now), `tests/__init__.py` (empty)

- [ ] **Step 1: Disable commit signing locally**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent
git config commit.gpgsign false
```

- [ ] **Step 2: Create `.gitignore`**

```gitignore
.env
__pycache__/
*.py[cod]
.venv/
venv/
*.difypkg
.pytest_cache/
```

- [ ] **Step 3: Create `requirements.txt`**

```txt
dify_plugin~=0.10.0
requests~=2.32
```

- [ ] **Step 4: Create `main.py`**

```python
from dify_plugin import Plugin, DifyPluginEnv

plugin = Plugin(DifyPluginEnv(MAX_REQUEST_TIMEOUT=120))

if __name__ == "__main__":
    plugin.run()
```

- [ ] **Step 5: Create `.env.example`**

```txt
INSTALL_METHOD=remote
REMOTE_INSTALL_HOST=debug-plugin.dify.dev
REMOTE_INSTALL_PORT=5003
REMOTE_INSTALL_KEY=your-debug-key-from-dify-plugins-page
```

- [ ] **Step 6: Create `_assets/icon.svg`** (monochrome placeholder, no emoji)

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M7.9 20A9 9 0 1 0 4 16.1L2 22z"/>
  <circle cx="9" cy="12" r="1"/>
  <circle cx="13" cy="12" r="1"/>
  <circle cx="17" cy="12" r="1"/>
</svg>
```

- [ ] **Step 7: Create `manifest.yaml`**

```yaml
author: luccas-carvalho13
created_at: '2026-07-20T00:00:00Z'
description:
  en_US: "Configure and operate a Meta Business Agent (WhatsApp) from Dify: skills, business info, FAQ, settings, agent test, and thread control. Experimental — the Meta Business Agent API is capability/region gated."
  pt_BR: "Configure e opere um Meta Business Agent (WhatsApp) pelo Dify: skills, dados do negócio, FAQ, settings, teste do agente e thread control. Experimental — a API do Meta Business Agent tem acesso restrito."
icon: icon.svg
label:
  en_US: Meta Business Agent
  pt_BR: Meta Business Agent
meta:
  arch:
    - amd64
    - arm64
  runner:
    entrypoint: main
    language: python
    version: '3.12'
  version: 0.0.1
name: meta-business-agent
plugins:
  tools:
    - provider/meta_business_agent.yaml
resource:
  memory: 1048576
  permission:
    tool:
      enabled: true
tags:
  - utilities
type: plugin
version: 0.1.0
```

- [ ] **Step 8: Create empty `core/__init__.py` and `tests/__init__.py`**

Both files: empty (0 bytes) for now.

- [ ] **Step 9: Commit**

```bash
git add -A
git commit -m "chore: scaffold Dify tool plugin (manifest, main, assets)"
```

---

## Task 2: `core/errors.py` — exception hierarchy

**Files:**
- Create: `core/errors.py`
- Test: `tests/test_client.py` (error construction covered indirectly in Task 3)

- [ ] **Step 1: Write `core/errors.py`**

```python
"""Exception hierarchy mirroring ezchat BizAiException family."""


class MetaAgentError(Exception):
    """Base for every error raised by the Meta Business Agent client."""


class TransportError(MetaAgentError):
    """Network/connection/timeout failure (no HTTP response)."""


class InvalidResponseError(MetaAgentError):
    """2xx response whose body is not valid JSON."""


class ApiError(MetaAgentError):
    """HTTP status >= 400."""

    def __init__(self, message, status_code=None, method=None, url=None, body=None):
        super().__init__(message)
        self.status_code = status_code
        self.method = method
        self.url = url
        self.body = body


class ClientError(ApiError):
    """HTTP 400-499."""


class RateLimitError(ClientError):
    """HTTP 429."""
```

- [ ] **Step 2: Verify import works**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -c "from core.errors import RateLimitError, ClientError, ApiError, MetaAgentError; print('ok')"
```
Expected: `ok`

- [ ] **Step 3: Commit**

```bash
git add core/errors.py
git commit -m "feat(core): add error hierarchy"
```

---

## Task 3: `core/client.py` — HTTP client (TDD)

**Files:**
- Create: `core/client.py`
- Test: `tests/conftest.py`, `tests/test_client.py`

- [ ] **Step 1: Write test fakes in `tests/conftest.py`**

```python
import json as _json


class FakeResponse:
    def __init__(self, status_code=200, text="", json_body=None):
        self.status_code = status_code
        if json_body is not None:
            self.text = _json.dumps(json_body)
            self._json = json_body
        else:
            self.text = text
            self._json = None

    def json(self):
        if self._json is not None:
            return self._json
        return _json.loads(self.text)  # raises ValueError on bad text


class FakeSession:
    """Captures the last request and returns a queued FakeResponse."""

    def __init__(self, response=None, exc=None):
        self.response = response or FakeResponse(json_body={})
        self.exc = exc
        self.calls = []

    def request(self, method, url, params=None, data=None, headers=None, timeout=None):
        self.calls.append(
            {"method": method, "url": url, "params": params, "data": data,
             "headers": headers, "timeout": timeout}
        )
        if self.exc is not None:
            raise self.exc
        return self.response
```

- [ ] **Step 2: Write failing tests in `tests/test_client.py`**

```python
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
```

- [ ] **Step 3: Run tests to verify they fail**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest tests/test_client.py -q
```
Expected: FAIL — `ModuleNotFoundError: No module named 'core.client'`

- [ ] **Step 4: Implement `core/client.py`**

```python
"""Meta Business Agent HTTP client. Mirrors ezchat BizAiApiBridge."""
import json

import requests

from .errors import (
    ApiError, ClientError, RateLimitError, TransportError, InvalidResponseError,
)

DEFAULT_BASE_URL = "https://api.facebook.com"
DEFAULT_API_VERSION = "2.0.0"


class MetaBusinessAgentClient:
    def __init__(self, access_token, phone_number_id, api_version=DEFAULT_API_VERSION,
                 base_url=DEFAULT_BASE_URL, timeout=60, session=None):
        self.access_token = access_token
        self.phone_number_id = phone_number_id
        self.api_version = api_version or DEFAULT_API_VERSION
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()

    def _build_url(self, path):
        # "~/..." is root-relative: skip the phone_number_id segment (thread control).
        if path.startswith("~/"):
            return f"{self.base_url}/{path[2:]}"
        return f"{self.base_url}/{self.phone_number_id}/{path}"

    def _build_headers(self, has_body, method):
        headers = {
            "Authorization": f"Bearer {str(self.access_token).strip()}",
            "X-API-Version": self.api_version,
            "Accept": "application/json",
        }
        if has_body or method in ("POST", "PUT"):
            headers["Content-Type"] = "application/json"
        return headers

    def request(self, method, path, body=None, query=None):
        method = method.upper()
        url = self._build_url(path)

        send_body = None
        if method in ("POST", "PUT"):
            # Empty POST/PUT body must serialize as {} (not []), per Meta strict endpoints.
            send_body = json.dumps(body if body is not None else {})
        elif method == "DELETE" and body is not None:
            send_body = json.dumps(body)

        headers = self._build_headers(send_body is not None, method)

        try:
            resp = self.session.request(
                method, url, params=query, data=send_body,
                headers=headers, timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise TransportError(str(exc)) from exc

        return self._parse(resp, method, url)

    def _parse(self, resp, method, url):
        status = resp.status_code
        text = resp.text or ""

        if status >= 400:
            message = self._extract_message(resp, text)
            if status == 429:
                raise RateLimitError(message, status_code=status, method=method, url=url, body=text)
            if status < 500:
                raise ClientError(message, status_code=status, method=method, url=url, body=text)
            raise ApiError(message, status_code=status, method=method, url=url, body=text)

        if status == 204 or not text.strip():
            return {}

        try:
            return resp.json()
        except ValueError as exc:
            raise InvalidResponseError(
                f"Expected JSON from {method} {url}, got: {text[:280]}"
            ) from exc

    @staticmethod
    def _extract_message(resp, text):
        try:
            data = resp.json()
        except ValueError:
            return text[:280] or "Unknown error"
        if isinstance(data, dict):
            for key in ("title", "detail", "message"):
                if data.get(key):
                    return str(data[key])
            err = data.get("error")
            if isinstance(err, dict) and err.get("message"):
                return str(err["message"])
            if isinstance(err, str) and err:
                return err
        return text[:280] or "Unknown error"
```

- [ ] **Step 5: Run tests to verify they pass**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest tests/test_client.py -q
```
Expected: PASS (13 passed)

- [ ] **Step 6: Commit**

```bash
git add core/client.py tests/conftest.py tests/test_client.py
git commit -m "feat(core): add HTTP client with url/header/error handling"
```

---

## Task 4: `core/mappers.py` — payload mappers (TDD)

**Files:**
- Create: `core/mappers.py`
- Test: `tests/test_mappers.py`

- [ ] **Step 1: Write failing tests in `tests/test_mappers.py`**

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest tests/test_mappers.py -q
```
Expected: FAIL — `ModuleNotFoundError: No module named 'core.mappers'`

- [ ] **Step 3: Implement `core/mappers.py`**

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest tests/test_mappers.py -q
```
Expected: PASS (5 passed)

- [ ] **Step 5: Commit**

```bash
git add core/mappers.py tests/test_mappers.py
git commit -m "feat(core): add skill/business_info/settings mappers"
```

---

## Task 5: `core/resources.py` — one method per Meta endpoint (TDD)

**Files:**
- Create: `core/resources.py`
- Test: `tests/test_resources.py`

- [ ] **Step 1: Add a `FakeClient` to `tests/conftest.py`** (append at end)

```python
class FakeClient:
    """Records request() calls and returns a canned value; mimics MetaBusinessAgentClient."""

    def __init__(self, phone_number_id="PNID", return_value=None):
        self.phone_number_id = phone_number_id
        self.return_value = return_value if return_value is not None else {"ok": True}
        self.calls = []

    def request(self, method, path, body=None, query=None):
        self.calls.append({"method": method, "path": path, "body": body, "query": query})
        return self.return_value
```

- [ ] **Step 2: Write failing tests in `tests/test_resources.py`**

```python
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
```

- [ ] **Step 3: Run tests to verify they fail**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest tests/test_resources.py -q
```
Expected: FAIL — `ModuleNotFoundError: No module named 'core.resources'`

- [ ] **Step 4: Implement `core/resources.py`**

```python
"""One method per Meta Business Agent endpoint. Mirrors ezchat BizAI Resources."""
from .mappers import map_skill, map_business_info, map_settings


class Resources:
    def __init__(self, client):
        self.client = client

    # --- Onboarding ---
    def check_eligibility(self):
        return self.client.request("GET", "agent_eligibility")

    def start_onboarding(self, channel="whatsapp"):
        return self.client.request("POST", "agent_onboarding", query={"channel": channel})

    # --- Skills (v2 instructions) ---
    def list_skills(self, agent_id=None):
        query = {"agent_id": agent_id} if agent_id else None
        return self.client.request("GET", "agent_config/skills", query=query)

    def create_skill(self, payload):
        return self.client.request("POST", "agent_config/skills", body=map_skill(payload))

    def update_skill(self, skill_id, payload):
        return self.client.request("PUT", f"agent_config/skills/{skill_id}", body=map_skill(payload))

    def delete_skill(self, skill_id):
        return self.client.request("DELETE", f"agent_config/skills/{skill_id}")

    # --- Business info ---
    def get_business_info(self):
        return self.client.request("GET", "agent_config/business_info")

    def update_business_info(self, payload):
        return self.client.request("PUT", "agent_config/business_info", body=map_business_info(payload))

    # --- FAQ ---
    def create_faq(self, question, answer):
        return self.client.request("POST", "agent_config/faq", body={"question": question, "answer": answer})

    # --- Settings ---
    def get_settings(self):
        return self.client.request("GET", "agent_config/settings")

    def update_settings(self, payload):
        return self.client.request("PUT", "agent_config/settings", body=map_settings(payload))

    # --- Operate ---
    def run_agent_test(self, user_msg, conversation_id=None):
        body = {"user_msg": user_msg}
        if conversation_id:
            body["conversation_id"] = conversation_id
        return self.client.request("POST", "agent_test", body=body)

    def release_thread_control(self, to):
        path = f"~/business/whatsapp/phone_numbers/{self.client.phone_number_id}/thread_control"
        return self.client.request("POST", path, body={
            "messaging_product": "whatsapp", "action": "release", "to": to,
        })
```

- [ ] **Step 5: Run tests to verify they pass**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest tests/test_resources.py -q
```
Expected: PASS (15 passed)

- [ ] **Step 6: Commit**

```bash
git add core/resources.py tests/conftest.py tests/test_resources.py
git commit -m "feat(core): add resources (one method per Meta endpoint)"
```

---

## Task 6: `core/__init__.py` — credentials factory (TDD)

**Files:**
- Modify: `core/__init__.py`
- Test: `tests/test_resources.py` (append)

- [ ] **Step 1: Append failing test to `tests/test_resources.py`**

```python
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
```

- [ ] **Step 2: Run to verify failure**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest tests/test_resources.py -q -k from_credentials
```
Expected: FAIL — `ImportError: cannot import name 'resources_from_credentials'`

- [ ] **Step 3: Implement `core/__init__.py`**

```python
from .client import MetaBusinessAgentClient, DEFAULT_API_VERSION, DEFAULT_BASE_URL
from .resources import Resources


def resources_from_credentials(credentials):
    """Build a Resources bound to a client from a Dify credentials dict."""
    client = MetaBusinessAgentClient(
        access_token=credentials["access_token"],
        phone_number_id=credentials["phone_number_id"],
        api_version=credentials.get("api_version") or DEFAULT_API_VERSION,
        base_url=credentials.get("base_url") or DEFAULT_BASE_URL,
    )
    return Resources(client)
```

- [ ] **Step 4: Run full test suite to verify all pass**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest -q
```
Expected: PASS (all tests, ~35 passed)

- [ ] **Step 5: Commit**

```bash
git add core/__init__.py tests/test_resources.py
git commit -m "feat(core): add resources_from_credentials factory"
```

---

## Task 7: `tools/_helpers.py` — error formatting

**Files:**
- Create: `tools/_helpers.py`, `tools/__init__.py` (empty)
- Test: `tests/test_helpers.py`

- [ ] **Step 1: Write failing test `tests/test_helpers.py`**

```python
from core.errors import RateLimitError, ClientError, ApiError, TransportError
from tools._helpers import error_text


def test_rate_limit_message():
    assert "rate limit" in error_text(RateLimitError("slow", status_code=429)).lower()


def test_client_error_includes_status():
    assert "400" in error_text(ClientError("bad", status_code=400))


def test_api_error_generic():
    assert "Meta API error" in error_text(ApiError("boom", status_code=500))


def test_unknown_error():
    assert "Unexpected" in error_text(ValueError("x"))
```

- [ ] **Step 2: Run to verify failure**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest tests/test_helpers.py -q
```
Expected: FAIL — `ModuleNotFoundError: No module named 'tools._helpers'`

- [ ] **Step 3: Create `tools/__init__.py` (empty) and `tools/_helpers.py`**

```python
"""Shared helpers for tool adapters (no dify_plugin imports needed here)."""
from core.errors import MetaAgentError, RateLimitError, ClientError


def error_text(err):
    if isinstance(err, RateLimitError):
        return f"Meta API rate limit (429): {err}"
    if isinstance(err, ClientError):
        return f"Meta API client error ({err.status_code}): {err}"
    if isinstance(err, MetaAgentError):
        return f"Meta API error: {err}"
    return f"Unexpected error: {err}"
```

- [ ] **Step 4: Run to verify pass**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest tests/test_helpers.py -q
```
Expected: PASS (4 passed)

- [ ] **Step 5: Commit**

```bash
git add tools/__init__.py tools/_helpers.py tests/test_helpers.py
git commit -m "feat(tools): add error_text helper"
```

---

## Task 8: Provider — `meta_business_agent.py` + `.yaml`

**Files:**
- Create: `provider/meta_business_agent.py`, `provider/meta_business_agent.yaml`

- [ ] **Step 1: Create `provider/meta_business_agent.py`**

```python
from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from core import resources_from_credentials
from core.errors import ClientError, MetaAgentError


class MetaBusinessAgentProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        for key in ("access_token", "phone_number_id"):
            if not credentials.get(key):
                raise ToolProviderCredentialValidationError(f"Missing required credential: {key}")
        try:
            resources_from_credentials(credentials).check_eligibility()
        except ClientError as exc:
            # 401/403 => bad token. Other 4xx (e.g. number not eligible) still proves the
            # credentials authenticate, so accept them.
            if exc.status_code in (401, 403):
                raise ToolProviderCredentialValidationError(
                    f"Invalid Meta credentials: {exc}"
                ) from exc
        except MetaAgentError as exc:
            raise ToolProviderCredentialValidationError(
                f"Could not reach the Meta API: {exc}"
            ) from exc
```

- [ ] **Step 2: Create `provider/meta_business_agent.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: meta_business_agent
  label:
    en_US: Meta Business Agent
    pt_BR: Meta Business Agent
  description:
    en_US: Configure and operate a Meta Business Agent (WhatsApp v2) — experimental.
    pt_BR: Configure e opere um Meta Business Agent (WhatsApp v2) — experimental.
  icon: icon.svg
  tags:
    - utilities
credentials_for_provider:
  access_token:
    type: secret-input
    required: true
    label:
      en_US: Access Token
      pt_BR: Access Token
    placeholder:
      en_US: Meta system-user access token
      pt_BR: Token de system user da Meta
    help:
      en_US: "Scopes: business_management, whatsapp_business_management, whatsapp_business_messaging"
      pt_BR: "Scopes: business_management, whatsapp_business_management, whatsapp_business_messaging"
    url: https://developers.facebook.com/documentation/meta-business-agent/
  phone_number_id:
    type: text-input
    required: true
    label:
      en_US: WhatsApp Phone Number ID
      pt_BR: ID do número de WhatsApp
    placeholder:
      en_US: e.g. 123456789012345
      pt_BR: ex. 123456789012345
    help:
      en_US: The WhatsApp Business phone number ID that addresses every API call.
      pt_BR: O ID do número WhatsApp Business que endereça todas as chamadas.
  api_version:
    type: select
    required: false
    default: '2.0.0'
    label:
      en_US: API Version
      pt_BR: Versão da API
    placeholder:
      en_US: Select the Meta Business Agent API version
      pt_BR: Selecione a versão da API
    options:
      - value: '2.0.0'
        label:
          en_US: '2.0.0 (Meta Business Agent)'
          pt_BR: '2.0.0 (Meta Business Agent)'
      - value: '1.0.0'
        label:
          en_US: '1.0.0 (legacy pilot — unsupported)'
          pt_BR: '1.0.0 (piloto legado — sem suporte)'
  base_url:
    type: text-input
    required: false
    label:
      en_US: Base URL (advanced)
      pt_BR: Base URL (avançado)
    placeholder:
      en_US: https://api.facebook.com
      pt_BR: https://api.facebook.com
    help:
      en_US: Override only for testing/mocking. Defaults to https://api.facebook.com
      pt_BR: Só altere para teste/mock. Padrão https://api.facebook.com
extra:
  python:
    source: provider/meta_business_agent.py
tools:
  - tools/check_eligibility.yaml
  - tools/start_onboarding.yaml
  - tools/list_skills.yaml
  - tools/create_skill.yaml
  - tools/update_skill.yaml
  - tools/delete_skill.yaml
  - tools/get_business_info.yaml
  - tools/update_business_info.yaml
  - tools/create_faq.yaml
  - tools/get_settings.yaml
  - tools/update_settings.yaml
  - tools/run_agent_test.yaml
  - tools/release_thread_control.yaml
```

- [ ] **Step 3: Verify provider imports without error**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -c "import ast; ast.parse(open('provider/meta_business_agent.py').read()); print('py ok')" && python -c "import yaml; yaml.safe_load(open('provider/meta_business_agent.yaml')); print('yaml ok')"
```
Expected: `py ok` then `yaml ok` (install pyyaml if missing: `pip install pyyaml`)

- [ ] **Step 4: Commit**

```bash
git add provider/
git commit -m "feat(provider): add credentials schema and validate_credentials"
```

---

## Task 9: Tool Python adapters (all 13)

Every tool `.py` follows one template. It reads credentials from `self.runtime.credentials`, builds `Resources`, calls exactly one resource method, and yields either a JSON message or an error text. Create one file per row of the table using the template with the substitutions shown.

**Template** (replace `{ClassName}`, `{param-extraction}`, `{resource-call}`):

```python
from typing import Any, Generator

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from core import resources_from_credentials
from core.errors import MetaAgentError
from tools._helpers import error_text


class {ClassName}(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        resources = resources_from_credentials(self.runtime.credentials)
        try:
{param-extraction}
            result = {resource-call}
        except MetaAgentError as exc:
            yield self.create_text_message(error_text(exc))
            return
        yield self.create_json_message(result if isinstance(result, dict) else {"data": result})
```

Notes: `{param-extraction}` lines are indented 12 spaces (inside `try:`); if a tool has no params, use a single line `pass`.

| File | ClassName | param-extraction | resource-call |
|---|---|---|---|
| `tools/check_eligibility.py` | `CheckEligibilityTool` | `            pass` | `resources.check_eligibility()` |
| `tools/start_onboarding.py` | `StartOnboardingTool` | `            channel = tool_parameters.get("channel") or "whatsapp"` | `resources.start_onboarding(channel)` |
| `tools/list_skills.py` | `ListSkillsTool` | `            agent_id = tool_parameters.get("agent_id")` | `resources.list_skills(agent_id)` |
| `tools/create_skill.py` | `CreateSkillTool` | `            payload = {"title": tool_parameters.get("title"), "description": tool_parameters.get("description"), "skill": tool_parameters.get("skill")}` | `resources.create_skill(payload)` |
| `tools/update_skill.py` | `UpdateSkillTool` | `            skill_id = tool_parameters["skill_id"]`<br>`            payload = {"title": tool_parameters.get("title"), "description": tool_parameters.get("description"), "skill": tool_parameters.get("skill")}` | `resources.update_skill(skill_id, payload)` |
| `tools/delete_skill.py` | `DeleteSkillTool` | `            skill_id = tool_parameters["skill_id"]` | `resources.delete_skill(skill_id)` |
| `tools/get_business_info.py` | `GetBusinessInfoTool` | `            pass` | `resources.get_business_info()` |
| `tools/update_business_info.py` | `UpdateBusinessInfoTool` | `            payload = {"description": tool_parameters.get("description"), "email": tool_parameters.get("email"), "hours_of_operation": tool_parameters.get("hours_of_operation"), "address": tool_parameters.get("address")}` | `resources.update_business_info(payload)` |
| `tools/create_faq.py` | `CreateFaqTool` | `            question = tool_parameters["question"]`<br>`            answer = tool_parameters["answer"]` | `resources.create_faq(question, answer)` |
| `tools/get_settings.py` | `GetSettingsTool` | `            pass` | `resources.get_settings()` |
| `tools/update_settings.py` | `UpdateSettingsTool` | `            payload = {k: tool_parameters.get(k) for k in ("rollout_enabled", "handoff_enabled", "handoff_message", "followup_enabled", "followup_interval_seconds", "followup_message", "ai_audience")}` | `resources.update_settings(payload)` |
| `tools/run_agent_test.py` | `RunAgentTestTool` | `            user_msg = tool_parameters["user_msg"]`<br>`            conversation_id = tool_parameters.get("conversation_id")` | `resources.run_agent_test(user_msg, conversation_id)` |
| `tools/release_thread_control.py` | `ReleaseThreadControlTool` | `            to = tool_parameters["to"]` | `resources.release_thread_control(to)` |

- [ ] **Step 1: Create all 13 tool `.py` files** from the template + table above.

- [ ] **Step 2: Verify every tool file parses**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && for f in tools/*.py; do python -c "import ast; ast.parse(open('$f').read())" || echo "PARSE FAIL: $f"; done && echo "all parsed"
```
Expected: `all parsed` (no `PARSE FAIL` lines)

- [ ] **Step 3: Commit**

```bash
git add tools/*.py
git commit -m "feat(tools): add 13 tool adapters over core resources"
```

---

## Task 10: Tool YAML manifests (all 13)

Create one `.yaml` per tool. All share `extra.python.source: tools/<name>.py`. Below are the complete manifests.

- [ ] **Step 1: Create `tools/check_eligibility.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: check_eligibility
  label:
    en_US: Check Eligibility
    pt_BR: Verificar Elegibilidade
description:
  human:
    en_US: Check whether this WhatsApp number can use the Meta Business Agent.
    pt_BR: Verifica se este número de WhatsApp pode usar o Meta Business Agent.
  llm: Returns whether the configured WhatsApp phone number is eligible for the Meta Business Agent.
extra:
  python:
    source: tools/check_eligibility.py
parameters: []
```

- [ ] **Step 2: Create `tools/start_onboarding.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: start_onboarding
  label:
    en_US: Start Onboarding
    pt_BR: Iniciar Onboarding
description:
  human:
    en_US: Provision the Meta Business Agent for this number.
    pt_BR: Provisiona o Meta Business Agent para este número.
  llm: Starts onboarding to create the Meta Business Agent entities for the configured number.
extra:
  python:
    source: tools/start_onboarding.py
parameters:
  - name: channel
    form: form
    type: string
    required: false
    default: whatsapp
    label:
      en_US: Channel
      pt_BR: Canal
    human_description:
      en_US: Channel to onboard (default whatsapp).
      pt_BR: Canal para onboarding (padrão whatsapp).
    llm_description: The channel to onboard; defaults to "whatsapp".
```

- [ ] **Step 3: Create `tools/list_skills.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: list_skills
  label:
    en_US: List Skills
    pt_BR: Listar Skills
description:
  human:
    en_US: List the agent's skills (instructions).
    pt_BR: Lista as skills (instruções) do agente.
  llm: Returns the list of skills configured on the Meta Business Agent.
extra:
  python:
    source: tools/list_skills.py
parameters:
  - name: agent_id
    form: llm
    type: string
    required: false
    label:
      en_US: Agent ID
      pt_BR: ID do Agente
    human_description:
      en_US: Optional Meta agent id to scope the list.
      pt_BR: ID do agente Meta (opcional) para filtrar.
    llm_description: Optional Meta agent id to scope the skills list.
```

- [ ] **Step 4: Create `tools/create_skill.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: create_skill
  label:
    en_US: Create Skill
    pt_BR: Criar Skill
description:
  human:
    en_US: Create a skill (instruction) for the agent.
    pt_BR: Cria uma skill (instrução) para o agente.
  llm: Creates a skill on the Meta Business Agent. `skill` is the instruction body.
extra:
  python:
    source: tools/create_skill.py
parameters:
  - name: skill
    form: llm
    type: string
    required: true
    label:
      en_US: Skill (instruction body)
      pt_BR: Skill (corpo da instrução)
    human_description:
      en_US: The instruction text (max 20000 chars).
      pt_BR: O texto da instrução (máx 20000 caracteres).
    llm_description: The instruction body for the skill. Max 20000 characters.
  - name: title
    form: llm
    type: string
    required: false
    label:
      en_US: Title
      pt_BR: Título
    human_description:
      en_US: Short title (max 64 chars).
      pt_BR: Título curto (máx 64 caracteres).
    llm_description: A short title for the skill. Max 64 characters.
  - name: description
    form: llm
    type: string
    required: false
    label:
      en_US: Description
      pt_BR: Descrição
    human_description:
      en_US: Short description (max 1024 chars).
      pt_BR: Descrição curta (máx 1024 caracteres).
    llm_description: A short description of the skill. Max 1024 characters.
```

- [ ] **Step 5: Create `tools/update_skill.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: update_skill
  label:
    en_US: Update Skill
    pt_BR: Atualizar Skill
description:
  human:
    en_US: Update an existing skill by its Meta id.
    pt_BR: Atualiza uma skill existente pelo id da Meta.
  llm: Updates a skill identified by skill_id on the Meta Business Agent.
extra:
  python:
    source: tools/update_skill.py
parameters:
  - name: skill_id
    form: llm
    type: string
    required: true
    label:
      en_US: Skill ID
      pt_BR: ID da Skill
    human_description:
      en_US: Meta id of the skill to update.
      pt_BR: ID Meta da skill a atualizar.
    llm_description: The Meta id of the skill to update.
  - name: skill
    form: llm
    type: string
    required: false
    label:
      en_US: Skill (instruction body)
      pt_BR: Skill (corpo da instrução)
    human_description:
      en_US: New instruction text (max 20000 chars).
      pt_BR: Novo texto da instrução (máx 20000 caracteres).
    llm_description: New instruction body. Max 20000 characters.
  - name: title
    form: llm
    type: string
    required: false
    label:
      en_US: Title
      pt_BR: Título
    human_description:
      en_US: New title (max 64 chars).
      pt_BR: Novo título (máx 64 caracteres).
    llm_description: New short title. Max 64 characters.
  - name: description
    form: llm
    type: string
    required: false
    label:
      en_US: Description
      pt_BR: Descrição
    human_description:
      en_US: New description (max 1024 chars).
      pt_BR: Nova descrição (máx 1024 caracteres).
    llm_description: New short description. Max 1024 characters.
```

- [ ] **Step 6: Create `tools/delete_skill.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: delete_skill
  label:
    en_US: Delete Skill
    pt_BR: Excluir Skill
description:
  human:
    en_US: Delete a skill by its Meta id.
    pt_BR: Exclui uma skill pelo id da Meta.
  llm: Deletes a skill identified by skill_id.
extra:
  python:
    source: tools/delete_skill.py
parameters:
  - name: skill_id
    form: llm
    type: string
    required: true
    label:
      en_US: Skill ID
      pt_BR: ID da Skill
    human_description:
      en_US: Meta id of the skill to delete.
      pt_BR: ID Meta da skill a excluir.
    llm_description: The Meta id of the skill to delete.
```

- [ ] **Step 7: Create `tools/get_business_info.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: get_business_info
  label:
    en_US: Get Business Info
    pt_BR: Obter Dados do Negócio
description:
  human:
    en_US: Fetch the agent's business info.
    pt_BR: Busca os dados do negócio do agente.
  llm: Returns the business info configured on the Meta Business Agent.
extra:
  python:
    source: tools/get_business_info.py
parameters: []
```

- [ ] **Step 8: Create `tools/update_business_info.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: update_business_info
  label:
    en_US: Update Business Info
    pt_BR: Atualizar Dados do Negócio
description:
  human:
    en_US: Replace the agent's business info (full replace).
    pt_BR: Substitui os dados do negócio do agente (substituição total).
  llm: Full-replace the business info. Provide description and optional contact fields.
extra:
  python:
    source: tools/update_business_info.py
parameters:
  - name: description
    form: llm
    type: string
    required: false
    label:
      en_US: Business Description
      pt_BR: Descrição do Negócio
    human_description:
      en_US: What the business does.
      pt_BR: O que o negócio faz.
    llm_description: A description of what the business does.
  - name: email
    form: llm
    type: string
    required: false
    label:
      en_US: Contact Email
      pt_BR: E-mail de Contato
    human_description:
      en_US: Contact email address.
      pt_BR: E-mail de contato.
    llm_description: Contact email address.
  - name: hours_of_operation
    form: llm
    type: string
    required: false
    label:
      en_US: Hours of Operation
      pt_BR: Horário de Funcionamento
    human_description:
      en_US: Business hours.
      pt_BR: Horário de funcionamento.
    llm_description: Business hours of operation.
  - name: address
    form: llm
    type: string
    required: false
    label:
      en_US: Address
      pt_BR: Endereço
    human_description:
      en_US: Business address.
      pt_BR: Endereço do negócio.
    llm_description: Business physical address.
```

- [ ] **Step 9: Create `tools/create_faq.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: create_faq
  label:
    en_US: Create FAQ
    pt_BR: Criar FAQ
description:
  human:
    en_US: Add a question/answer pair to the agent.
    pt_BR: Adiciona um par pergunta/resposta ao agente.
  llm: Creates an FAQ entry with a question and answer.
extra:
  python:
    source: tools/create_faq.py
parameters:
  - name: question
    form: llm
    type: string
    required: true
    label:
      en_US: Question
      pt_BR: Pergunta
    human_description:
      en_US: The FAQ question.
      pt_BR: A pergunta do FAQ.
    llm_description: The FAQ question text.
  - name: answer
    form: llm
    type: string
    required: true
    label:
      en_US: Answer
      pt_BR: Resposta
    human_description:
      en_US: The FAQ answer.
      pt_BR: A resposta do FAQ.
    llm_description: The FAQ answer text.
```

- [ ] **Step 10: Create `tools/get_settings.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: get_settings
  label:
    en_US: Get Settings
    pt_BR: Obter Configurações
description:
  human:
    en_US: Fetch the agent's settings (rollout/handoff/followup/audience).
    pt_BR: Busca as configurações do agente (rollout/handoff/followup/audiência).
  llm: Returns the agent settings.
extra:
  python:
    source: tools/get_settings.py
parameters: []
```

- [ ] **Step 11: Create `tools/update_settings.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: update_settings
  label:
    en_US: Update Settings
    pt_BR: Atualizar Configurações
description:
  human:
    en_US: Update rollout, handoff, follow-up and audience settings.
    pt_BR: Atualiza rollout, handoff, follow-up e audiência.
  llm: Updates agent settings. All fields optional; only provided ones are changed.
extra:
  python:
    source: tools/update_settings.py
parameters:
  - name: rollout_enabled
    form: llm
    type: boolean
    required: false
    label:
      en_US: Rollout Enabled
      pt_BR: Rollout Ativo
    human_description:
      en_US: Turn the agent on/off for live traffic.
      pt_BR: Liga/desliga o agente no tráfego real.
    llm_description: Whether the agent is active for live traffic.
  - name: handoff_enabled
    form: llm
    type: boolean
    required: false
    label:
      en_US: Handoff Enabled
      pt_BR: Handoff Ativo
    human_description:
      en_US: Enable human handoff.
      pt_BR: Habilita transferência para humano.
    llm_description: Whether human handoff is enabled.
  - name: handoff_message
    form: llm
    type: string
    required: false
    label:
      en_US: Handoff Message
      pt_BR: Mensagem de Handoff
    human_description:
      en_US: Message shown when handing off.
      pt_BR: Mensagem exibida ao transferir.
    llm_description: Message sent when handing off to a human.
  - name: followup_enabled
    form: llm
    type: boolean
    required: false
    label:
      en_US: Follow-up Enabled
      pt_BR: Follow-up Ativo
    human_description:
      en_US: Enable follow-up messages.
      pt_BR: Habilita mensagens de follow-up.
    llm_description: Whether follow-up messages are enabled.
  - name: followup_interval_seconds
    form: llm
    type: number
    required: false
    label:
      en_US: Follow-up Interval (seconds)
      pt_BR: Intervalo de Follow-up (segundos)
    human_description:
      en_US: Seconds before a follow-up is sent.
      pt_BR: Segundos antes de enviar o follow-up.
    llm_description: Number of seconds before sending a follow-up.
  - name: followup_message
    form: llm
    type: string
    required: false
    label:
      en_US: Follow-up Message
      pt_BR: Mensagem de Follow-up
    human_description:
      en_US: The follow-up message text.
      pt_BR: O texto da mensagem de follow-up.
    llm_description: The follow-up message text.
  - name: ai_audience
    form: llm
    type: select
    required: false
    label:
      en_US: AI Audience
      pt_BR: Audiência da IA
    human_description:
      en_US: Who the AI answers.
      pt_BR: Quem a IA atende.
    llm_description: Which audience the AI serves.
    options:
      - value: EVERYONE
        label:
          en_US: Everyone
          pt_BR: Todos
      - value: ALLOWLISTED_ONLY
        label:
          en_US: Allowlisted only
          pt_BR: Apenas lista permitida
```

- [ ] **Step 12: Create `tools/run_agent_test.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: run_agent_test
  label:
    en_US: Run Agent Test
    pt_BR: Testar Agente
description:
  human:
    en_US: Send a test message through the agent pipeline (no real consumer).
    pt_BR: Envia uma mensagem de teste pelo pipeline do agente (sem consumidor real).
  llm: Runs one message through the Meta Business Agent test endpoint and returns its reply.
extra:
  python:
    source: tools/run_agent_test.py
parameters:
  - name: user_msg
    form: llm
    type: string
    required: true
    label:
      en_US: User Message
      pt_BR: Mensagem do Usuário
    human_description:
      en_US: The message to send to the agent.
      pt_BR: A mensagem a enviar ao agente.
    llm_description: The user message to run through the agent.
  - name: conversation_id
    form: llm
    type: string
    required: false
    label:
      en_US: Conversation ID
      pt_BR: ID da Conversa
    human_description:
      en_US: Continue a prior test conversation.
      pt_BR: Continua uma conversa de teste anterior.
    llm_description: Optional conversation id to continue a test thread.
```

- [ ] **Step 13: Create `tools/release_thread_control.yaml`**

```yaml
identity:
  author: luccas-carvalho13
  name: release_thread_control
  label:
    en_US: Release Thread Control
    pt_BR: Liberar Controle da Conversa
description:
  human:
    en_US: Release AI control of a conversation (hand to human, no auto-responder).
    pt_BR: Libera o controle da IA numa conversa (passa para humano, sem auto-resposta).
  llm: Releases the AI's control of the conversation for the given consumer phone number.
extra:
  python:
    source: tools/release_thread_control.py
parameters:
  - name: to
    form: llm
    type: string
    required: true
    label:
      en_US: Consumer Phone (E.164)
      pt_BR: Telefone do Consumidor (E.164)
    human_description:
      en_US: The consumer phone number in E.164 format.
      pt_BR: O número do consumidor no formato E.164.
    llm_description: The consumer phone number in E.164 format (e.g. 5511999999999).
```

- [ ] **Step 14: Verify every tool YAML is valid and matches its .py source**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -c "
import yaml, os
for f in sorted(os.listdir('tools')):
    if not f.endswith('.yaml'): continue
    d = yaml.safe_load(open('tools/'+f))
    src = d['extra']['python']['source']
    assert os.path.exists(src), f'{f}: missing {src}'
    assert d['identity']['name'] == f[:-5], f'{f}: name mismatch'
print('all 13 tool yamls valid')
"
```
Expected: `all 13 tool yamls valid`

- [ ] **Step 15: Commit**

```bash
git add tools/*.yaml
git commit -m "feat(tools): add 13 tool YAML manifests"
```

---

## Task 11: README + package + PR

**Files:**
- Create: `README.md`

- [ ] **Step 1: Create `README.md`**

```markdown
# Meta Business Agent — Dify Tool Plugin

Configure and operate a **Meta Business Agent** (WhatsApp Business Platform, API v2) from Dify:
skills, business info, FAQ, settings, agent test, and thread control.

> **Experimental / unverified.** The Meta Business Agent API is capability- and region/vertical-gated
> by Meta (`bizai_wa_enterprise_api_3p_access`). This plugin mirrors a production client
> (ezchat) and the official Meta docs but has **not** been verified end-to-end against the live API.

## Credentials
- **Access Token** — Meta system-user token (scopes: `business_management`,
  `whatsapp_business_management`, `whatsapp_business_messaging`).
- **WhatsApp Phone Number ID** — addresses every API call.
- **API Version** — `2.0.0` (default).
- **Base URL** — advanced/testing override; defaults to `https://api.facebook.com`.

## Tools
`check_eligibility`, `start_onboarding`, `list_skills`, `create_skill`, `update_skill`,
`delete_skill`, `get_business_info`, `update_business_info`, `create_faq`, `get_settings`,
`update_settings`, `run_agent_test`, `release_thread_control`.

## Development
```bash
pip install -r requirements.txt
python -m pytest -q          # tests the pure core/
cp .env.example .env         # fill REMOTE_INSTALL_* from your Dify Plugins page
python -m main               # remote-debug against a Dify instance
```

## Packaging
```bash
dify plugin package ./dify-meta-business-agent   # from the parent dir -> .difypkg
```
```

- [ ] **Step 2: Run the full test suite one last time**

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent && python -m pytest -q
```
Expected: PASS (all tests)

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: add README with experimental notice and usage"
```

- [ ] **Step 4: Package the plugin** (requires the `dify` CLI installed)

Run:
```bash
cd /Users/luccas/Documents/Github && dify plugin package ./dify-meta-business-agent
```
Expected: produces `./dify-meta-business-agent.difypkg`. (If the `dify` CLI is not installed, install via `brew tap langgenius/dify && brew install dify`, or skip packaging until it is — do NOT publish to the Marketplace autonomously.)

- [ ] **Step 5: Push branch and open PR** (no co-author)

Run:
```bash
cd /Users/luccas/Documents/Github/dify-meta-business-agent
git push -u origin feat/mvp-tool-provider
gh pr create --title "Meta Business Agent — Dify tool provider (MVP)" \
  --body "$(cat <<'EOF'
## Summary
First-mover Dify tool provider wrapping Meta's Business Agent (WhatsApp v2) config/operate API,
mirroring ezchat's BizAI client. 13 MVP tools over a pure, unit-tested `core/`.

## Scope
skills CRUD, business info, FAQ create, settings, eligibility, onboarding, agent test, thread-control release.

## Status
Experimental — not verified against the live (gated) Meta API. `core/` is fully unit-tested.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
EOF
)"
```

> Note: this PR targets the plugin's own remote. Confirm the `origin` remote exists first
> (`git remote -v`); if the repo has no remote yet, create it on GitHub and add it before pushing.
> **No `Co-Authored-By` line** — author is Luccas only.

---

## Self-Review

**Spec coverage:**
- §3 tool list (13) → Tasks 9–10 (all 13 .py + .yaml). ✓
- §5 architecture (core/ pure + thin tools) → Tasks 2–7 (core), 9 (tools). ✓
- §6 credentials (access_token/phone_number_id/api_version/base_url) → Task 8 provider yaml. ✓
- §7 contract rules (`~/` path, X-API-Version header, `{}` empty body, skills-not-instructions, release-only) → Task 3 (`_build_url`, headers, empty body), Task 5 (`release_thread_control`, `agent_config/skills`), map_skill (Task 4). ✓
- §8 error handling (429/4xx/5xx/transport/non-json) → Task 3 tests + `_parse`; surfaced via Task 7 `error_text`. ✓
- §9 validation strategy (unit tests on core, thin tools, experimental label) → Tasks 2–7 tests, Task 11 README notice. ✓
- §11 packaging/git (manifest, .difypkg, no co-author) → Task 1 manifest, Task 11 package + PR. ✓

**Placeholder scan:** No TBD/TODO. Tool `.py` files use an explicit template + substitution table (identical structure justifies the template; every substitution is spelled out). All code blocks are complete.

**Type/name consistency:** `MetaBusinessAgentClient`, `Resources`, `resources_from_credentials`, `error_text`, `map_skill/map_business_info/map_settings`, `MetaAgentError/ClientError/RateLimitError` used consistently across client → resources → provider → tools. Resource method names match the tool table's `{resource-call}` entries exactly. Credential keys (`access_token`, `phone_number_id`, `api_version`, `base_url`) match between provider yaml, `resources_from_credentials`, and `_validate_credentials`.

**Out-of-MVP (documented, not gaps):** FAQ list/update/delete, websites, files, catalog, connectors + nested-schema encoding, allowlist, agent events, eval, migrate → spec §3 "Phase 2".
