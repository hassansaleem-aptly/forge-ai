## Summary

<!-- One sentence: what does this PR do? -->

## Motivation

<!-- Why is this change needed? Link to the issue it resolves. -->

Closes #<!-- issue number -->

## Type of Change

<!-- Check all that apply -->

- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature that changes existing behaviour)
- [ ] Refactor (no functional change, code quality improvement)
- [ ] Documentation update
- [ ] CI / tooling change

## Changes Made

<!-- List the key files changed and what was done in each. -->

- `file.py` — ...
- `tests/test_file.py` — ...

## Testing

<!-- How did you verify this works? -->

- [ ] Unit tests added / updated (`pytest tests/ -v` passes)
- [ ] Tested manually with a real prompt and LLM call
- [ ] No LLM calls required to verify (pure logic change)

```bash
# Paste the test command output or manual test steps here
pytest tests/ -v
```

## Checklist

- [ ] My code follows the project's code style (`black` + `ruff`)
- [ ] I have added docstrings to new public functions and classes
- [ ] I have updated `CHANGELOG.md` under `[Unreleased]`
- [ ] I have not committed `.env` or any file containing secrets
- [ ] All existing tests still pass
- [ ] I have read [CONTRIBUTING.md](../CONTRIBUTING.md)
