---
name: dual-inversion
description: Explain why two hand-eye fits can both close after reversing both input conventions.
---

# Simultaneous inverse ambiguity

When H_i X C_i = Y for all i, left multiplication by H_i⁻¹ and right multiplication by C_i⁻¹ gives H_i⁻¹ Y C_i⁻¹ = X. Reinterpret both lists in reverse and the two constant transforms exchange roles. Both algebraic fits can be exact even with rotations about multiple axes.

If X and Y differ and both frame labels are unknown, return UNRESOLVED. Report the two candidates with their assumed source directions. A lower noisy residual, extra poses of the same kind or a held-out row from the same convention cannot establish semantics. Both board depths can be positive. Check a physical reference tied to the intended output frame.

The equality exchanges the roles of the constants under a different interpretation. Taking an inverse of the entire product would reverse multiplication order and is a different operation. When X equals Y the two candidate matrices coincide. Ambiguous labels can remain even then.
