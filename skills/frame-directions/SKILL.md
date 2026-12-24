---
name: frame-directions
description: Translate robot and board pose labels into one column-vector equation before checking hand-eye calibration.
---

# Camera and gripper reference frames

Write every transform as destination-from-source. With homogeneous column vectors, B_from_G maps coordinates of a gripper point into base coordinates. Read products right to left. Check translation units and whether the file records a pose or a coordinate change.

Set C to camera_from_target. For a wrist camera and a fixed board, H is base_from_gripper, X is gripper_from_camera and Y is base_from_target. For a stationary camera and a board rigidly held by the robot, H is gripper_from_base, X is base_from_camera and Y is gripper_from_target. In both installations each sample satisfies H X C = Y.

A rigid inverse has rotation R transposed and translation −Rᵀt. Transposing the rotation alone is insufficient. With ambiguous source labels retain possible interpretations and record the missing evidence. Request the exporter definition or an independent observation. Keep numerical diagnostics separate from robot control.
