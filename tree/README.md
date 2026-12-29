# Tree chronology

[kin-chronology.js](kin-chronology.js) calculates calendar years and relative generations for a tree layout. Run the isolated tests from the repository root with Node.js 22.7+ and its default module detection. No packages or accounts are needed.

```sh
node --test tree/chronology.test.js
```

## API

Import the named ES module export `chronology` and call `chronology(model)`. Supply these fields.

- `ids` is an iterable of unique IDs.
- `facts(id)` returns an object with optional date strings `born`, `proposedBorn` and `died`, or nothing for an unknown date.
- `parents` and `partners` are maps from ID to iterables of IDs. List each partner in both directions. Missing entries mean no links. Self-links and IDs outside the selection are ignored.

The result is a new `Map` keyed by ID. Each entry contains four fields.

| Field | Meaning |
| --- | --- |
| `year` | Birth year or `null`. A truthy `born` takes precedence even if parsing fails. |
| `died` | Death year or `null`. Death and relationship data never supply a birth year. |
| `proposed` | True if the birth year came from `proposedBorn` or either parsed date carries a recognized estimate marker. |
| `generation` | Relative layout level, starting at zero for the youngest level in each connected group. Higher numbers represent older generations. A group without a level difference returns `null` for each member. |

## Limits

The parser looks for a single three- or four-digit year through the local year at module load. It rejects common ranges, bounds and BCE markers. It does not validate month lengths or recognize every date convention. Keep the original date text and evidence for review. The shared estimate flag cannot identify which date is uncertain.

Generation numbers are local to each group. A parent cycle places its members together for layout. Conflicting links may prevent partner alignment. Neither a level nor a parsed year verifies a relationship.

## Review and import

Keep synthetic inputs in [the tests](chronology.test.js). Describe the behavior change and include test results in the pull request. Follow the [review process](../docs/review.md). For an import, maintainers review the exact commit in isolation, verify the approved file hash and run integration checks. A community merge does not release a change to the hosted tree.
