## Phase 2 – Background Processing Decisions

### Chunk Processing
- Initial chunk size: 10,000 data rows.
- CSV headers are excluded from the data row count.
- Every chunk belongs to one upload and one tenant.
- Chunk identity is based on upload ID and chunk index.

### Chunk Status
- `pending`: Waiting for processing.
- `processing`: Currently being processed.
- `completed`: Successfully processed and committed to PostgreSQL.
- `failed`: Processing failed permanently.

### Reliability
- Use at-least-once message delivery.
- Make database writes idempotent.
- Acknowledge RabbitMQ messages only after successful database commit.
- Retry temporary failures with backoff.
- Route permanently failing messages to a dead-letter queue.

### Processing Architecture
- PostgreSQL tracks uploads and chunks.
- RabbitMQ distributes processing tasks.
- Python workers process CSV chunks.
- PostgreSQL staging tables and COPY handle bulk data insertion.
- Use a PostgreSQL-backed outbox to make task publishing recoverable.