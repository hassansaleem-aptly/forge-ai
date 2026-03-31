---
name: Bug Report
about: Something isn't working correctly in ForgeAI
title: "bug: <short description>"
labels: ["bug", "needs-triage"]
assignees: hassansaleem-aptly
---

## Description

<!-- A clear, concise description of the bug. -->

## Steps to Reproduce

```bash
# Paste the exact command(s) you ran
fai generate projects/my-app --model gpt-4-turbo
```

<!-- Or the API request: -->
```http
POST /generate
{ "prompt": "..." }
```

## Expected Behaviour

<!-- What did you expect to happen? -->

## Actual Behaviour

<!-- What actually happened? Paste the full error output below. -->

```
<error output here>
```

## Environment

| Field | Value |
|---|---|
| ForgeAI version | <!-- run: fai --version --> |
| Python version | <!-- run: python --version --> |
| OS | <!-- e.g. Ubuntu 22.04, macOS 14, Windows 11 --> |
| Model used | <!-- e.g. gpt-4-turbo --> |
| Install method | <!-- poetry / pip --> |

## Additional Context

<!-- Anything else that might help — logs, screenshots, related issues. -->
<!-- Attach `projects/<name>/memory/logs/debug_log_file.txt` if available. -->
