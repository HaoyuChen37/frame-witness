---
name: independent-point
description: Discriminate between candidate camera transforms using a measured correspondence and an explicit error allowance.
---

# Independent point discriminator

Use a point p in camera coordinates and its independently measured position q in the destination frame of the intended camera transform. Express both in the same physical length unit. For each proposed transform T, compare the Euclidean distance from T p to q with the agreed tolerance. Include instrument uncertainty, fixture repeatability and model uncertainty when choosing that tolerance.

Exactly one compatible candidate selects a branch among the stated alternatives. If both are compatible, keep UNRESOLVED and choose a better separating point. If neither is compatible, report CONFLICT and check the observation, units, frames and candidate models. An observation predicted from either fit is circular.

For the camera origin, the prediction is just the translation. Two candidates can have the same translation and different rotations. One point cannot certify a full pose. Use multiple separated non-collinear points across the working volume for an independent pose check. Do not turn the decision into a motion command.
