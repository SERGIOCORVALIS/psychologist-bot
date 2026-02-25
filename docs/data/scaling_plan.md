## Data Scaling Strategy

### Read Replicas
- **Trigger**: Average read latency > 100 ms or peak concurrent sessions > 5k.
- **Plan**:
  - Provision managed PostgreSQL read replica in same region.
  - Update analytics jobs (`scripts/analytics/conversation_report.py`) to use replica connection string.
  - Configure PgBouncer for read/write splitting with session pooling.

### Partitioning
- **Trigger**: `conversation_sessions` exceeds 50M rows or table size > 200 GB.
- **Approach**:
  - Implement time-based partitioning by quarter using native PostgreSQL partitioned tables.
  - Move historical partitions (> 18 months) to cheaper storage or archive schema.
  - Update ORM layer to ensure partition key is included in queries.

### Backup & Restore Enhancements
- Enable point-in-time recovery (PITR) snapshots retained for 7 days.
- Quarterly restore drill to staging replica to verify recovery procedures.

