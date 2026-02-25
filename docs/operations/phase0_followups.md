## Phase 0 Follow-up Operations

### Semi-Annual Research Cadence
- **Owner**: Product Lead with support from Data/UX Researcher.
- **Schedule**: First full week of April and October.
- **Activities**:
  - Recruit 8 English-speaking and 8 Russian-speaking participants via partner communities.
  - Run 30-minute moderated interviews using the `research/interview_guides/phase0_v2.md` script.
  - Issue bilingual pulse survey (Typeform) to existing users; export anonymized results to `data/research/yyyy_mm_survey.csv`.
  - Present synthesized findings in a debrief (Notion template `Phase0-Insights`) within 10 business days.
- **Outputs**: Updated personas, problem statements backlog, research log appended to `docs/research/journal.md`.

### Compliance Watchlist Workflow
- **Owner**: Compliance Officer.
- **Cadence**: Monthly review on the first business Monday.
- **Checklist**:
  - Monitor updates from GDPR, CCPA/CPRA, Russian Federal Law 152-ФЗ, and local telehealth regulations.
  - Track provider policy changes (OpenAI, Telegram, hosting vendors).
  - Update `docs/compliance/watchlist.csv` with status (`No action`, `Review`, `Urgent`), summary, and due date.
  - Raise Jira tickets for high-priority changes; cross-link in the watchlist.
- **Escalation**: Immediate briefing to leadership for any `Urgent` item impacting crisis handling or data flows.

### Crisis Response Validation
- **Owner**: Psychology Lead.
- **Frequency**: Quarterly tabletop exercise (January, April, July, October week 2).
- **Steps**:
  1. Review three anonymized crisis transcripts flagged from `safety_events`.
  2. Simulate response flow alongside Incident Commander to verify timing and messaging.
  3. Update crisis playbooks (`docs/safety/runbooks/`) with findings and assign follow-up actions.
  4. Record outcomes in `docs/safety/validation_log.md` including any policy adjustments.
- **Success Criteria**: All high-risk scenarios confirm escalation < 5 minutes; updated scripts distributed to on-call roster.

