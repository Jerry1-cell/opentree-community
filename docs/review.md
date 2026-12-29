# Reviewing contributions

## Triage and handoff

1. Check that the report is safe to discuss in public. For a disclosure, avoid repeating details and use the [private channel](../SECURITY.md).
2. Check proposals marked **needs review** for duplicate work. Link related issues, choose an area label and define one observable outcome. When ready, remove **needs review** and add **help wanted**. Add **good first issue** for self-contained work.
3. Only open, unassigned **help wanted** issues without **needs review** or **in progress** are claimable. Check comments and linked pull requests. The first new comment starting with `/claim` alone on its first line and a short plan (1–1000 characters) below wins. Work can start immediately. Only the original claimant can release it with a new comment containing just `/release`. Automation marks **in progress**. If it lags, follow the comments and reconcile the label.
4. Review a focused pull request. Ask for a second reader on translations and disputed historical claims. Record what was verified and what remains uncertain. Give credit through the commit and pull request history.

If a volunteer stops responding, check for linked work and ask for a handoff in the issue. Explain any decision to reopen it there. Remove **in progress** to reset a stale claim. If the bot never added that label, removing and restoring **help wanted** starts a new claim window. Check the [workflow runs](https://github.com/Jerry1-cell/opentree-community/actions/workflows/claims.yml) if automation failed. Never run a contributor branch with write access.

## Before merging

- Review the complete diff and commit list. Do not execute unfamiliar changes on a trusted workstation. Pay special attention to scripts, forms, workflows, link destinations and ownership rules. Only approve a fork workflow run after review.
- Confirm rights, source links and privacy. Check that the guide works signed out. Check behavior on a phone and with a keyboard for page changes. Verify automated results on the exact proposed revision.
- Require maintainer review. Do not add deployment keys, personal tokens or private data to this project. If checks fail or coverage is unclear, ask for changes. Keep merges on GitHub through a pull request.
- Check that the pull request uses `Closes #123` with the correct issue number only if it completes the task. For partial work, update the issue with the remaining steps. Changes to the hosted site, including tree code, require a separate, deliberate import and release. Never publish directly from a contributor branch.

## Growing the team

[Founding volunteers](join.md) can propose an area to maintain. Record the agreed scope and credit in the issue. Start with public feedback, reproducing bugs and reviewing other contributions. After several accurate reviews, invite a contributor to act as a subject reviewer for a specific area. Expand responsibilities only by agreement. Reviewing an archive guide or translation requires no privileged account.
