# skills

Personal agent skills for Codex, OpenClaw, and Claude-style agents.

This repository starts with one public-safe skill:

- `skills/luma-events` - find, inspect, rank, and safely act on Lu.ma events.

## Layout

```text
skills/
  luma-events/
    SKILL.md
    agents/openai.yaml
    references/luma-api.md
    templates/luma-interest-profile.example.json
catalog.json
```

## Validation

Run the public-boundary and catalog checks before publishing a new skill:

```bash
uv run --with pyyaml python scripts/validate.py
```

The same check runs on GitHub Actions for pushes and pull requests.

## Privacy Boundary

Keep this repository generic and safe to publish.

Allowed:

- Generic skill instructions.
- Official API notes.
- Synthetic example profiles.
- Templates that explain where private state should live.

Do not commit:

- Real interest profiles generated from memory.
- Account state, cookies, tokens, API keys, tickets, QR codes, guest lists, or screenshots.
- Raw calendar availability, listening history, home/location details, or private memory excerpts.

Use local private state such as `state/luma-interest-profile.json` outside this repository when a real scan needs personal context.
