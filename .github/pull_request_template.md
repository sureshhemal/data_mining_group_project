## Summary

<!-- What changed and why. -->

## Checklist

- [ ] `uv run pytest` passes
- [ ] `uv run ruff check --fix` and `uv run ruff format` leave nothing to change
- [ ] `docs/how-it-works.md` matches the code after this change:
  - section 1: the pipeline diagram and the stage table
  - section 2: the file tree
  - sections 4 and 5: the command traces, and their output copied from a real run
  - the design rules (section 7), if this changes one
  - a new line in the log
- [ ] any other doc this touches is updated (README, `data-format.md`, the objective docs)
- [ ] a notebook that changed has its outputs cleared
