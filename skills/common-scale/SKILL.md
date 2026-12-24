---
name: common-scale
description: Explain shared translation scale ambiguity and distinguish it from inconsistent units between streams.
---

# Shared metric scale

Scaling every translation by the same positive factor preserves rigid composition. The product translation R_a t_b + t_a scales by that factor, while rotations are unchanged. Thus H X C = Y remains true in the scaled system. In exact data all closure errors can still be zero when a length is wrong by a factor of one thousand.

A physical baseline of known length or a documented unit in a trusted stream can anchor scale. Check the unit of each translation, the board model and the downstream consumer. An angle measurement alone cannot fix scale. If one stream alone changes, the common scaling argument does not apply, but weak motion can still hide the problem.

Record units with each number. A smaller numerical error after converting millimetres to metres is expected. Normalize to the same unit before comparing two fits.
