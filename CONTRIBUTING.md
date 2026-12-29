# Your first contribution

[Propose a task](https://github.com/Jerry1-cell/opentree-community/issues/new?template=task.yml) for another volunteer by describing one change and how to verify it. Search [all issues](https://github.com/Jerry1-cell/opentree-community/issues?q=is%3Aissue) first, including closed ones. New proposals start with **needs review**. Look for **help wanted** to find ready tasks or **good first issue** for self-contained work.

## Claim a task

1. [Browse open, unassigned tasks](https://github.com/Jerry1-cell/opentree-community/issues?q=is%3Aopen+is%3Aissue+no%3Aassignee+label%3A%22help+wanted%22+-label%3A%22needs+review%22+-label%3A%22in+progress%22). Only claim open, unassigned **help wanted** issues without **needs review** or **in progress**. Check comments and linked pull requests for existing work. Put `/claim` alone on the first line of a new comment and a short plan (1–1000 characters) below it.

   ```text
   /claim
   I’ll check keyboard navigation through the task filters and document any lost focus.
   ```

   The first valid claim wins. If yours is first, start immediately. Automation adds **in progress**, but comments decide if labels lag. Submit commands in new comments. Edits do not trigger the bot. To hand work back, the original claimant posts `/release` alone in a new comment. Share any handoff notes separately.

2. Fork this repository and create a branch from its current main. For a guide, you can use the GitHub file editor in your fork. No build tools or account on OpenTree are required.
3. Make one change. For the MIT-licensed tree chronology code, see [module and tests](tree/README.md). For an archive guide, follow [the guide format](guides/README.md). For documentation or a manual test, use [docs](docs/README.md). The contributor page lives in [site](site/). The same files are reviewed for use on OpenTree.
4. Preview and check your work. Open a pull request against main with the issue link, the reason for the change, exact checks, results and any limits. If the change completes the task, include `Closes #123` in the description with the actual issue number so GitHub closes it on merge. If you only used the web editor, say so and inspect the automated checks. Reply to review comments in the same pull request.

## Run the page

Use Python 3.11+ and Node.js 22.7+ for local checks. There are no package installs or API keys. Run these commands from the repository root in a checkout you trust.

```sh
python check.py
python preview.py
```

Open [the local preview](http://127.0.0.1:8040/contribute.html). Stop the preview with Ctrl+C. Only the contributor page and its three assets run locally. Links to the rest of OpenTree and to GitHub open real public services. Avoid posting test data. A static view also works by opening `site/contribute.html` directly, but site navigation needs the preview server.

For a page change, try 320px and a desktop width, zoomed text, light and dark themes, keyboard-only navigation and JavaScript disabled. Check a task filter, back navigation, the copy fallback and every link you changed. Add regression coverage for new behavior. Avoid third-party scripts, analytics and requests on page load. Follow the existing readable HTML, CSS and JavaScript.

## Sharing safely

- Everything in a public issue, comment, branch or pull request can be copied. Omit family files, personal records, details about living people, log output, credentials and private links. [Report sensitive concerns privately](SECURITY.md).
- Use real public sources and your own words. Include a stable link and the date you checked it. Do not copy scans, database exports or third-party prose. Respect access and reuse terms. Clearly label synthetic test inputs and keep them in isolated tests.
- Tools and agents are welcome. Review the diff and verify references yourself. Disclose assistance and your own checks. Keep control of your accounts and publication. [Read the agent brief](site/develop.txt).
- Contribute only work you may share under the [MIT license](LICENSE). The license applies to your contribution here. The linked archives and records have their own terms.

## Review

A maintainer checks the scope, accessibility, references, privacy, rights and test results before accepting work. Reviewed guides and docs are available here once merged. Changes to the hosted site go through a separate release review. A merge does not grant access to hosting or family data.

Interested in ongoing responsibility? [Join as a founding volunteer](docs/join.md).

See the [code of conduct](CODE_OF_CONDUCT.md) and [review process](docs/review.md).
