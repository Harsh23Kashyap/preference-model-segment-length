# Unslop review: study-039

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened as images, 3 of 3 allowed: qa/screenshots/desktop-home.png, phone-text-250.png and tablet-text-200.png from the QA run that passed 40 of 40.

## Signs found and fixes
1. Chart: the 35 gridworlds at or near D = 0 stacked into a column that ran into the interval bracket at the top, so the mean and interval were hard to read. Fix: smaller dots and stack step, and the bracket moved under the axis with a plain label.
2. Type: the tie row labels rendered near 7px at desktop width because the SVG scales down. Fix: label size raised and the label column widened.
3. Copy: the control line read "pairs: Near optimal counts", a capital letter after a colon. Fix: the control setting is written as its own parenthesis and the claim follows as a sentence.

## Checked and not found
No gradients, glows, blobs or glass cards; one neutral cream surface and one panel step. No emoji, icons or badges. Headings at weight 400, labels in sentence case, no wide tracking, no italics for emphasis. Figures in one format (three decimals, tabular). One accent, used for the primary actions, the chosen sheet rule and the chosen dot. One chart in graphite. No hype words or exclamation marks.

## Enlarged text
Phone at 250% and tablet at 200% read as one column with no clipped or squeezed text; the evidence tables scroll inside named regions.

## Result
After these fixes a QA rerun was cut off by a network outage. On relaunch QA passed 40 of 40. One heading fix followed: the first screen heading over C1 and C4 now names its setting (segment length 3 against 10, 60 gridworlds, 30 noiseless preferences). QA was rerun once more and passed 40 of 40, including phone 250% and tablet 200% text with no overflow and no squeezed column. No new screenshots were opened as images after the relaunch (the 3 of 3 limit was used before the outage).
