<!--
  NutriPlot AI — Pull Request Template

  Before opening a PR, ensure:
  1. Your branch is up to date with `develop`
  2. All CI checks pass locally
  3. You have followed Conventional Commits for the PR title
     e.g.  feat(backend): add refresh-token endpoint

  PR title format: type(scope): short description
  Types: feat | fix | docs | style | refactor | perf | test | build | ci | chore | revert
-->

## Summary

<!-- 1-3 sentences describing WHAT this PR does and WHY. -->

## Type of Change

<!-- Check all that apply -->
- [ ] `feat` — New feature (non-breaking change adding functionality)
- [ ] `fix` — Bug fix (non-breaking change resolving an issue)
- [ ] `refactor` — Code refactor (no feature change, no bug fix)
- [ ] `perf` — Performance improvement
- [ ] `test` — Adding or updating tests
- [ ] `docs` — Documentation only changes
- [ ] `build` — Build system or dependency changes
- [ ] `ci` — CI/CD configuration changes
- [ ] `chore` — Maintenance / miscellaneous

## Related Issues

<!-- Link any related GitHub issues:
  Closes #123
  Fixes #456
  Related to #789
-->

## How Has This Been Tested?

<!-- Describe the tests performed to verify changes. -->
- [ ] Existing unit tests pass (`pytest` / `npm run lint`)
- [ ] New tests added for new functionality
- [ ] Manual testing performed (describe below)

**Manual Test Steps:**
1. 
2. 

## Areas Changed

<!-- Check all areas that were modified -->
- [ ] Frontend (`frontend/`)
- [ ] Backend API (`backend/`)
- [ ] ML module (`ml/`)
- [ ] Database schema / migrations (`database/` or `backend/migrations/`)
- [ ] CI/CD pipelines (`.github/`)
- [ ] Documentation (`docs/` or `*.md`)

## Screenshots / Screen Recordings

<!-- For UI changes, add screenshots or recordings. Delete this section if not applicable. -->

## Breaking Changes

<!-- Does this PR introduce any breaking changes? If so, describe what needs to change for consumers. -->
- [ ] No breaking changes
- [ ] Yes — describe impact:

## Checklist

- [ ] My code follows the project's style guidelines
- [ ] I have run the formatter (`black .` for Python, `npm run lint` for JS)
- [ ] I have performed a self-review of my code
- [ ] I have commented hard-to-understand areas of code
- [ ] I have updated relevant documentation
- [ ] My changes generate no new warnings
- [ ] All new and existing tests pass
- [ ] I have not committed any secrets or API keys
- [ ] Dependent changes have been merged and published
