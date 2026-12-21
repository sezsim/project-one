# Example audit

_Generated 2026-12-21 by auditkit 0.1.0._

## Summary by scope

| Scope | Findings | Open | Blocker | Major | Minor | Cosmetic |
|---|---|---|---|---|---|---|
| product | 4 | 4 | 1 | 1 | 2 | 0 |
| website | 3 | 3 | 0 | 2 | 1 | 0 |

## Findings by area

| Area | product | website |
|---|---|---|
| Accessibility | 1 | 1 |
| Cognitive load | 1 | 0 |
| Consistency | 0 | 1 |
| Error prevention | 1 | 0 |
| Navigation | 1 | 0 |
| Visual hierarchy | 0 | 1 |

## Top priorities

| ID | Scope | Title | Severity | Effort | Priority |
|---|---|---|---|---|---|
| P-02 | product | No confirmation before deleting a saved address | Blocker | low | 12 |
| P-01 | product | Checkout button has 2.1:1 contrast on mobile | Major | low | 9 |
| W-01 | website | Hero CTA below the fold on 1366x768 | Major | low | 9 |
| W-03 | website | Pricing page mixes monthly and yearly prices | Major | medium | 6 |
| W-02 | website | Footer links use 11px text | Minor | low | 6 |
| P-03 | product | Search shows no results state with no next step | Minor | medium | 4 |
| P-04 | product | Icon-only toolbar with no labels | Minor | medium | 4 |

## product

| ID | Title | Area | Severity | Effort | Priority | Status | Evidence |
|---|---|---|---|---|---|---|---|
| P-02 | No confirmation before deleting a saved address | Error prevention | Blocker | low | 12 | open | https://example.com/shots/p-02.png |
| P-01 | Checkout button has 2.1:1 contrast on mobile | Accessibility | Major | low | 9 | open | https://example.com/shots/p-01.png |
| P-03 | Search shows no results state with no next step | Navigation | Minor | medium | 4 | open |  |
| P-04 | Icon-only toolbar with no labels | Cognitive load | Minor | medium | 4 | open |  |

- **P-02**: Add an undo toast or a confirm dialog
- **P-01**: Use the primary token (#0B57D0) for the button fill
- **P-03**: Suggest related categories in the empty state
- **P-04**: Add text labels or tooltips

## website

| ID | Title | Area | Severity | Effort | Priority | Status | Evidence |
|---|---|---|---|---|---|---|---|
| W-01 | Hero CTA below the fold on 1366x768 | Visual hierarchy | Major | low | 9 | open | https://example.com/shots/w-01.png |
| W-02 | Footer links use 11px text | Accessibility | Minor | low | 6 | open |  |
| W-03 | Pricing page mixes monthly and yearly prices | Consistency | Major | medium | 6 | open |  |

- **W-01**: Reduce hero height and move CTA up
- **W-02**: Raise to 14px minimum
- **W-03**: Add a single billing toggle
