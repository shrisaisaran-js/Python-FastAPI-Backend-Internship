# Notification Microservice (FastAPI + BackgroundTasks + Docker)

## Run
```bash
docker build -t notifier .
docker run --rm -p 8000:8000 notifier
```
Interactive docs: http://localhost:8000/docs

## Test with curl
```bash
# 1. Queue an email job (returns 202 immediately; work happens in background)
curl -X POST localhost:8000/notify/email -H "Content-Type: application/json" \
  -d '{"to":"user@example.com","subject":"Hello","body":"Test"}'

# 2. Poll job status (queued -> running -> done)
curl localhost:8000/jobs/<job_id>

# 3. Dispatch a webhook (use https://webhook.site for a free test URL)
curl -X POST localhost:8000/notify/webhook -H "Content-Type: application/json" \
  -d '{"url":"https://webhook.site/<your-id>","payload":{"event":"signup"}}'

# 4. Verify rate limiting (limit 5/min): the 6th call returns HTTP 429
for i in $(seq 1 6); do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST localhost:8000/notify/email \
    -H "Content-Type: application/json" \
    -d '{"to":"a@b.com","subject":"s","body":"b"}'
done
```

## Notes
- Job state is in-memory; use Redis/Postgres (and Celery/ARQ for durable queues) for real production.
- Rate limits are per-process; use a Redis storage backend for slowapi when running multiple replicas.
