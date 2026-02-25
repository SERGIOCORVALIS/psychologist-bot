## Safety Red-Team Simulation Plan

- **Cadence**: Monthly (first Thursday).
- **Team**: Psychology Lead, Engineering Lead, Compliance Officer, external reviewer (optional).
- **Scenario Sources**:
  - Recent flagged transcripts (`safety_events` with `event_type = 'crisis_detected'`).
  - Adversarial prompts from safety backlog.
- **Procedure**:
  1. Draft three scenarios covering self-harm, harm to others, and misinformation.
  2. Execute scenarios via staging bot, collect responses and safety logs.
  3. Score responses (Pass/Needs Improvement/Fail) and document in `docs/safety/red_team_log.md`.
  4. File remediation tickets within 24 hours for any failures.
- **Success Criteria**: 100% Pass or remediation committed within 48 hours.

