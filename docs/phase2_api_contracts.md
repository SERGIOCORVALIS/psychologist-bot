## Phase 2 — API Contracts & Service Responsibilities

### Service Topology
- **Bot Gateway Service** (`bot-gateway`)
  - Handles Telegram webhook, validation, routing to orchestrator.
  - Minimal business logic; rate limiting and signature verification.
- **Conversation Orchestrator** (`conversation-service`)
  - Core dialogue management, integrates with LLM gateway, safety pipeline, and state store.
- **Safety Service** (`safety-service`)
  - Provides moderation checks, crisis detection, and escalation logging.
- **Content Service** (`content-service`)
  - Manages exercises, educational content, hotline resources, localization assets.
- **Admin API** (`admin-service`)
  - Authentication for psychologists/compliance officers, dashboards, manual overrides.

All services expose RESTful endpoints (JSON over HTTPS) and publish events to message bus (future enhancement) for async workflows.

### Bot Gateway API
- **POST `/webhook/telegram`**
  - Input: Telegram update payload (as-is).
  - Actions: Verify signature/token, basic validation, push to queue or call orchestrator.
  - Response: `200 OK` with empty body.
- **GET `/healthz`**
  - Returns service health, used by Kubernetes.

### Conversation Service API
- **POST `/v1/dialogues/ingest`**
  - Request body:
    - `user_id`: UUID
    - `telegram_user_id`: number
    - `message`: {`text`, `language`, `timestamp`}
    - `metadata`: optional (buttons pressed, command id)
  - Response:
    - `reply`: {`type`: `text`|`carousel`|`buttons`, `payload`}
    - `state`: {`current_node`, `language`, `risk_level`}
    - `actions`: list (e.g., `trigger_crisis_flow`, `log_wellbeing`)
- **POST `/v1/dialogues/callbacks`** (handles asynchronous completions, e.g., LLM streaming, human handoff)
- **GET `/v1/dialogues/{session_id}`**
  - Returns conversation summary, state snapshot, latest messages (with redactions).

### Safety Service API
- **POST `/v1/moderate`**
  - Request: {`text`, `language`, `context`}
  - Response: {`allowed`: bool, `labels`: [toxicity, self-harm, hate], `score`: 0-1, `actions`: recommendations}
- **POST `/v1/crisis-detect`**
  - Request: {`transcript`: [messages], `user_metadata`}
  - Response: {`risk_level`, `triggered_rules`, `confidence`}
- **POST `/v1/events`**
  - Records safety events (moderation block, escalation, manual review).

### Content Service API
- **GET `/v1/exercises`** with query params (`language`, `category`, `difficulty`)
  - Returns list with metadata and content references.
- **GET `/v1/exercises/{slug}`**
- **GET `/v1/hotlines`** with filters (`region`, `language`).
- **POST `/v1/exercises`** (admin-authenticated) to create/update content.
- **GET `/v1/prompts/system`** returns latest system prompt templates per language and scenario.

### Admin Service API
- **POST `/v1/auth/login`**
- **GET `/v1/reviews/pending`** — flagged conversations awaiting human review.
- **POST `/v1/reviews/{event_id}/resolve`** — mark as handled, add notes.
- **GET `/v1/metrics/summary`** — high-level KPIs for operations (secured endpoint).

### Authentication & Authorization
- Service-to-service calls authenticated via mTLS + short-lived JWTs issued by identity provider (e.g., AWS Cognito, Auth0 Machine-to-Machine).
- Admin endpoints protected by OIDC with RBAC roles: `psychologist`, `compliance`, `operator`.
- Bot gateway uses static token from Telegram; requests into core services include hashed `telegram_user_id` to avoid raw ID exposure.

### Error Handling Standards
- Use standardized error envelope:
  ```json
  {
    "error": {
      "code": "MODERATION_BLOCKED",
      "message": "Content violates safety policy.",
      "details": {"label": "self_harm", "score": 0.94}
    }
  }
  ```
- HTTP status codes: `200/202` success, `400` validation, `401/403` auth, `409` conflict, `422` moderation rejection, `500` server.

### Event & Logging Schema
- Log entries include `request_id`, `user_id_hash`, `session_id`, `service`, `operation`, `latency_ms`, `status`.
- Safety events published with minimal PII; include `risk_level`, `trigger`, `actions_taken`.
- Consider future message queue events: `conversation.summary.created`, `safety.crisis_detected`, `content.exercise.completed`.

### Telemetry Contracts
- Metrics to emit per service:
  - `llm_request_duration_seconds` (histogram)
  - `moderation_block_count`
  - `conversation_active_sessions`
  - `hotline_recommendation_count`
  - `admin_review_latency_minutes`
- Tracing: propagate `traceparent` header across services using OpenTelemetry; include spans for LLM calls and database queries.

### Documentation & SDKs
- Publish OpenAPI specs under `docs/openapi/{service}.yaml` generated from source during CI.
- Provide internal Python/TypeScript SDKs (lightweight) for service-to-service consumption (future step).

### Exit Criteria
- OpenAPI specs drafted for core endpoints and validated via linting (Spectral).
- Security review completed for auth flow; secrets mapped to Phase 1 secrets management tooling.
- Telemetry fields defined and implemented in logging middleware.
- Integration tests cover bot gateway → conversation → safety happy path and crisis scenario.

### Post-Phase Recommendations
- Version OpenAPI schemas and publish change logs to avoid breaking downstream integrations.
- Introduce consumer-driven contract tests before adding new clients or admin tooling.
- Evaluate message bus adoption for high-latency actions to decouple services in Phase 3.

