---
name: one-sided-error
description: Decide what a single reversed stream, row shift or positive camera depth can and cannot establish.
---

# One sided reversal

Changing only H or only C does not give the two-sided exchange identity. A single reversal can still preserve the pairwise relative rotation angles. Trace checks alone cannot prove a complete rigid transform. For exact data, attempt to find one constant X that satisfies all relative equations, then verify one constant Y over the original pairs.

When checking possible shifts, compare the same interior rows for every candidate shift. Periodic motion can make several alignments plausible. Preserve timestamps and acquisition order and check the physical fixed body.

Positive depth is a useful rejection test only if a hypothesis places points behind the camera. A board facing the camera can have a positive origin depth under both competing conventions. Do not infer a unique solution from this test.
