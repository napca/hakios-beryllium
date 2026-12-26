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
