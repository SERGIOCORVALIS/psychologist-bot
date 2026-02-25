## Message Bus Evaluation — Phase 3 Preparation

### Use Cases
- Asynchronous safety escalation notifications to human responders.
- Event-driven analytics ingestion (`conversation.summary.created`).
- Decoupled premium subscription workflow events.

### Candidates
| Option | Pros | Cons |
| --- | --- | --- |
| AWS SNS + SQS | Managed, native dead-letter queues | Vendor lock-in, cross-region considerations |
| Apache Kafka (MSK/Redpanda) | High throughput, replay support | Operational overhead, requires dedicated team |
| NATS JetStream | Lightweight, simple ops, good for Go/Python | Smaller ecosystem, limited managed offerings |

### Evaluation Plan
1. Prototype publishing `conversation.summary.created` to SNS/SQS with fan-out consumers.
2. Measure end-to-end latency (< 2s target) and cost estimates at projected load (10k events/min).
3. Validate security (encryption, IAM policies) and multi-region replication strategy.

### Decision Timeline
- Gather metrics during Phase 3 beta.
- Present recommendation in Phase 3 architecture review with cost/benefit summary.

