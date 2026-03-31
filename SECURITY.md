# Security Policy

## Supported Versions

Only the latest release of ForgeAI receives security fixes.

| Version | Supported |
|---------|-----------|
| 2.x     | ✅ Yes    |
| 1.x     | ❌ No     |

---

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

If you discover a security vulnerability in ForgeAI, report it privately:

1. Go to the [Security tab](https://github.com/hassansaleem-aptly/forge-ai/security)
   on GitHub and click **"Report a vulnerability"**.
2. Alternatively, email the maintainer directly via the contact on the
   [GitHub profile](https://github.com/hassansaleem-aptly).

Please include as much of the following as possible:

- Type of vulnerability (e.g. injection, credential leak, path traversal)
- File path(s) and line number(s) of the affected code
- Step-by-step instructions to reproduce
- Proof-of-concept code or exploit (if available)
- Potential impact assessment

You will receive an acknowledgement within **72 hours** and a full response
within **7 days** outlining next steps.

---

## Scope

The following are **in scope** for security reports:

- The ForgeAI FastAPI server (`api/`)
- The CLI (`cli.py`) — especially prompt injection or credential exposure
- The session store — any path that could expose one user's data to another
- Dependency vulnerabilities that affect ForgeAI's attack surface

The following are **out of scope**:

- Vulnerabilities in the LLM providers themselves (OpenAI, Anthropic, etc.)
- Issues that require physical access to the machine running ForgeAI
- Denial-of-service via very large prompts without authentication configured

---

## Security Best Practices for Self-Hosted Deployments

If you run the ForgeAI API server in production:

- **Never expose the API server to the public internet without authentication.**
  Add an API key middleware or place it behind an authenticated reverse proxy.
- **Restrict `allow_origins`** in `api/app.py` to your actual frontend domain.
- **Store API keys in environment variables only** — never in code or `pyproject.toml`.
- **Use HTTPS** — run behind nginx or Caddy with a valid TLS certificate.
- **Rotate API keys** if they are ever committed to version control by mistake.
- **Pin dependencies** — run `poetry lock` and commit `poetry.lock` to get
  reproducible, auditable builds.

---

## Disclosure Policy

ForgeAI follows **coordinated disclosure**:

1. Reporter submits the vulnerability privately.
2. Maintainer confirms and assesses within 7 days.
3. Fix is developed and tested privately.
4. Patched release is published.
5. Reporter is credited in the release notes (unless they prefer to remain anonymous).
6. Public disclosure happens after the fix is available.
