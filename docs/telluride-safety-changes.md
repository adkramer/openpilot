# Telluride LQ2 Dev — `opendbc/safety` change inventory

**Status:** engineering diff inventory for review. This is not a safety case, a
compliance statement, a validation result, or an approval to deploy. It does not
reproduce vehicle identifiers, route identifiers, or log data, and it does not
independently verify the recorded-traffic observations cited in source comments.

## 1. Scope and traceability

Comparison requested and performed:

```text
git diff 98ae18c9..2348fbf7 -- opendbc/safety
```

Run in a clean worktree of `adkramer/opendbc` (`telluride-lq2-palisade-panda`).
Both endpoint commits were resolved locally and their remote-tracking refs
matched:

| Role | Commit | Ref used for traceability |
| --- | --- | --- |
| Base | `98ae18c9ee1c0183039c4d0132b12a9ad5f80bfc` | `origin/palisade-lx3-hda2` (`aron613/opendbc`) |
| Candidate tip | `2348fbf7670f4d6305de3b85c7ba8089f636445f` | `telluride/telluride-lq2-palisade-panda` (`adkramer/opendbc`) |
| The only `opendbc/safety` commit in range | `cf364e6795419a24cb361a5b7ef24e46bf4e29fa` | `telluride/telluride-lq2-hybrid-dev` |
| Later proxy/clamp commit | `2348fbf7670f4d6305de3b85c7ba8089f636445f` | same branch |

History check:

```text
git log --reverse --format=%h 98ae18c9..2348fbf7 -- opendbc/safety
# cf364e6
```

Only `cf364e6` touches the safety directory. `c528c6b`, `4e1735b`, `cb342f4`,
and `2348fbf` do not. `git diff cf364e679..2348fbf7 -- opendbc/safety` is empty,
so the safety-directory content of the candidate is exactly the `cf364e6`
change; later work in this range is car-layer only. The candidate is five linear
commits ahead of the base.

Directory diff extent: **4 files, +340 / -9**.

| File | Lines | Nature |
| --- | --- | --- |
| `opendbc/safety/modes/hyundai_canfd.h` | +78 / -6 | functional RX-check macro and branch changes |
| `opendbc/safety/modes/hyundai_canfd_angle_models.h` | +4 / -3 | **comment-only** |
| `opendbc/safety/modes/hyundai_common.h` | +1 / -0 | new safety-param flag constant |
| `opendbc/safety/tests/test_hyundai_canfd.py` | +257 / -0 | new host tests only; no existing test edited |

`safety.h` and `declarations.h` are not touched by this delta.

## 2. Exact inventory

### 2.1 New opt-in safety-param flag

`opendbc/safety/modes/hyundai_common.h:20`:

```c
HYUNDAI_PARAM_SP_CANFD_TELLURIDE_HYBRID_RX = 32,  // ACCELERATOR_ALT (0x105) counter advances by 2 per frame (2027 Telluride hybrid)
```

- It is an **SP** (`current_safety_param_sp`) bit, not a stock-safety bit.
- Bit 5 (value 32) was unused in the base enum. The angle-model field occupies
  bits 11–14, so there is no overlap.
- The Python mirror is `HyundaiSafetyFlagsSP.CANFD_TELLURIDE_HYBRID_RX = 32` in
  `opendbc/sunnypilot/car/hyundai/values.py:18`. That file is outside
  `opendbc/safety` but was added in the same commit so the car layer can set the
  bit.
- The bit is only interpreted on the non-longitudinal, LKA-steering CAN-FD path
  (see 2.4).

### 2.2 Shared non-gas RX checks refactor

`opendbc/safety/modes/hyundai_canfd.h:42-53` extracts the three platform-invariant
checks into `HYUNDAI_CANFD_COMMON_RX_CHECKS_NON_GAS(pt_bus)`:

| Address | Signal role | Length | Frequency | Counter | Checksum | Quality flag |
| --- | --- | --- | --- | --- | --- | --- |
| `0x175` | TCS (brake) | 24 B | 50 Hz | +1 | checked | ignored |
| `0x0A0` | wheel speeds | 24 B | 100 Hz | +1 | checked | ignored |
| `0x0EA` | MDPS | 24 B | 100 Hz | +1 | checked | ignored |

`HYUNDAI_CANFD_COMMON_RX_CHECKS` now keeps its gas slot
(`0x35` / `0x100` / `0x105`, 32 B, 100 Hz, +1) and appends the new non-gas macro.
The three duplicated definitions are byte-for-byte the same as the base lines
they replace. This is a refactor for reuse, not a behavior change for existing
CAN-FD cars.

### 2.3 Telluride hybrid RX-check sets

`opendbc/safety/modes/hyundai_canfd.h:81-105` adds four macros. All inherit the
non-gas checks above and differ only in the gas slot and button checks:

| Macro | Accelerator check | Button check(s) |
| --- | --- | --- |
| `HYUNDAI_CANFD_TELLURIDE_HYBRID_COMMON_RX_CHECKS` | `0x105`, 32 B, 50 Hz, max counter `0xFF`, `counter_step = 2`, checksum checked | none |
| `..._STD_BUTTONS_RX_CHECKS` | same | `0x1CF`, 8 B, 50 Hz, max counter `0xF`, checksum ignored |
| `..._ALT_BUTTONS_RX_CHECKS` | same | `0x1AA`, 16 B, 50 Hz, max counter `0xFF`, checksum ignored |
| `..._ALT_WHEEL_BUTTONS_RX_CHECKS` | same | `0x1AA` liveness plus `0x10B`, 16 B, 25 Hz, max counter `0xFF`, `counter_step = 2`, checksum checked |

Key behavior difference from the generic gas slot:

- The generic slot accepts **three alternatives** (`0x35`, `0x100`, `0x105`) at
  100 Hz and a +1 counter. The Telluride slot accepts **only `0x105`**, at 50 Hz,
  with an exact +2 counter.
- Rationale: the source comments state that this platform exposes no `0x35` and
  no E-CAN `0x100`, and that its `0x105` steps by 2. With the generic slot, the
  gas check could not validate from this car's traffic, so controls could not be
  allowed. The Telluride set matches the reported stream while keeping the
  checksum and exact-step checks.
- This is a narrowing, not a relaxation: the checksum and quality-flag treatment
  are unchanged, and only the declared step of 2 is accepted. A repeated frame
  (+0), a frame from a normal +1 source, or any other step remains invalid.
- `0x105` is not a new address for the panda: it was already the third
  alternative in the generic gas slot. What changes is the accepted rate and
  counter step, and the removal of the other two alternatives for the flagged
  car.
- Listing only one address also prevents `get_addr_check_index()` from locking
  onto a different accelerator message that is absent or non-advancing on this
  platform. The base comment for the LX3 half-rate set documents the same
  rationale.
- The three static RX arrays each add the existing
  `HYUNDAI_CANFD_SCC_ADDR_CHECK(1)`: `0x1A0`, 32 B, 50 Hz, +1, checksum checked,
  on bus 1.
- All Telluride checks set `ignore_quality_flag = true`, matching the existing
  Hyundai CAN-FD checks. None of the new gas/button checks set `ignore_checksum`;
  the gas message, `0x10B`, and the inherited non-gas checks are
  checksum-validated, while `0x1CF` / `0x1AA` are not, exactly as in the
  inherited sets.

`opendbc/safety/modes/hyundai_canfd.h:575-589` defines three static `RxCheck`
arrays for these sets. They are selectable only in the non-longitudinal
LKA-steering branch.

### 2.4 Gating and branch behavior

`opendbc/safety/modes/hyundai_canfd.h:485-487`:

```c
const bool hyundai_canfd_telluride_hybrid_rx =
    GET_FLAG(safety_setup.current_safety_param_sp, HYUNDAI_PARAM_SP_CANFD_TELLURIDE_HYBRID_RX) &&
    safety_setup.hyundai_hybrid_gas_signal &&
    !hyundai_canfd_half_rate_counters;
```

Requirements: SP flag set **and** stock `HYBRID_GAS` set (which makes `0x105`
the decoded gas input in the rx hook) **and** the LX3 half-rate flag clear.

Selection (`hyundai_canfd.h:595-620`):

| Conditions | Selected RX set | `0x10B` decode / TX enabled? |
| --- | --- | --- |
| LKA-steering, alt buttons, half-rate, wheel-buttons | existing LX3 `0x100` +2 / `0x10B` set | yes |
| LKA-steering, alt buttons, half-rate, no wheel-buttons | existing LX3 half-rate `0x100` +2 set | no |
| LKA-steering, alt buttons, Telluride, wheel-buttons, **no** half-rate | Telluride `0x105` +2 + `0x1AA` + `0x10B` set | yes |
| LKA-steering, alt buttons, Telluride, no wheel-buttons, no half-rate | Telluride `0x105` +2 + `0x1AA` set | no |
| LKA-steering, alt buttons, no Telluride, no half-rate | existing alt-buttons set | no |
| LKA-steering, standard buttons, Telluride, no half-rate | Telluride `0x105` +2 + `0x1CF` set | no |
| LKA-steering, standard buttons, no Telluride | existing standard set | no |
| Any longitudinal path | existing longitudinal sets; the Telluride flag is not consulted | no (for this branch) |

**Fallback semantics:** there is no fallback from a failed Telluride selection
to a more permissive Telluride check. If the flag and stock parameters do not
match the intended Telluride stream, the selected set is one that the intended
stream cannot satisfy: `safety_config_valid()` stays false, `controls_allowed`
is not granted, and the RX/tick paths exit controls. For the intended car this
is fail-closed rather than a relaxation of any check. The cost is availability:
a wiring or parameter drift can leave a supported car without controls until
the configuration is corrected.

The full LQ2 posture is the third row. It is the only Telluride branch that sets
`safety_setup.hyundai_canfd_alt_wheel_buttons = true` **without** the LX3
half-rate flag. The rx hook then decodes `0x10B` into cruise/main/MADS button
state, and the TX path uses the existing
`HYUNDAI_CANFD_LKA_STEER_MSG_ALT_WHEEL_BUTTONS_TX_MSGS` list at line 625.

### 2.5 TX behavior

No TX message list or TX hook logic is added or modified in `opendbc/safety` by
this delta. The full Telluride branch reuses the inherited LX3 list:

- `0x110` LKAS_ALT on bus 0
- `0x1CF` CRUISE_BUTTONS on bus 1
- `0x362` camera message on bus 0
- `0x10B` WHEEL_BUTTONS_ALT on bus 1

The inherited `0x10B` TX rule permits only exactly `0x01` (RES) while controls
are allowed, or exactly `0x08` (cruise toggle) while cruise is engaged and
controls are allowed. All other byte values are refused. Because the Telluride
branch newly enables this TX list on Telluride, the inherited tests for those
rules also run against the Telluride test classes (see 2.6).

### 2.6 Angle-model file: comment-only

`opendbc/safety/modes/hyundai_canfd_angle_models.h` changes are **comments only**
(+4 / -3). No enum value, table entry, clamp, or function body changes:

- Lines 12–13 now state that model ID 0 is a defined fallback, not evidence that
  baseline limits are correct for an unknown platform.
- Line 21 changes “most conservative” to “not a validation for other platforms.”
- Line 48 describes the unknown-ID return as a fallback, not a validation.

The actual clamp remains inherited: `hyundai_get_angle_model_id()` extracts bits
11–14 and returns `HYUNDAI_ANGLE_MODEL_BASELINE` (0) for IDs `>= COUNT`; valid ID
11 still selects the existing Palisade LX3 parameter row. The comment changes
reduce the chance of reading the fallback as a Telluride validation, but they do
not change runtime behavior.

### 2.7 Tests actually added

`opendbc/safety/tests/test_hyundai_canfd.py:964-1210` adds a shared mixin
(`_TellurideHybridRXChecks`), three concrete test classes, and eight new test
methods. The new classes also override `setUp()`/helpers where the inherited LX3
setup would install different flags or counter steps. No existing test was
changed.

New test methods in the mixin:

1. `test_rx_checks_satisfied_by_telluride_gas` — after `MAX_WRONG_COUNTERS + 1`
   cycles of all required messages, the RX configuration is valid.
2. `test_gas_counter_step` — +2 is accepted; the packer's default +1 and a
   repeated (+0) frame are rejected, and controls drop.
3. `test_counter_wrap` — the `252 → 254 → 0 → 2` wrap is accepted with only the
   expected first-frame wrong-counter count.
4. `test_wrong_bus_length_and_id_ignored_then_stale` — wrong bus, wrong length,
   and a nearby ID do not refresh the `0x105` check; after the 1 s lag threshold
   the configuration is invalid and controls drop.
5. `test_flag_requires_hybrid_gas_and_no_half_rate` — the Telluride flag without
   `HYBRID_GAS`, or combined with the LX3 half-rate flag, does not make the
   Telluride `0x105` +2 stream valid.

New test methods in
`TestHyundaiCanfdLKASteeringTellurideHybridAltWheelButtons`:

6. `test_rx_checks_require_telluride_hybrid_gas_and_wheel_buttons` — all three
   message groups (`0x105` +2, `0x1AA`, `0x10B`) are required together.
7. `test_telluride_flag_without_wheel_button_flag_keeps_alt_buttons` — with the
   Telluride flag but no wheel-buttons flag, the existing `0x1AA` posture is
   kept and `0x10B` is not read as buttons.
8. `test_lfa_button_off_then_next_press_is_a_new_edge` — `0x10B` LFA release
   reports not-pressed, so a later press is a fresh MADS edge.

The three concrete classes are:

- `TestHyundaiCanfdLKASteeringTellurideHybridRX` — standard `0x1CF` button
  variant with angle steering, LKA-steering, `HYBRID_GAS`, and the Telluride
  flag. Runs the five mixin methods plus the inherited angle-steering suite.
- `TestHyundaiCanfdLKASteeringAltButtonsTellurideHybridRX` — `0x1AA` variant.
  Reinstalls the Telluride flag set in `setUp()` because the inherited LX3
  `setUp()` installs different flags.
- `TestHyundaiCanfdLKASteeringTellurideHybridAltWheelButtons` — full LQ2
  posture (`0x105` + `0x1AA` liveness + `0x10B`). Runs the five mixin methods,
  the three methods above, and the inherited LX3 half-rate/wheel-button suite;
  its helper overrides make `0x105` and `0x10B` step by 2.

The inherited tests are part of the executed set when the file is run, but they
are not new test code introduced by this delta.

Limitations of the test evidence:

- The `0x105` tests use the DBC packer with an explicit `COUNTER`; they do not
  replay a real `0x105` capture. The `0x10B` real-frame test is inherited from
  the LX3 class and does not exercise Telluride-specific traffic.
- The tests exercise the safety library through synthetic hooks; they do not
  execute the car interface that sets the SP flag, nor the panda build.
- The test method `test_counter_wrap` sets the timer to zero and models the wrap
  with packer frames. It establishes the counter arithmetic, not on-vehicle
  timing.

## 3. Original safety change vs later out-of-directory work

### 3.1 `cf364e6` — the original and only safety change

Subject: “hyundai: 2027 Telluride LQ2 hybrid control port.” It adds the
Telluride car port **and** the safety work above: the SP flag, the Telluride
`0x105` RX sets, the branch selection, the comment corrections in the angle-model
header, and the eight safety test methods. The car-layer port is outside this document's
scope, but it is the same commit.

### 3.2 Later commits in range, outside `opendbc/safety`

| Commit | Subject | Safety-directory impact | Relevance |
| --- | --- | --- | --- |
| `c528c6b` | Telluride LQ2 ACC/HDA lateral behind the ADRV relay watchdog | none | carstate/relay watchdog |
| `4e1735b` | expose Telluride steering confirmation for display | none | display/relay state |
| `cb342f4` | blend Telluride steering override gain toward LX3 | none | torque-gain blend (`HANDOFF_BLEND = 0.8`), not angle clamp |
| `2348fbf` | clamp Telluride steering with Palisade Panda model | none | angle-model proxy and Python pre-clamp |

### 3.3 `2348fbf` — the latest proxy and clamp

This commit is the latest in the range and is **entirely outside**
`opendbc/safety`. It changes:

- `opendbc/car/hyundai/telluride.py:429-434` — on the supported, angle-steering
  Telluride path, clear the model-ID field and encode existing Palisade LX3
  model ID 11 as a local candidate proxy. Unsupported fingerprints are left on
  the base model-0 encoding; they are `noOutput` anyway. The source text calls
  this “not measured/proven.”
- `opendbc/car/hyundai/carcontroller.py:48-56,165-168,209` — build a second
  `VehicleModel` from the same `safetyParam` model ID and pass it as
  `safety_vm` when applying angle limits.
- `opendbc/car/lateral.py:151-166` — when `safety_vm` is present, combine its
  rate and absolute-angle bounds with the primary model's by taking the minimum
  of each; the single resulting limit is applied before TX.

What it does **not** do:

- It does not add or change any `opendbc/safety` C code, table entry, or model
  ID definition. The panda's existing angle-model table and unknown-ID clamp are
  unchanged.
- It does not create a measured Telluride model. ID 11 still means Palisade LX3
  physics; the docstring and log explicitly say it is a proxy, not a Telluride
  validation or a proven LQ2 limit.
- The Python `safety_vm` limit is a pre-filter intended to avoid sending a
  request the panda will reject. The panda remains the enforcing boundary; if the
  Python calculation and the panda disagree, the panda's TX hook still applies
  its own limit, and a dropped request is handled by the relay watchdog, not by
  relaxing the panda check.

For traceability, the model-ID proxy is **not** part of the safety diff under
review. The safety diff's only angle-model changes are the comment-only edits in
2.6; at `cf364e6` the Telluride car layer still used the model-0 fallback.

## 4. What is inherited rather than introduced here

The Telluride change builds on the Palisade/LX3 base at `98ae18c`:

- **Exact-step counter support** — `counter_step` in `CanMsgCheck`
  (`opendbc/safety/declarations.h:196` at the candidate) and the `update_counter`
  implementation (`opendbc/safety/safety.h:139-147`). Both are present in the
  base and untouched by this delta. Without them, `.counter_step = 2U` would not
  compile or would not enforce the step.
- **LX3 half-rate gas check** — `HYUNDAI_CANFD_HALF_RATE_GAS_COMMON_RX_CHECKS`
  at base `opendbc/safety/modes/hyundai_canfd.h:67`, including the +2 `0x100`
  check and the rationale for omitting `0x105`.
- **LX3 wheel-button RX/TX path** — `HYUNDAI_CANFD_ALT_WHEEL_BUTTONS_RX_CHECKS`
  at base line 84, the `0x10B` decode, the `0x10B` TX rule, and
  `HyundaiSafetyFlagsSP.CANFD_ALT_WHEEL_BUTTONS = 512`.
- **Angle-model infrastructure** — the model-ID extraction/clamp, the table with
  ID 11, and the `ANGLE_STEERING_MODEL_BY_CAR` mapping.
- **Test harness** — `TestHyundaiCanfdAngleSteering`,
  `TestHyundaiCanfdLKASteeringAltAngle`, the alt-button class, and the LX3
  half-rate/wheel-button class, which the new classes reuse.
- **Car-layer flag wiring (outside safety)** — the Hyundai interface mirrors
  `HyundaiFlags.CANFD_ALT_WHEEL_BUTTONS` into the SP wheel-buttons flag, and the
  Telluride interface sets `CANFD_TELLURIDE_HYBRID_RX` only for the supported
  hybrid configuration. The safety code assumes that wiring; it does not verify
  it.

## 5. Upstream comparison scope

- The comparison here is **only** base `98ae18c` → candidate `2348fbf`. That is
  the scope that answers “what did this Telluride work change relative to its
  Palisade base.”
- The base is a merge commit (`98ae18c`) whose parents are `af39278` and
  `498a75e`. It describes itself as a merge of upstream
  `hkg-angle-steering-2025` into the Palisade branch, with the LX3 work ported to
  the new layout.
- The locally available upstream ref `sunnypilot-upstream/hkg-angle-steering-2025`
  resolves to `07494205597152e37065ac6d01a02e13c0d788f3`. Spot checks in that
  ref:
  - `counter_step` does not appear in `opendbc/safety`.
  - The Telluride macro/flag names introduced here do not appear.
  - A directory-level diff from the base to that ref is dominated by the base's
    local LX3 additions (and is not a clean upstream-only diff).
- Therefore this document does **not** claim that upstream contains or has
  accepted the Telluride safety change, the `counter_step` extension, or the LX3
  wheel-button path. A full comparison against `commaai/opendbc` master was not
  performed; this clone has no such remote configured.

## 6. Verification performed for this document

Actual checks and their meaning:

| Check | Result |
| --- | --- |
| `git rev-parse` on both endpoints and the safety commit | hashes match the table above |
| `git log --reverse ... -- opendbc/safety` | only `cf364e6` |
| `git diff --stat 98ae18c9..2348fbf7 -- opendbc/safety` | 4 files, +340 / -9 |
| `git diff cf364e6..2348fbf7 -- opendbc/safety` | empty |
| `git diff 2348fbf7^..2348fbf7 -- opendbc/safety` | empty (latest commit is car-layer only) |
| compile of `opendbc/safety/tests/libsafety/safety.c` with harness-style flags (`-Wall -Wextra -Werror -nostdlib -fno-builtin -std=gnu11 -Wno-pointer-to-int-cast -DALLOW_DEBUG -fPIC`, WSL Ubuntu `cc` 15.2.0) | `COMPILE_OK` |

The compile check establishes that the C sources at the candidate build with the
test harness flags. It does not establish runtime behavior.

**Host safety suite:** On commit `2348fbf7`, ran
`python -m unittest discover -s opendbc/safety/tests` in the openpilot WSL
virtual environment. The default UBSan run reported 13,062 tests, including
1,172 skips, with no failures or errors. The `SAFETY_COVERAGE=1` run reported the
same results. The fork's gcovr thresholds passed: 100% line coverage and
100% branch coverage (2,318 of 2,318 branches in the report). No replay or
on-vehicle test was performed as part of the naming and documentation work.

## 7. Risks and outstanding work

1. **Host tests and vehicle validation are separate.** The suite and coverage
   results describe the host build and exercised conditions. They do not
   establish that the Palisade proxy is appropriate for the Telluride.
2. **Exact +2 and 50 Hz are hard assumptions.** If the gateway drops or
   duplicates frames, or a different firmware relays at a different rate, the
   Telluride gas check can never validate or will invalidate after
   `MAX_WRONG_COUNTERS`. That is fail-closed, but it is an availability failure,
   not a graceful degradation.
3. **Flag composition is only host-tested.** The car interface must set
   `CANFD_TELLURIDE_HYBRID_RX`, `HYBRID_GAS`, alt buttons, and wheel buttons
   together. If any of that wiring drifts, the panda will select a config the
   supported car cannot satisfy. The car-layer state tests that assert the exact
   parameter composition were not run here and are outside this document's diff.
4. **The standard-button and no-wheel Telluride branches are not the supported
   interface path.** The Telluride interface sets alt buttons and wheel buttons,
   and its supported E-CAN fingerprint set excludes received `0x1CF` and `0x100`.
   Those two Telluride safety branches are therefore test/reachability variants;
   they should not be described as the car's normal posture.
5. **Test fidelity.** The new gas tests use synthetic packer frames with explicit
   counters, not a real `0x105` capture. The inherited `0x10B` real-frame test is
   LX3 data. A Telluride-specific replay would be needed to support claims about
   actual source traffic; this document makes none.
6. **Proxy limits are unmeasured.** Model ID 11 is Palisade physics. The later
   Python `safety_vm` pre-clamp can only reduce requests relative to the primary
   model; it does not validate the proxy for Telluride, and it does not replace
   the panda's enforcement. A mismatch can cause rejected requests or lost
   steering assistance. A proxy that is too permissive could also allow
   commands inappropriate for the Telluride even when both checks pass.
7. **Refactor surface.** `HYUNDAI_CANFD_COMMON_RX_CHECKS_NON_GAS` touches every
   CAN-FD configuration that uses the common macro. The replacement lines are
   identical, but the full suite should confirm no config regression.
8. **No compliance or deployment conclusion.** Nothing here establishes ISO
   26262, UL 4600, or any other compliance status, and nothing here authorizes
   use on a vehicle. The angle-model comments themselves say the fallback and
   proxy are not validations.

## 8. References

- Base commit:
  [`98ae18c9ee1c0183039c4d0132b12a9ad5f80bfc`](https://github.com/aron613/opendbc/commit/98ae18c9ee1c0183039c4d0132b12a9ad5f80bfc)
  (`opendbc/safety/modes/hyundai_canfd.h` at base:
  https://github.com/aron613/opendbc/blob/98ae18c9ee1c0183039c4d0132b12a9ad5f80bfc/opendbc/safety/modes/hyundai_canfd.h)
- Candidate tip:
  [`2348fbf7670f4d6305de3b85c7ba8089f636445f`](https://github.com/adkramer/opendbc/commit/2348fbf7670f4d6305de3b85c7ba8089f636445f)
- Safety commit:
  [`cf364e6795419a24cb361a5b7ef24e46bf4e29fa`](https://github.com/adkramer/opendbc/commit/cf364e6795419a24cb361a5b7ef24e46bf4e29fa)
- Candidate safety file:
  https://github.com/adkramer/opendbc/blob/2348fbf7670f4d6305de3b85c7ba8089f636445f/opendbc/safety/modes/hyundai_canfd.h
- Candidate flag file:
  https://github.com/adkramer/opendbc/blob/2348fbf7670f4d6305de3b85c7ba8089f636445f/opendbc/safety/modes/hyundai_common.h
- Candidate angle-model file:
  https://github.com/adkramer/opendbc/blob/2348fbf7670f4d6305de3b85c7ba8089f636445f/opendbc/safety/modes/hyundai_canfd_angle_models.h
- Candidate safety tests:
  https://github.com/adkramer/opendbc/blob/2348fbf7670f4d6305de3b85c7ba8089f636445f/opendbc/safety/tests/test_hyundai_canfd.py
- Later proxy/clamp commit:
  https://github.com/adkramer/opendbc/commit/2348fbf7670f4d6305de3b85c7ba8089f636445f
- Reproduce the scoped diff:
  `git diff 98ae18c9ee1c0183039c4d0132b12a9ad5f80bfc..2348fbf7670f4d6305de3b85c7ba8089f636445f -- opendbc/safety`
