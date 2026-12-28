# Reviewing contributions

## Triage and handoff

1. Check that the report is safe to discuss in public. For a disclosure, avoid repeating details and use the [private channel](../SECURITY.md).
2. Check proposals marked **needs review** for duplicate work. Link related issues, choose an area label and define one observable outcome. When ready, remove **needs review** and add **help wanted**. Add **good first issue** for self-contained work.
3. Confirm the volunteer’s scope in the issue. Assign them or add **in progress**. Remove that marker and the assignment if the volunteer steps away. Keep the next step visible in the thread.
4. Review a focused pull request. Ask for a second reader on translations and disputed historical claims. Record what was verified and what remains uncertain. Give credit through the commit and pull request history.

## Before merging

- Review the complete diff and commit list. Do not execute unfamiliar changes on a trusted workstation. Pay special attention to scripts, forms, workflows, link destinations and ownership rules. Only approve a fork workflow run after review.
- Confirm rights, source links and privacy. Check that the guide works signed out. Check behavior on a phone and with a keyboard for page changes. Verify automated results on the exact proposed revision.
- Require maintainer review. Do not add deployment keys, personal tokens or private data to this project. If checks fail or coverage is unclear, ask for changes. Keep merges on GitHub through a pull request.
- Check that the pull request uses `Closes #123` with the correct issue number only if it completes the task. For partial work, update the issue with the remaining steps. Changes to the hosted contributor page require a separate, deliberate import and release. Never publish directly from a contributor branch.

## Growing the team

Start with public feedback, reproducing bugs and reviewing other contributions. After several accurate reviews, invite a contributor to act as a subject reviewer for a specific area. Expand responsibilities only by agreement. Reviewing an archive guide or translation requires no privileged account.
