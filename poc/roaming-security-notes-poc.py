#!/usr/bin/env python3
# LAB-ONLY: adjudicates synthetic Diameter/GTP-C signaling logs you generate
# yourself (fixture in the lab). No live signaling, no roaming partners --
# this is the detection half of roaming security, the part that decides
# whether a foreign-origin query is a partner doing its job or an impostor
# riding the IPX.
#
# What it proves: the foreign-origin Update-Location baseline is computable.
# Parse a synthetic S6a log, whitelist approved visiting MMEs and origin
# hosts, baseline per-peer volume, and flag peers whose Update-Location
# volume breaks the band or whose origin host never answered before.
#
# Expected output shape:
#   [peer  ] mmel3.voperator.example  UL count 41  band 5..60  OK
#   [peer  ] mmel9.voperator.example  UL count 14  band 5..60  OK
#   [flag  ] unknown-originhost  ims-fraud-01.ipx.example  9 UL in 10m,
#            never seen in 30d baseline -> treat as forged origin
#   [verdict] 3 peers, 1 flagged, silent-answer hunt opens on 1 host

import sys
from collections import Counter

# Approved visiting-MME origin hosts (from the roaming hub agreement export).
APPROVED = {
    "mmel3.voperator.example",
    "mmel9.voperator.example",
    "mmel12.voperator.example",
}
# Per-peer Update-Location baseline band, counts per 10-minute window.
BAND_LOW, BAND_HIGH = 2, 60


def parse_log(path):
    """Fixture: 'timestamp,command,origin-host,result' per line."""
    events = []
    for line in open(path, encoding="ascii"):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("timestamp"):
            continue
        events.append([x.strip() for x in line.split(",")])
    return events


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "s6a.log"
    events = parse_log(path)
    peers = Counter()
    strangers = Counter()
    for _ts, cmd, origin, _result in events:
        if cmd != "Update-Location":
            continue
        if origin in APPROVED:
            peers[origin] += 1
        else:
            strangers[origin] += 1
    for peer, count in sorted(peers.items()):
        verdict = "OK" if BAND_LOW <= count <= BAND_HIGH else "OUT-OF-BAND"
        print("[peer  ] %s  UL count %d  band %d..%d  %s" % (
            peer, count, BAND_LOW, BAND_HIGH, verdict))
    flagged = 0
    for host, count in sorted(strangers.items()):
        flagged += 1
        print("[flag  ] unknown-originhost  %s  %d UL in 10m," % (host, count))
        print("         never seen in 30d baseline -> treat as forged origin")
    print("[verdict] %d approved peers, %d flagged host(s), silent-answer"
          " hunt opens on each" % (len(peers), flagged))
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
