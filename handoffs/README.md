# handoffs/

Agents communicate only through files here. One folder per feature:

```
handoffs/user-login/
  00-request.md                     the human's request, verbatim (not validated)
  01-product-manager.md
  review-01-product-manager.md
  review-01-product-manager-r2.md   second review round, if any
  02-solutions-architect.md
  review-02-solutions-architect.md
  03-lead-developer.md
  04-backend-developer.md
  04-frontend-developer.md
  05-lead-developer-integration.md
  06-tester.md
  ...
```

The format is defined in `CLAUDE.md` and enforced by `.claude/hooks/validate_handoff.py`.
Complete, valid examples are in `evals/fixtures/notes/`.
