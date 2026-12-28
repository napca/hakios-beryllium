# Settings/UI qualification

Boot, rendering, a responsive Settings screen, and repeated responsive transitions
are separate milestones. A natural timed return and clean protected-region
comparisons do not prove UI stability.

## Read-only run review

Run from the public repository with a private run directory:

```sh
python3 -B tools/tests/review-ui-run.py /path/to/private/run
python3 -B tools/tests/test_review_ui_run.py
```

The reviewer reads the run manifest, image/kernel hashes, attempt/send/closure
markers, reported final-log binding and observer messages. It never invokes
device tools or writes to the run. A malformed marker still prevents reuse.
An old `phone_booted: false` or “never sent” note cannot override a later lock,
send intent or boot log. A consumed candidate stays consumed even if its outcome
is missing. Do not clear its lock or reuse its image.

Exit zero means the available records passed these limited cross-checks; an
incomplete run can pass them. It means neither authorization nor UI qualification.
The final-log hash/length is checked against the existing authentication report;
this is not independent authentication of the raw terminal record. Keep the
report private alongside the underlying evidence.

## Physical acceptance evidence

Select a fresh, never-attempted candidate with exact source, build, root, loader,
board and configuration bindings. Authorization must name that candidate and its
data policy, diagnostic write ranges, bounded duration and recovery conditions.
Recheck live identity, protected regions and backups with the qualified private
runner. The public source has disabled private logging/storage identities and
is not itself a launchable candidate.

With an observer present, record first responsive Settings, then ten successful
Settings → Home → Settings cycles. In each Settings visit, scroll a list and
open/return from a safe local page; confirm touch and Home remain responsive.
Record action times, response delays, freezes, blank screens and unexpected
restarts. Avoid connectivity toggles or unqualified peripheral tests. Wait for
the bounded natural Android return; follow the approved recovery procedure on
timeout rather than resetting or resending automatically.

Correlate the observations with the same Preferences PID and lifecycle records,
distinct watchdog events, bounded sampled threads, authenticated return and
storage/protection checks. If lifecycle evidence is insufficient, continuity
remains unknown. Repeated log-tail copies of one PID/reason are not separate
watchdogs or cycles. Treat extension watchdogs separately from Preferences.

The current tracer captures last saved registers for a bounded eligible-thread
subset; it cannot guarantee the blocked main thread is included. Its uptime and
`at` fields are boot-monotonic, not host wall time. Stack/action alignment needs
a measured same-clock anchor and uncertainty. Shared-cache image containment is
not function symbolication; application frames additionally need their actual
image load address and matching symbols. Missing samples do not prove health.

## December 28 evidence — T10 open

Attempt 09 stopped before RAM boot. Attempt 11 stopped after a USB protocol error. Both recovered manually. Reviews rejected 10 and 12. Attempt 13 showed stutter and a Settings freeze after Home and reopen. Attempt 14 increased only the sampled thread limit from 4 to 32. Its 300-second RAM run yielded 15 captures, Android recovery and identical pre/post hashes across 144 MiB of protected storage. Eight snapshots across 84 seconds matched the prior UIKit background notification → CoreBluetooth `_sendBarrier` → semaphore wait. Two Preferences processes suffered `0x8badf00d` watchdog termination. The 29 distinct bluetoothd PID markers from attempt 13 do not establish why the callback stalled. The 600-second retry overlay was offline only.

Timer expiry leaves `authenticated_return=false` and reason/code null. Smoothness and Settings reopen remain unqualified. All prior attempts are consumed. Require a fresh candidate, independent review of its exact hashes, separate owner authorization, an observer, bounded write-disabled RAM execution, protected readbacks and verified Android recovery. T11–T17 remain open.
