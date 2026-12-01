# UI spec: study-039

## Audience and job
A reader who knows reinforcement learning, possibly Peter Stone or someone in his group, opening a local page for a few minutes. The job: see what Knox et al. set out to show about preference models, how our numpy reimplementation compares, what our segment-length extension found (inconclusive), and inspect any one of the 60 evaluation gridworlds.

## Visual direction
The research object is a pair of trajectory segments and a label saying which one a person would prefer. The partial return model fails when the two segments earn the same reward, so the label carries no information. The page is a preference ledger: cream paper, ruled hairlines, and the tie as the one drawn mark. Ink is graphite; violet is the single accent, used for the chosen gridworld and the primary action.

## Type pairing
Baskerville (fallback Georgia, serif) for headings at weight 400. Helvetica Neue (fallback Arial, sans-serif) for text at 400 and 500. SF Mono (fallback ui-monospace, Menlo) for seeds and figures, with tabular numerals. Sizes: 15px small, 17px body, 22px h3, 28px h2, 40px h1 (clamped down on narrow screens).

## Palette with contrast
See palette.json. Light: text #1c1b22 on #fbfaf7 at 16.37:1, muted #55525e at 7.3:1, accent #6d28d9 at 6.81:1, white on accent at 7.1:1, rules #8a8694 at 3.4:1. Dark: text #ecebf0 on #16151b at 15.3:1, accent #b79cf7 at 7.87:1, rules #77737f at 3.93:1. Every text pair clears 4.5:1; every line pair clears 3:1.

## Spacing
4px scale: 4, 8, 12, 16, 24, 32, 48. Sections separated by 48, groups by 24, items by 8 or 12. Measure capped at 68ch for prose.

## Layout archetype
Split first screen: question, paper result and our finding with denominators on the left; one saved gridworld's tie rows on the right with an Open in bench action. Then the paper half beside our half, each under a heading that names its setting. Then the gridworld bench (one application view) and one measured chart, then closed disclosures for methods, limits, evidence and sources.

## Signature visualisation
Tie rows: for one gridworld, the 30 sampled segment pairs as two rows of 30 square cells, length 3 above length 10. As many cells as there were partial return ties are hatched, from the left. The per-pair identity of ties is not stored, so the hatching shows a count, and the caption says so.

## Measured chart
One dot strip of the 60 per-gridworld D values on a fixed axis from -2 to 2.5 (the observed range), equal values stacked upward, with the mean and its bootstrap 95% interval as a bracket under the axis and a dashed zero hairline. Dots in graphite, the chosen gridworld in the accent.

## Control states
Buttons and selects at least 44px, 1px rule border, 3px focus ring in currentColor. Gridworlds are chosen with two selects (chosen and compared); the chosen sheet carries an accent left rule. Export is never disabled, because a gridworld is always selected.

## Motion
One user-started walk through the 60 gridworlds in the bench, 60 steps at 400 ms each, pausable, stopped on hidden tabs, and hidden under reduced motion, where the selects alone drive the bench. Nothing moves on load.

## Copy tone
Plain sentences, numbers with denominators, setting named in each heading, no exclamation marks, no hype, sentence case labels.

## References used
- Knox et al., arXiv 2206.02231v3, Figure 10: the near-optimal count framing that the paper half repeats.
- Unslop signs list (Damir Sokolovsky, CC BY 4.0): quiet chrome, one accent, sentence case labels, one chart.
- Printed lab notebooks with ruled hairlines: the cream ground and ruled rows of the ledger.
- Tufte-style dot strips: the 60-dot chart with no bars and no gridlines beyond the zero line.
