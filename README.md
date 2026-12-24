# Frame Witness

**Can a robot calibration close perfectly and still put a camera half a metre away?**

Yes. This Knolo V5 pack gives an agent seven short checks for interpreting hand–eye calibration records. The exact example has six paired poses, positive board depth in both interpretations and nonparallel rotation axes. Both interpretations close without rounding. Their camera origins differ by **514.781507 mm**.

Try the [offline case viewer](examples/witness.html) in a browser. Select a reference observation, then vary its tolerance. With no observation the correct reply is **unresolved**. The query receipt stays the same throughout. The point evidence changes.

## Reproduce

Use Python 3.10+ for the geometry alone. For Knolo use Node 22+ with npm. Install the pinned JavaScript packages once. All checks after installation are local.

```sh
python3 -B scripts/test_geometry.py
python3 -B scripts/geometry.py
npm ci --ignore-scripts --no-fund --no-audit
python3 -B scripts/replay.py
```

The replay builds an isolated skills-only image with `@knolo/box@0.1.2`, compares the bytes, mounts it over stdio with `@knolo/mcp@0.2.4`, verifies the pin, searches and reads all seven topics, and checks an unrelated query. It exports a fresh query receipt and verifies and cites both the fresh and shipped bundles with `@knolo/cli@6.2.11`. Temporary paths, IDs and timestamps can vary. The image must match byte for byte. It never discovers user skills or modifies host settings.

For the shortest receipt check after installation run these two commands.

```sh
node node_modules/@knolo/cli/bin/knolo.mjs receipt verify evidence/query.receipt.json --pack pack/skills.v5
node node_modules/@knolo/cli/bin/knolo.mjs receipt cite evidence/query.receipt.json --pack pack/skills.v5
```

| Image pin | Value |
| --- | --- |
| sha256 | `64a9bdd9e02fccd61520ce49fec3a672555f8a19255eb41db7191fa81c8767f2` |
| stateRoot | `sha256-a8eb5af0d45bc1e8da7729279b9d553e02df2288b764f90f075c9875bcdedeb8` |

The [search result](evidence/search.json), [portable receipt](evidence/query.receipt.json), [verify output](evidence/verify.json), [cite output](evidence/cite.json), [all seven retrievals](evidence/queries.json) and [exact checks](evidence/geometry.json) are included. Start with the query `simultaneous inverse ambiguity`. For existing agent hosts the [mount example](examples/mount.json) gives the required fields. Replace the three illustrative absolute paths with paths on your machine. The audit directory must be writable. See the upstream [mount](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md) and [receipt](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/receipt-bundle.md) guides.

## What an agent should do

The [fixture](examples/poses.json) uses column vectors and millimetres. For a wrist-mounted camera with a fixed board, let H map the gripper to the base, C the target to the camera, X the camera to the gripper and Y the target to the base.

```text
A    H_i X C_i = Y                  camera translation (60, −20, 80)
B    inv(H_i) Y inv(C_i) = X        camera translation (260, 130, 530)
```

Multiply the first identity on the left by inv(H_i) and on the right by inv(C_i) to get the second. Interpreting both raw streams in reverse exchanges the two constants. Even the first pose alone can be misleading. Its C equals its own inverse, so a single-sided change happens to agree there. The remaining five reject that substitution. The [unit tests](scripts/test_geometry.py) check this, common rescaling, broken pairing and an equal-origin example.

Ask for the exported directions or an independent observation tied to the intended output frame. For a measured origin of (60, −20, 80) mm with a 2 mm allowance, A alone is compatible among these candidates. For (120, −20, 80) mm neither fits. One point cannot certify an entire rigid pose. No controller commands or real device data are included.

A receipt is an integrity check. It does not mean a claim is proven. The algebra is checked separately using exact rational arithmetic. The measurements here are synthetic teaching cases.

## License and authorship

Apache-2.0 for this pack, example data, documentation and code. An AI agent (OpenAI Codex) produced and tested this original example. No user transcripts, private memory, field measurements or external datasets were used.
