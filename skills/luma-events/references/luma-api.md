# Luma API Reference Notes

Use this reference only after the `luma-events` skill is loaded and the task needs official Luma API work.

## Official Sources

- Docs index: `https://docs.luma.com/llms.txt`
- Base URL: `https://public-api.luma.com`
- OpenAPI schema: `https://public-api.luma.com/openapi.json`
- Getting started: `https://docs.luma.com/reference/getting-started-with-your-api.md`
- API conventions: `https://docs.luma.com/reference/api-conventions.md`
- Formats: `https://docs.luma.com/reference/formats.md`
- Rate limits: `https://docs.luma.com/reference/rate-limits.md`

## Auth

- Luma API requires Luma Plus.
- API keys are scoped to one Luma Calendar.
- Send the key in header `x-luma-api-key`.
- Keep keys in env vars or secret storage. Never print the key.

Safe auth smoke:

```bash
if [ -z "${LUMA_API_KEY:-}" ]; then
  echo "LUMA_API_KEY is not set"
else
  curl -fsS -H "x-luma-api-key: $LUMA_API_KEY" \
    https://public-api.luma.com/v1/users/get-self | jq .
fi
```

## Conventions

- Routes usually follow `/v{version}/{resource}/{action}`.
- GET is used for reads: `list`, `get`.
- POST is used for writes: `create`, `update`, `delete`, status changes, and cancellation.
- Versioning is per route, so `/v1` and `/v2` endpoints can coexist.
- Dates/times are ISO 8601 and returned/stored in UTC; convert for the user.
- Physical locations may require Google Maps Place IDs.
- Fetch current rate-limit docs before bulk work and back off on 429.

## Endpoint Discovery

Before using an unfamiliar endpoint, fetch the exact markdown file from the docs index or the OpenAPI schema.

Common docs names include:

- `get_v1-users-get-self.md`
- `get_v1-calendars-events-list.md`
- `get_v1-events-get.md`
- `get_v1-events-guests-list.md`
- `post_v1-events-create.md`
- `post_v1-events-update.md`
- `post_v1-events-guests-add.md`
- `post_v1-events-guests-send-invites.md`
- `post_v1-events-guests-update-status.md`
- `post_v1-events-cancel-request.md`
- `post_v1-events-cancel.md`

## Write Guardrails

Always draft and confirm payloads before POST requests that change Luma state.

After a write, read back by ID and compare important fields.

Cancellation is two-step and irreversible: request a cancellation token, then cancel within the token window. For paid events, explicitly handle refund choice.
