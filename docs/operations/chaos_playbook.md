## Chaos Engineering Playbook

### Goal
Ensure core services (conversation orchestration, Redis session store, bot gateway) meet resiliency targets under adverse conditions.

### Quarterly Exercise Checklist
1. **Prepare Environment**
   - Deploy staging stack with telemetry mirroring production settings.
   - Enable synthetic traffic generator (`scripts/loadtest/conversation_smoke.py`).
2. **Run Experiment**
   - Execute `chaos run chaos/experiments/redis_network_glitch.json`.
   - Monitor Grafana dashboard `Redis Session Health` and alert routing.
3. **Evaluate**
   - Confirm steady-state probe latency < 200 ms and error rate < 1%.
   - Document findings in `docs/operations/chaos_reports/{yyyy-mm}.md`.
4. **Remediation**
   - File Jira tickets for identified weaknesses within 24 hours.
   - Schedule follow-up experiment if remediation affects architecture.

### Tooling
- **Chaos Toolkit** (`poetry run chaos --help`)
- **tc (traffic control)** via `chaos.actions.network` helper.
- **Grafana** for live dashboards and annotation of experiments.

### Roles
- Experiment Lead (Engineering): orchestrates execution and logging.
- Observer (DevOps): monitors infrastructure metrics, manages rollback.
- Recorder (Product): captures user-impact assessment and next steps.

