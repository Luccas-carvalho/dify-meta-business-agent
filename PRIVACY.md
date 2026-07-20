## Privacy Policy

This plugin ("Meta Business Agent") connects Dify to Meta's Business Agent API (WhatsApp Business Platform) so a Dify agent or workflow can configure and operate a Meta-hosted business agent.

### Data Collection

- The plugin requires a **Meta access token** (system-user token) and a **WhatsApp Phone Number ID**, provided by you as plugin credentials.
- Tool inputs you (or the LLM) provide — such as skill text, business info, FAQ content, settings, a test message, or a consumer phone number for thread-control — are sent to Meta to perform the requested operation.
- The plugin does **not** collect any other personal data.

### Data Usage

- The access token and phone number ID are used solely to authenticate and address API requests to Meta's Graph API (`https://api.facebook.com`).
- Tool inputs are transmitted to Meta only to perform the operation you invoked (create/update/delete skills, FAQ, business info, settings, agent test, thread-control release, eligibility, onboarding).
- The plugin makes requests **only** to Meta's API host and to the optional Base URL you configure for testing.

### Data Storage

- The plugin does **not** persistently store credentials, tool inputs, or responses. All data lives only within your Dify runtime for the duration of the request.

### Data Sharing

- No data is shared with any party other than Meta, using the credentials you provide.

### User Responsibility

- You are responsible for safeguarding your Meta access token and for having the required Meta Business Agent capability/permissions.
- Revoke the token in Meta Business settings if you suspect unauthorized access.

### Contact

Issues and questions: https://github.com/Luccas-carvalho13/dify-meta-business-agent/issues
