# Design — Dify plugin: Meta Business Agent (tool provider)

- **Date:** 2026-07-20
- **Author:** luccas-carvalho13
- **Status:** Approved (brainstorm) — pending spec review
- **Source of truth:** ezchat `admin-back/app/Integrations/BizAI/` + Meta official docs (`developers.facebook.com/documentation/meta-business-agent/reference/{onboard,configure,operate}`)

## 1. Context & goal

Meta launched the **Meta Business Agent** API (WhatsApp Business Platform AI agents, "v2"). ezchat already has a complete, battle-tested client for it under `admin-back/app/Integrations/BizAI/` (a hand-rolled SDK: bridge + resources + mappers + exceptions, built against the real Meta API).

Goal: be the **first-mover** by publishing a **Dify tool provider plugin** that wraps this API, so a Dify agent/workflow can configure and operate a Meta Business Agent. Recognition play (marketplace listing + "first Dify integration for Meta Business Agent"). Adoption is explicitly a non-goal (the API is capability/region/vertical gated).

The same API will later be ported to an **n8n community node** (`n8n-nodes-meta-business-agent`), so the design isolates a framework-agnostic core.

## 2. Goals / Non-goals

**Goals**
- Faithful Dify tool provider wrapping the Meta Business Agent **v2** API, mirroring ezchat behavior 1:1.
- Portable core (pure Python, zero Dify deps) that a later n8n port (TS) can mirror endpoint-for-endpoint.
- Publishable `.difypkg`, labeled **experimental / unverified** (cannot be live-tested — no capability access).

**Non-goals**
- v1 (legacy pilot) API. v2 only.
- The ezchat **native runtime** (AiStudio / `ai-core`) — Dify already is a native runtime; out of scope.
- Inbound WhatsApp webhook handling / human handover channel (that is a different plugin type — endpoint plugin; not this deliverable).
- The provider/connector installation framework (OAuth, proxy, Shopify/Zoho) — phase 3+, separate.
- Live end-to-end testing against Meta (no access). Validation is by mirroring + unit tests on the core.

## 3. Scope — Approach B (MVP core)

~13 tools covering the agent lifecycle. The `core/` layer implements the full endpoint set so phase 2 tools are thin additions.

**MVP tools**

| Tool | Meta endpoint | Method |
|---|---|---|
| `check_eligibility` | `agent_eligibility` | GET |
| `start_onboarding` | `agent_onboarding?channel=whatsapp` | POST |
| `list_skills` | `agent_config/skills` | GET |
| `create_skill` | `agent_config/skills` | POST |
| `update_skill` | `agent_config/skills/{id}` | PUT |
| `delete_skill` | `agent_config/skills/{id}` | DELETE |
| `get_business_info` | `agent_config/business_info` | GET |
| `update_business_info` | `agent_config/business_info` | PUT |
| `create_faq` | `agent_config/faq` | POST |
| `get_settings` | `agent_config/settings` | GET |
| `update_settings` | `agent_config/settings` | PUT |
| `run_agent_test` | `agent_test` | POST |
| `release_thread_control` | `~/business/whatsapp/phone_numbers/{id}/thread_control` (action=release) | POST |

**Phase 2 (core already supports; wrap later):** full FAQ CRUD, websites (+reindex), files (multipart upload), catalog, allowlist, connectors + connector tools, agent events, agent-eval suite, `migrate`.

## 4. Target platform — how Dify tool plugins work

- Plugins run in a **separate Go daemon** (`dify-plugin-daemon`, port 5002); the Dify API is a client. Plugins are external Python projects using the **`dify-plugin` SDK** (PyPI), packaged as **`.difypkg`**.
- A tool provider = `manifest.yaml` (category `tool`, permissions) + a provider YAML + Python controller (`validate_credentials`) + per-tool YAML + Python (`_invoke` yields `ToolInvokeMessage`).
- Credentials use `ProviderConfig` fields (`secret-input`, `text-input`, `select`, ...).
- Reference contracts in the Dify repo: `api/core/plugin/entities/plugin.py`, `api/core/tools/entities/tool_entities.py`, `api/core/tools/__base/{tool_provider,tool}.py`, example `api/core/tools/builtin_tool/providers/time/`.

## 5. Architecture

```
dify-meta-business-agent/            (.difypkg — Python, dify-plugin SDK)
├── manifest.yaml                    name: meta-business-agent, author: luccas-carvalho13,
│                                    category: tool, meta.minimum_dify_version,
│                                    resource.permission.tool.enabled: true
├── provider/
│   ├── meta_business_agent.yaml     identity + credentials_for_provider (see §6)
│   └── meta_business_agent.py       MetaBusinessAgentProvider.validate_credentials()
│                                    -> core.client + resources.eligibility() smoke call
├── core/                            <-- PORTABLE CORE (mirror of ezchat, no Dify imports)
│   ├── client.py                    ~ BizAiApiBridge: base_url, buildUrl (incl. "~/" rule),
│   │                                buildHeaders (Bearer + X-API-Version), request(), errors
│   ├── resources.py                 ~ Resources: one method per Meta endpoint
│   ├── mappers.py                   ~ Mappers: field whitelist, skill<->instruction,
│   │                                nested JSON-string encoding, empty-body {}
│   └── errors.py                    ~ exceptions: ApiError / ClientError / RateLimit / Transport
├── tools/
│   ├── check_eligibility.yaml / .py
│   ├── create_skill.yaml / .py
│   └── ... (one pair per MVP tool)
├── _assets/icon.svg
├── requirements.txt                 dify-plugin, requests (or httpx)
├── README.md                        experimental notice + usage
└── docs/superpowers/specs/…         this spec
```

**Isolation rule:** `core/` never imports anything from `dify_plugin`. Tools are thin: parse params → call `core.resources.X()` → yield `create_json_message(result)` or map errors. This is what makes the n8n port a straight re-expression of `core/` in TS.

## 6. Credentials (provider `credentials_for_provider`)

| Key | Type | Notes |
|---|---|---|
| `access_token` | `secret-input` | Meta system-user token (scopes: `business_management`, `whatsapp_business_management`, `whatsapp_business_messaging`) |
| `phone_number_id` | `text-input` | = ezchat `entityId`; addresses every call |
| `api_version` | `select` (`2.0.0` default; `1.0.0` allowed but unsupported-path) | sent as `X-API-Version` header |
| `base_url` | `text-input` (optional, default `https://api.facebook.com`) | override for testing/mocks |

`validate_credentials()` performs a `GET agent_eligibility` (cheap, v2, read-only) and raises `ToolProviderCredentialValidationError` on 401/403.

## 7. Meta API contract (the non-obvious rules to port)

From ezchat `BizAiApiBridge` + Meta docs:
- **Host/URL:** `{base_url}/{phone_number_id}/{path}`. Paths prefixed `~/` are root-relative and **omit** `phone_number_id` (used only by thread-control: `~/business/whatsapp/phone_numbers/{id}/thread_control`).
- **Auth headers:** `Authorization: Bearer {access_token}`, `X-API-Version: {api_version}`, `Accept: application/json`, `Content-Type: application/json` when body present. **API version is a header, not a URL segment.**
- **Empty POST body** must serialize as `{}` (not `[]`) — e.g. agent-eval `/run`.
- **v2 renames:** instructions edge = `agent_config/skills` (field `skill`, not `instruction`). Confirmed by Meta docs.
- **Thread control:** only `release` is functional (`pass` reserved; no `take`).
- **No `agent_config/catalog` edge in v2** (drop from MVP; commerce comes from Commerce Manager).
- **Field limits (Meta docs):** skill `title` ≤64, `description` ≤1024, `skill` ≤20000; `business_info` is full-replace (PUT); settings carries `rollout.enabled`, `handoff{enabled,message}`, `followup{enabled,followup_interval_in_seconds,message}`, `ai_audience` ∈ {`EVERYONE`,`ALLOWLISTED_ONLY`}.
- **Connector tool nested schema (phase 2):** Meta requires each child of `properties`/array `items` to be a **JSON-string-encoded** node — port ezchat's `serializeBodyNode`/`wrapNestedProperties`.

## 8. Error handling

Mirror ezchat's exception routing in `core/errors.py`, surfaced to Dify as tool errors:
- HTTP client runs with errors-not-raised; inspect status.
- `429` → `RateLimitError`; `400–499` → `ClientError` (extract `title`/`detail`/`error.message`); `500+` → `ApiError`; non-JSON 2xx → `InvalidResponseError`; network → `TransportError`.
- **No retry/backoff** (same as ezchat — leave to the Dify caller).
- Tools catch core errors and `yield self.create_text_message(...)` / raise `ToolInvokeError` with the Meta message; never leak the token (redact like ezchat's `BizAiHttpLogger`).

## 9. Validation strategy (cannot live-test)

- **Fidelity over testing:** every endpoint path/payload matches ezchat (built against real Meta) and the Meta reference docs. Cross-check each tool against both.
- **Unit tests on `core/`** with a fake HTTP transport + recorded fixtures (payload shapes from ezchat mappers). Note: no automated test runner is added beyond what the plugin scaffold provides; keep tests minimal and pure-Python.
- **Manual dev loop:** Dify remote-debug (daemon port 5003) to load the plugin and exercise `validate_credentials` against a **mock** `base_url` if desired.
- Ship README + marketplace description with an **explicit "experimental, unverified against live Meta API"** notice.

## 10. n8n portability (later, separate deliverable)

- Same API contract is the shared asset. n8n community node `n8n-nodes-meta-business-agent` (declarative-style, routing-based — fits REST) re-expresses `core/` in TS + an `.credentials.ts` mirroring §6.
- Not built now; this spec's §6–§8 double as the n8n contract.

## 11. Packaging, publishing, git

- `manifest.yaml`: single `tool` category; `resource.permission.tool.enabled: true`; `meta.minimum_dify_version` pinned; version `0.1.0`.
- Package with the `dify-plugin` CLI → `.difypkg`. Marketplace submission is a later manual step (respect existing `npm publish via browser 2FA`-style rule: **never publish autonomously**).
- **Git:** new repo. Create feature branch, keep in sync with `main`, open PR. **No co-author line** — author is Luccas only (per saved preference).

## 12. Risks

| Risk | Mitigation |
|---|---|
| Untested against gated live API | Mirror ezchat 1:1 + Meta docs; label experimental; core unit-tested with fixtures |
| Meta nested-schema encoding subtlety | Port `serializeBodyNode` verbatim (phase 2 only) |
| dify-plugin SDK API drift | Pin SDK version in requirements; follow `time` provider example in the pinned Dify checkout |
| Conceptual off-model (configures Meta's brain, not Dify's) | Accepted — first-mover/recognition goal, documented in README |
| Low adoption (gate) | Accepted non-goal |

## 13. Phased delivery

1. **M0 — Scaffold + core client.** Project skeleton, `manifest.yaml`, `core/client.py` + `errors.py`, credentials + provider `validate_credentials`.
2. **M1 — Config resources + mappers.** `core/resources.py` + `core/mappers.py` for skills/business_info/faq/settings/eligibility/onboarding/agent_test/thread_control.
3. **M2 — MVP tools.** The ~13 tool YAML+PY pairs wrapping the core.
4. **M3 — Packaging & docs.** icon, README (experimental notice), build `.difypkg`, branch + PR (no co-author).
5. **Phase 2 (post-MVP):** remaining tools (FAQ CRUD, websites, files, catalog, connectors + nested encoding, allowlist, events, eval, migrate).
6. **Later:** n8n community node from the same contract.

## 14. Open questions

- Exact `dify-plugin` SDK version to target (resolve at scaffold from the Dify checkout / SDK repo).
- Whether `run_agent_test` should stream or return once (ezchat is synchronous — default: return once).
- Icon asset (placeholder SVG for MVP, no emoji).
