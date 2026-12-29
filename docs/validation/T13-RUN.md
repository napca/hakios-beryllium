# T13 run procedure — WCN3990 Wi-Fi (remoteproc, modem, ath10k)

This is the runnable procedure for T13. It says how a run is prepared, which
stages of the Wi-Fi stack have to answer before the next one is attempted,
which boot arguments and log lines carry the evidence, and what the observer
must record. It does **not** qualify anything: T13 stays `[ ]` until every layer
below has a recorded run satisfying its own evidence row.

It also states the offline truth first: **Wi-Fi is not working on this phone.**
No association, DHCP lease or traffic has been demonstrated. The WCN3990 board
description and backend identity pass host tests, the firmware/WLFW code
exists, and shared LX now has closed-fail WCN3990 routing for DMA, firmware,
remote-ready and interrupt callbacks plus an explicit SNOC MMIO ownership API.
The ath10k bus now claims that ownership in `lx_start()` before the platform
probe and releases it in `stop_generation()` only after platform stop, worker
drain, IRQ detach and DMA-pool completion; a failed claim returns `EBUSY`, and
a failed teardown retains the claim. Because a claim still requires the
explicit `wifi_lx=2` start path, `lx_os_map_registers()` continues to refuse
the SNOC register window otherwise (`lx: WCN3990 SNOC MMIO has no owner; not
mapped`). None of this has been exercised on hardware. A run below is a
diagnostic sequence, not an enabling recipe.

## What this procedure inherits

The run mechanics are the ones already used for T10, T11 and T12, and for the
storage probe:

- A fresh, never-attempted candidate in a private run directory, bound by exact
  hashes (payload, config, kernel, root, identity, resident image).
- One bounded RAM boot: `fastboot boot resident.img` (RAM only), then
  `fastboot stage run-payload.bin` and `fastboot oem run`. Nothing is flashed.
- `Misc.Debug.ReturnAfter=0` in the configuration and exactly one
  `loader_return_after=<60–300>` on the kernel command line
  ([firmware-storage-probe-beryllium.md](https://github.com/napca/hakios-xnu-kernel/blob/61c0ff3c878528333f812cd96d05c0fea8df4c57/Documentation/firmware-storage-probe-beryllium.md)).
- Read-only guards in every boot argument set: `ufs_write=0`, `ufs_oops_log=0`,
  `var_apfs=0`. The protected regions (`oops`, `logdump`, `boot`) are read back
  before and after and must be byte-identical.
- Recovery to the rooted Android `beryllium` boot is verified after the window,
  and the run is recorded as such even when the return banner is absent.

A T13 run is a **new** run: it may not reuse a consumed T10, T11 or T12
candidate. The baseline boot arguments are the guards with Wi-Fi/modem disabled
(`wifi=0`, `wifi_lx=0`, `modem=0`); any `mi8rp_*` enabling argument is a separate,
explicitly reviewed change to that baseline, never a default.

## Gate that applies to every layer here

The physical run is gated exactly as T10–T12 are: an independent read-only
review of the exact candidate, then the owner's explicit authorization naming
that candidate's hashes, the empty diagnostic write ranges, the bounded
duration, and the recovery conditions, and an owner-present observer. Without
all three, no layer below may be recorded as tested.

Each layer is attempted in order. A lower layer that did not answer stops the
run before the next layer's enabling arguments are added; copying several
enabling arguments into one boot does not prove any of them.

## What is already established offline, and what is not

Established by source and host checks (no device access):

- `configs/beryllium/soc.dtsi` describes WCN3990: MMIO `0x18800000` /
  `0x800000`, SMMU `0x15000000` stream `0x40` mask `1`, level-high trigger,
  12 wired CE interrupts at **GIC INTIDs 446–457** (SPI 414–425 plus the 32
  GIC offset), RF clock `rfclka2`, clock name `cxo_ref_clk_pin`.
  `configs/beryllium/board.dts` adds five supplies (`ldoa5`, `ldoa7`, `ldoa17`,
  `ldoa25`, `ldoa23`) with their voltage ranges, the calibration variant
  `xiaomi_beryllium`, the host-cap policy `skip`, and the reserved regions
  (`wlan-msa 0x8e300000 + 1 MiB`, `rmtfs 0xf6301000 + 2 MiB`,
  `adsp 0x8c500000 + 30 MiB`, `mpss 0x8e400000 + 120 MiB`,
  `mba 0x96900000 + 2 MiB`).
- `hakios_wifi_snoc_described()` and `hakios_wcn3990_startup_ready()` validate
  that description. The source calls the latter an admission gate, not proof
  of hardware readiness; the host tests assert the same
  (`boards_test.py` 116 tests, `lx_snoc_description_test.py` 27 scenarios,
  `wifi_backend_identity_test.py` 24 policy/wrapper combinations,
  `boards.py check` 3 boards / 3 SoCs).
- `kernel/build.sh` selects the ath10k object explicitly through
  `WIFI_BACKEND=ath10k|ath11k|none` (default `none`) and
  `select_backend.py` records path and SHA-256. The ath10k input pin was
  verified host-only against the Linux 7.0.14 archive (70 driver/regulatory
  files, 9 tests; see [VALIDATION.md](VALIDATION.md)). The active local stage
  still differs in seven files and is refused by `stage-ath10k.py`; no full
  kernel link or runtime object identity has been proven on the phone.

Not established, and required before any layer can pass:

- **Offline routing exists but no hardware path is proven.** Shared LX now uses
  a closed-fail route: only a board matching the validated WCN3990 descriptor
  and ATH10K backend reaches `mi8_wsmmu_map()` (identity mapping),
  `mi8_lx_firmware()`, `mi8_lx_fw_ready()` and `mi8_lx_irq_lines()`; the
  WCN6750/ATH11K path is preserved unchanged, and mismatched or unknown boards
  fail closed with no hardware callbacks. Host tests cover admitted, refused,
  invalid-range and quarantine cases, but none of these callbacks has run on
  the phone. `lx_os_option()`, `lx_os_radio_address()` and `lx_os_network()`
  remain shared data providers (boot arguments / small-image data), not
  hardware callbacks.
- **SNOC MMIO ownership is claimed only by the ath10k bus start path.** The
  explicit `lx_snoc_mmio_claim()` / `lx_snoc_mmio_release()` contract (wrapped
  as `lx_os_snoc_mmio_claim()` / `lx_os_snoc_mmio_release()` for the driver)
  permits mapping only the exact descriptor window and only while that board
  owns the claim. The bus claims before the platform probe and releases after
  platform stop, worker drain, IRQ detach and DMA-pool completion; claim
  refusal returns `EBUSY`, and a failed teardown retains the claim. Release
  refuses once any mapping exists because there is no unmap API: callers must
  stop and drain users first. Without an explicit start, ownership is unclaimed
  and `lx_os_map_registers()` refuses, so the radio remains disabled by
  default.
- **Loader reservations are now extended offline, but not physically verified.**
  The stock boot DTBs omit the reference RMTFS reservation at
  `0xf6301000` + 2 MiB (present in `ref-linux/sdm845-xiaomi-beryllium-common.dtsi`);
  OpenDuet `read_tree()` now adds that exact beryllium reservation when absent,
  so it is subtracted from usable RAM and excluded from the EFI conventional
  map, loader window/low-DMA and XNU window. `workbench/adsp_memory_test.py`
  now checks all five Wi-Fi/remoteproc ranges (ADSP, WLAN MSA, MPSS, MBA,
  RMTFS) are reserved and excluded from window selection, low-DMA, forced-base
  attempts and standalone allocations; it passes 5 DTBs x 2 resident models
  under normal and sanitized builds with 22 reservations. This is a source/DTB
  audit on modeled RAM: no on-device EFI-map or XNU placement was captured, and
  firmware/calibration ownership is still unproven. Retained boot images
  (including candidate-09) embed the pre-reservation loader, so a fresh T13
  candidate must rebuild and independently review the loader before the
  physical gate; `adsp_loader_image_test.py` intentionally reports the
  source/image mismatch for retained images. The earlier seven-file read probe
  also did not determine which board file the radio should use.
- The descriptor lists five supplies including `ldoa23`; the imported
  `wlan_power()` table was corrected offline on 2026-12-27 from four supplies
  (`ldoa5/7/17/25`, L17 1300 mV) to all five at the board reference voltages
  (L5 800 mV, L7 1800 mV, L17 1304 mV, L25 3300 mV, L23 3300 mV). No power
  operation has been run; the live icnss wiring and regulator setpoints still
  need hardware validation.

## Layer 0 — inputs, provenance and firmware files

Nothing is started here. This layer records what the candidate is allowed to
read and what the firmware files are.

- Confirm the candidate's board description carries the corrected CE INTIDs
  `446–457` (not raw SPI numbers `414–425`), the five supplies, the calibration
  variant and the five reserved memory regions above.
- Confirm the ath10k object was built from the pinned input (`WIFI_BACKEND=ath10k`
  and the selection manifest), not from an arbitrary leftover `.o`.
- Firmware files come from the phone's `modem` partition `image/<name>` first
  (or the small image's `fw/<name>`), and the firmware exchange is
  `wlanmdsp.mbn` over WLFW/QRTR. A file being readable is a provenance entry,
  not firmware load or authentication success. Record each file name, size and
  source path reported by `mi8_lx_firmware()`:
  `mi8rp: lx: firmware <name>: modem partition image/<name>, <n> bytes`,
  `... fw/<name> of the small image, <n> bytes`, or
  `... NOT FOUND`.
- The WLFW board-file path reports `mi8rp: wlfw: the firmware reports board id
  %#x chip id %#x` and either `mi8rp: wlfw: board file %s` or
  `mi8rp: wlfw: no board file %s for board id %#x`. The board-name mapping has
  dipper/Android assumptions; an accepted board file must be recorded, not
  assumed from the name.

Pass for this layer: candidate hashes match the review, firmware/object inputs
match their recorded provenance, and any read-only file inventory is recorded
with sizes and paths. This layer cannot start the radio.

## Layer 1 — modem/remoteproc and power

Diagnostic arguments in this layer are separate probes. Use one at a time,
under the gate above, on a fresh candidate:

- `mi8rp_wlan=1` — read-only look at SMMU stream `0x40` and the RPMh command
  database. Expected seams: `mi8rp: wlan: ... match registers are in use; ...
  cover stream 0x40...`, `mi8rp: wlan: cmd-db "..." is at %#x`, and
  `mi8rp: wlan: done: nothing was written`. `mi8rp_wlan=2` (or higher) is *not*
  this look; it is the supply experiment `wlan_power_experiment()` and logs
  `mi8rp: wlan: the supplies are ON/OFF`.
- `mi8rp_mss=1` — clocks and vote word read (W2a): `mi8rp: mss: clocks:%s;
  vote word %#x`, `mi8rp: mss: W2a done: nothing was written`.
- `mi8rp_mss=2` — clock/rail writes and readback (W2b): `mi8rp: mss: W2b done:
  ...`.
- `mi8rp_mss=4` — MP_ASSIGN of the modem's memory and readback (W2d):
  `mi8rp: mss: %s %#x..%#x: owners ...`, `mi8rp: mss: W2d done: ...`.
- `mi8rp_mss=5` — start Q6 on the MBA and wait for it to answer (no modem
  image loaded): `mi8rp: mss: THE MODEM SAYS IT IS UP: "slave-kernel" ...`,
  `... THE MODEM RUNS BUT HAS NOT SAID "UP"`, or `... NOT A WORD FROM THE
  MODEM`.
- `mi8rp_mss=6` — the historical extended diagnostic that panicked before the
  25 s log flush. Do not repeat it as a first probe. If a future reviewed
  candidate proposes it, it needs its own stop conditions and evidence plan.

Additional stop/retention seams: `mi8rp: mss: a port did not answer the halt`,
`mi8rp: mss: THE MODEM PORT IS STILL BUSY`, `mi8rp: mss: THE MODEM PORT WOULD
NOT QUIESCE`, `mi8rp: mss: prior runtime still retained; no restart or
ownership reset`, and `mi8rp: mss: the reset sequence done: ...`. A failed halt,
assign or teardown is retained, not retried as clean.

Pass for this layer: the chosen probe's own done line appears, the logged
addresses/owners match the reviewed candidate, and the protected-storage
invariants and recovery hold. None of these lines proves Wi-Fi firmware loaded
or the controller answered.

## Layer 2 — WLFW and controller communication

The firmware service is WLFW on QRTR service 69. The firmware path is the
modem's (`mi8rp_wlfw` levels are parsed inside `modem_wlfw_start()`):

- `mi8rp_wlfw=1` — up to FW_READY.
- `mi8rp_wlfw=2` — also powers the chip and sends WLAN_CFG + WLAN_MODE.
- `mi8rp_wlfw=3` — powers the chip during MSA-info retries (diagnostic timing).
- `mi8rp_wlfw=4` — switches the supplies on before the modem starts and leaves
  them on.
- `mi8rp_wlfw=5` — requires a valid `rfclka2` address and a successful RF-clock
  vote before FW_READY.
- `mi8rp_servreg=1|2` — register as listener; `2` also holds WLFW back until
  `wlan_pd` is up.
- `mi8rp_bdf=1` — sends BDF_DOWNLOAD (the board's host-cap policy comes from
  the descriptor: `skip`; the eight-bit quirk is not sent when skipping).

Expected log seams:

- events: `mi8rp: wlfw: event SERVER_ARRIVE|MSA_READY|FW_READY|FW_DOWN|
  SERVER_EXIT|ERROR`;
- `mi8rp: wlfw: switching the radio's supplies on (as icnss does after CAP):
  on|NOT ALL ON`;
- `mi8rp: wlfw: MSA mapping refused; radio power remains off`;
- `mi8rp: wlfw: rfclka2 enable unconfirmed; FW_READY blocked`;
- `mi8rp: wlfw: start rc=%d`, `mi8rp: wlfw: enable rc=%d`,
  `mi8rp: wlfw: the GLINK link never came up`, `mi8rp: wlfw: create failed`;
- MSA ownership lines: `mi8rp: wlfw: msa %#llx +%#x secure=%d -> ...` and
  `mi8rp: wlfw: msa reclaim deferred at stop; ownership retained`.

Stop conditions: `FW_DOWN`, `SERVER_EXIT` or `ERROR` revoke readiness for the
boot; a failed MSA map or unconfirmed RF-clock vote blocks FW_READY; a failed
MMIO path, IRQ route or partial teardown is retained. Do not pass an argument
that promotes `mi8rp_lx` or `mi8rp_lxirq` until the offline LX routing and
ownership work has been independently reviewed and the physical gate is
satisfied. The bus claim/release lifecycle exists offline but has never run on
the phone; no hardware ownership or teardown observation exists.

Pass for this layer: the chosen WLFW level reaches the expected event/state,
board id/chip id and board file are recorded, and ownership/teardown lines are
present as required. A `FW_READY` event alone is a WLFW state observation, not
association or network evidence.

## Layer 3 — FW_READY, shared LX and wired interrupts

The admitted entry points check the descriptor and the observed state:

- `mi8_lx_fw_ready()` requires `hakios_wcn3990_startup_ready(board)`,
  `!rproc_stopping` and `wl_fw_ready`; it is a readiness gate only.
- `mi8_lx_turn()` waits for `wl_fw_ready` before starting LX.
- `mi8rp_lx` selects the imported ath10k/LX path, but access still requires the
  review-approved candidate and `wifi_lx=2` in the ath10k bus
  (`kernel/lx/src-ath10k/lx_ath10k_bus.c` accepts values at least 2).
- `mi8rp_lxirq=1` requests the wired copy-engine interrupts instead of periodic
  ring polling; `mi8_lx_irq_lines()` returns `MI8_LX_FIRST_INTID` (446, the GIC
  INTID for SPI 414) and the descriptor's 12 CE INTIDs must agree.

At present this layer still has no hardware observation. The ath10k bus
claims SNOC MMIO ownership through `lx_os_snoc_mmio_claim()` in `lx_start()`
before the platform probe; a refused claim logs `lx-ath10k: SNOC MMIO
ownership refused` and returns `EBUSY`. On stop, ownership is released only
after platform stop, worker drain, `lx_os_irq_detach_all()` and successful
DMA-pool completion; otherwise the claim stays held and logs `lx-ath10k: SNOC
MMIO ownership retained after stop`. Without that explicit start path,
`lx_os_map_registers()` refuses with `lx: WCN3990 SNOC MMIO has no owner; not
mapped`. The WCN3990 callback routing and ownership lifecycle exist offline
and are host-tested, but no hardware path has been observed. The procedure
still records the attempt's exact observation so offline work is not mistaken
for a hardware result: look for `lx: backend mismatch`, `lx: WCN3990 SNOC MMIO
has no owner; not mapped`, `lx-ath10k: SNOC MMIO ownership refused`,
`lx-ath10k: SNOC MMIO ownership retained after stop`, `mi8rp: lx: starting the
driver (hakios_lx_start)`, `mi8rp: lx: hakios_lx_start rc=%d`, and any `mi8rp:
lx: firmware ...` lines. A refusal is a blocker record, not a pass.

Pass requires: all lower layers answered, the reviewed LX callback route is
actually linked, SNOC MMIO ownership is claimed and later stopped/drained
without an unretained failure, and the candidate's register access, firmware
handoff, interrupt/CE path and teardown are observed. None of that has been
observed on hardware today, so this layer remains blocked on physical
verification and on resolving the open ownership/provenance gaps above.

## Layer 4 — interface creation, association and traffic

Enable networking only after layers 0–3 answer. The relevant helpers are
`lx_os_network()`, `lx_os_radio_address()`, `lx_os_net_attach()` and
`hakios_lx_net_early()`; the last two attach the link behind `en0`. Expected
seams: `lx: the radio is the link behind en0`, `lx: EN0 HAS A LINK ALREADY...`,
and station/QRTR status lines from the imported driver.

Observer script, only if the lower layers passed:

1. Confirm the interface exists and is named/attached as reported in the log.
2. Attempt association with the configured SSID and state what the panel shows;
   record the exact timing and whether it succeeded.
3. Perform a controlled traffic test (for example an HTTP request to a
   known-local test endpoint) and record success/failure, latency and bytes.
4. State the network state before and after each step so the observer and logs
   can be compared.

Pass requires: interface created, association observed, DHCP/address obtained,
and a traffic exchange both the observer and the log confirm. No part of this
layer has been reached; there is no association evidence.

## Recording the run

Record the candidate hashes, every boot argument actually passed (including
the guards and the one return budget), each layer attempted in order, the exact
log lines quoted above, the observer's statements/timestamps, protected-storage
readback, recovery state, and every refusal or retained ownership. If a layer
is skipped or fails, record that and stop; do not add later enabling arguments
to the same run.

## What this procedure cannot claim

- It cannot qualify any T13 function. T13 remains `[ ]`; there is no Wi-Fi
  support, association, DHCP or traffic evidence on this unit.
- It is not an enabling recipe or permission to boot the phone. The physical
  gate (independent review + owner authorization naming hashes, empty write
  ranges, bounded duration, recovery + owner-present observer) is required
  first.
- Earlier `mi8rp_mss=4`/`5` observations and the `mi8rp_mss=6` panic are
  historical, unqualified diagnostics, not a current Wi-Fi result.
- Host tests and descriptor checks prove only offline code/schema behaviour;
  a compiled or linked ath10k object is not Wi-Fi support, and a WLFW
  `FW_READY` event is not network functionality.
- Snapshots in `device-evidence/poco-f1/` (for example
  `usb-route-host-20261213T065100Z/` and `snoc-init-20261214-r4/`) are host-only
  evidence unless a physical run says otherwise. Pixel 7 was not touched.
