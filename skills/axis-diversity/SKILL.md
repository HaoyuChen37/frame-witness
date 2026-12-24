---
name: axis-diversity
description: Separate weak rotational excitation from a frame-label ambiguity in paired rigid poses.
---

# Nonparallel rotation axes

Compute A = inv(H_j) H_i and B = C_j inv(C_i) for each distinct pair. Eliminating Y yields A X = X B. Check the angles of A and B before solving. Conjugate rotations have equal trace. Unequal traces on exact data exclude closure under that assignment.

Translation satisfies (R_A − I)t_X = R_X t_B − t_A. A rotation about one fixed axis leaves that direction unobserved. Two nontrivial relative rotations about nonparallel axes have no common nonzero fixed vector. This controls the translation subproblem for a given rotation. Small or nearly parallel rotations can still produce poor conditioning.

In the exact fixture the first three poses give two distinct axes with nonzero angles below 180 degrees. This removes a simple degeneracy explanation. The simultaneous inverse identity still holds. Singular-value diagnostics cannot determine which physical label an export used.
