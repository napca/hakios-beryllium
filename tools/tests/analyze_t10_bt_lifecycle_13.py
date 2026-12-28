"""Replay overlapping T10/13 captures. Count process identities, never repeated log text as exits."""
from pathlib import Path
import hashlib, json, re


def replay(B):
    outcome = json.loads((B/'t10-ui-outcome-13.json').read_text())
    wait = json.loads((B/'t10-ui-13-background-wait.json').read_text())
    times = sorted(map(int, wait['samples_by_uptime_us']))
    launches = {}
    explicit_exits = set()
    for name, digest in outcome['sha256'].items():
        data = (B/'logs-t10-ui-13'/name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'Capture checksum mismatch: {name}')
        lines = data.decode(errors='replace').splitlines()
        for i, line in enumerate(lines):
            if re.search(r'bluetoothd\[\d+\].*(?:exit|ends by signal)', line, re.I):
                explicit_exits.add(line)
            match = re.search(r'objc\[(\d+)\]: Class LeAdvertisingMetric .*?/usr/sbin/bluetoothd ', line)
            if not match:
                continue
            pid = match[1]
            if pid in launches:
                continue
            end = next((j for j in range(i+1, len(lines)) if 'LeAdvertisingMetric' in lines[j]), len(lines))
            region = lines[i:min(end, i+150)]
            def anchor(seq):
                for entry in seq:
                    m = re.search(r'tl: a (\d+) ',entry)
                    if m:
                        return int(m[1])
            before = anchor(reversed(lines[max(0,i-200):i]))
            after = anchor(lines[i+1:min(end,i+201)])
            launches[pid] = dict(capture=name, line=i+1, before_loop_us=before, after_loop_us=after,
                bracketed_inside_wait=bool(before and after and times[0]<=before<=after<=times[-1]),
                nearby_no_device=any('bluetoothd: No bluetooth on this device.' in e for e in region),
                nearby_bad_mac=any('Not a valid MAC address' in e for e in region),
                nearby_no_service=any('Unable to match bluetooth service' in e for e in region))
    return dict(distinct_pids=len(launches), observations=launches, explicit_exit_lines=sorted(explicit_exits),
        loop_bracketed_during_wait=sum(v['bracketed_inside_wait'] for v in launches.values()),
        nearby_no_device_count=sum(v['nearby_no_device'] for v in launches.values()),
        limits='Adjacent loop timestamps are approximate. Messages without PIDs are contextual only. Neither exit status nor a causal XPC failure follows from launch count.')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('evidence', type=Path)
    print(json.dumps(replay(parser.parse_args().evidence), indent=2))
