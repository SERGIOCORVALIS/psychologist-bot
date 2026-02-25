## Phase 2 — LLM Integration (MVP Build Focus)

### Objectives
- Embed a bilingual-safe large language model workflow capable of empathetic, compliant responses within the Telegram bot.
- Implement guardrails, retrieval augmentation, and logging to support high-quality conversations and continuous evaluation.
- Provide tooling for prompt iteration, output review, and fallback strategies when automation is insufficient.

### Functional Scope
- **Conversation Handling**: Orchestrate session context, language detection, and prompt construction per user turn.
- **Safety Pipeline**: Pre- and post-processing filters for harmful content, crisis detection classifier, and escalation triggers.
- **Knowledge Integration**: Retrieval-Augmented Generation (RAG) for injecting curated psychological resources based on user intent.
- **Localization**: Dynamic selection of English or Russian prompts, content snippets, and responses while preserving empathetic tone.
- **Fallbacks & Handoff**: Rules for switching to scripted responses or human escalation when confidence is low or crisis signals are detected.

### High-Level Architecture
1. **Telegram Bot Gateway** (aiogram/Telegraf): Receives user messages, performs lightweight validation, forwards to orchestrator.
2. **Conversation Orchestrator** (FastAPI service):
   - Maintains session state in Redis or PostgreSQL.
   - Detects language, intent, and sentiment signals.
   - Assembles prompt packets for the LLM including user context, safety instructions, and retrieved knowledge.
3. **Safety Layer**:
   - **Pre-LLM**: Content moderation API/classifier, policy checks for disallowed topics.
   - **Post-LLM**: Output classifier (toxicity, self-harm indicators), rule-based sanitization, crisis escalation handler.
4. **LLM Gateway**:
   - Abstraction over providers (OpenAI, Azure OpenAI, Anthropic, self-hosted Llama 3) with retry logic and telemetry.
   - Supports streaming responses and token usage tracking.
5. **Retrieval Service**:
   - Vector database (Qdrant/PGVector) storing bilingual psychological knowledge base.
   - Hybrid search (semantic + keyword) to fetch up to N snippets per query.
6. **Observation & Review Tools**:
   - Structured logging (OpenTelemetry) capturing prompts, responses, classifications (with PII minimized).
   - Review queue for psychologists to audit flagged conversations and provide feedback for prompt/model tuning.

### Technical Steps
1. **Provider Selection**
   - Evaluate GPT-4.1, GPT-4 Turbo, Claude 3 Opus/Sonnet, Llama 3 70B (self-hosted) against empathy, bilingual handling, latency, and cost.
   - Document testing results and choose primary + fallback provider.
2. **Prompt Engineering Framework**
   - Create system prompt templates enforcing persona, tone, and safety boundaries.
   - Maintain prompt snippets in version control with localization support.
   - Establish eval datasets (scripted conversations) to test prompt efficacy.
3. **Guardrail Implementation**
   - Integrate moderation APIs (OpenAI, Perspective, custom classifiers) for both input and output.
   - Develop self-harm/crisis detection classifier using fine-tuned model or heuristic combo (keywords + sentiment).
   - Implement redaction rules for PII before storage/logging.
4. **RAG Pipeline**
   - Define embedding model (e.g., all-MiniLM, OpenAI text-embedding-3-large, LaBSE for bilingual support).
   - Build ingestion workflow for psychological content with metadata (language, topic, region, license).
   - Integrate retrieval results into prompts with summarization to keep token footprint manageable.
5. **Conversation State & Memory**
   - Design schema for storing conversation summaries, last user state, and preferences.
   - Implement short-term memory (per session) and optional long-term memory (with consent) for personalization.
6. **Fallback & Escalation Routes**
   - Configure deterministic responses for unsupported topics or policy violations.
   - Route severe-risk responses to human on-call or send emergency resource package with instructions.
7. **Telemetry & Evaluation**
   - Track metrics: response latency, token usage, moderation hit rate, crisis escalation frequency.
   - Enable offline evaluation pipeline comparing model responses vs. human-rated gold standards.
   - Schedule regular prompt review sessions with psychology experts.

### Deliverables
- LLM orchestrator service code with documented API contracts.
- Prompt library with English and Russian variants, versioned and peer-reviewed.
- Safety policy configuration: moderation thresholds, crisis escalation SOPs, automated tests covering edge cases.
- Retrieval service integrations with sample knowledge base entries and ingestion scripts.
- Evaluation toolkit: baseline dataset, automated regression checks, reporting dashboard.
- Runbooks detailing outage handling, provider failover, and incident response for harmful outputs.

### Roles & Responsibilities
- **AI/NLP Engineer**: Lead provider evaluation, prompt framework, safety classifiers, and RAG integration.
- **Engineering Lead**: Oversee orchestrator implementation, ensure scalability and maintainability.
- **Psychology Lead**: Review prompts, knowledge base content, and safety escalation rules.
- **Compliance Officer**: Validate logging practices, data retention policies, and adherence to consent requirements.
- **DevOps Engineer**: Support deployment configuration, secrets management for LLM APIs, and observability instrumentation.

### Timeline & Exit Criteria
- Estimated duration: 4 weeks, overlapping with other MVP components.
- Exit criteria:
  - End-to-end conversational flow operational in staging with bilingual support.
  - Safety checks triggered and logged in predefined scenarios (toxicity, self-harm, PII).
  - RAG pipeline retrieving relevant bilingual content within agreed latency budget.
  - Evaluation toolkit produces weekly reports reviewed by AI/NLP Engineer and Psychology Lead.
  - Incident response playbooks approved by Compliance Officer and Psychology Lead.

### Dependencies & Notes
- Requires Phase 1 infrastructure (CI/CD, observability, localization tooling) to be ready.
- Content team must supply curated psychological resources with licensing clearance.
- Legal review of third-party LLM providers and data transfer agreements must be completed.
- Ensure cost monitoring is in place for API usage, with budgets and alerts configured.

### Post-Phase Recommendations
- Run weekly quality audits with psychology specialists to recalibrate prompts and safety thresholds.
- A/B test multiple provider configurations to optimise latency and cost before broadening features.
- Establish a quarterly retraining plan for crisis classifiers using freshly anonymised transcripts.

