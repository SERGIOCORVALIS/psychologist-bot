## Phase 2 — Safety, Moderation & Monitoring Implementation

### Objectives
- Protect users from harmful content and provide fast crisis support while maintaining trust and compliance.
- Instrument the system for real-time monitoring, alerting, and incident response.
- Establish governance processes for periodic review and continuous improvement.

### Safety Controls
1. **Input Moderation**
   - Use provider moderation API for baseline filtering.
   - Apply custom keyword and regex filters for high-risk phrases (English and Russian).
   - Maintain allowlist for reclaimed terms to avoid false positives.
2. **Crisis Detection**
   - Ensemble approach combining:
     - Fine-tuned classifier on mental-health datasets (multilingual).
     - Rule-based triggers (intent keywords, self-harm expressions, mentions of violence).
     - Sentiment trend analysis from recent messages.
   - Output risk score (0-1) plus risk category: `informational`, `concern`, `emergency`.
3. **Output Moderation**
   - Post-process LLM responses via moderation API.
   - Enforce rewrite or switch to scripted response when flagged.
   - Add disclaimers and resource links automatically when sensitive topics arise.
4. **Escalation Workflow**
   - For high-risk cases:
     - Send immediate message: empathetic acknowledgment + hotline list + encourage contacting professional.
     - Notify on-call specialist via secure channel (Telegram ops channel or PagerDuty) with anonymized summary.
     - Log event in `safety_events` table with response timestamps.
   - For medium risk:
     - Offer optional handoff to human specialist or schedule check-in.

### Policy & Content Governance
- Maintain Safety Policy document covering prohibited guidance (diagnosis, prescriptions), disclaimers, and boundaries.
- Review policy quarterly with Psychology Lead and Compliance Officer.
- Version prompts and safety rules; require approval before deployment.

### Monitoring & Alerting
- Metrics dashboards (Grafana/Metabase) tracking:
  - `safety_events_total` by severity.
  - `crisis_escalation_time_seconds` (time from detection to human acknowledgment).
  - `moderation_false_positive_rate` (manual overrides).
  - `llm_response_rewrite_rate`.
- Alerts:
  - PagerDuty incident if >3 emergency events unacknowledged within 5 minutes.
  - Slack/Telegram notification when moderation false positives exceed 10% daily.
  - Cost anomaly alerts on LLM usage (prevent runaway loops).

### Logging Requirements
- Redact PII (names, phone numbers) before logging; mask with placeholders.
- Retain safety logs for minimum 24 months (regulatory requirement) with encryption.
- Provide audit trail for manual interventions: who responded, action taken, follow-up notes.

### Testing Strategy
- **Unit Tests**: Keyword filters, scoring functions, escalation routing.
- **Integration Tests**: Simulate crisis conversation, ensure correct branching and notifications.
- **Shadow Mode**: Initially run classifiers in observation mode to calibrate thresholds before auto-escalation.
- **Red Team Exercises**: Quarterly testing with psychology team crafting adversarial prompts to validate guardrails.

### Incident Response
- Create runbooks: `IR-001 Crisis Escalation Failure`, `IR-002 Moderation API Outage`, `IR-003 Data Breach Suspected`.
- Define roles: Incident Commander (Engineering Lead), Communications (Product Lead), Subject Matter Expert (Psychology Lead).
- Post-incident review template capturing impact, root cause, action items, and deadlines.

### Compliance & Reporting
- Map controls to relevant standards (e.g., ISO 27001, SOC 2, local telehealth regulations).
- Provide quarterly safety report summarizing events, response times, improvements.
- Ensure user-facing privacy policy lists automated moderation and escalation processes.

### Exit Criteria
- Safety pipeline deployed in staging with configurable thresholds.
- Dashboards and alerting tested via synthetic events.
- Runbooks published and rehearsed via tabletop exercise.
- Compliance Officer sign-off on logging and retention practices.

### Post-Phase Recommendations
- Perform monthly red-team simulations with updated threat scenarios.
- Rotate on-call responders and provide refresher training after significant incidents.
- Correlate safety metrics with product analytics to identify systemic stressors to address in content.

