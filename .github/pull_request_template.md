## Summary

<!-- What changed and why. -->

## Checklist

- [ ] `uv run pytest` passes
- [ ] `uv run ruff check --fix` and `uv run ruff format` leave nothing to change
- [ ] `docs/analyzer/` matches the code after this change:
  - `readme.md`: the flow, the table of steps, and what `analyze` prints, copied from a real run
  - the page of every step this changes, and a new page (linked to the steps before and after it) for a new step
  - the design rules, if this changes one
- [ ] any other doc this touches is updated (README, `data-format.md`, `project-goal.md`)
- [ ] a notebook that changed was run top to bottom, and its outputs are only charts and summary numbers (no raw data)
