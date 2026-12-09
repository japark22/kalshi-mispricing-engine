#!/usr/bin/env bash
# Snapshot loop for one GitHub Actions job.
#
# GitHub starts scheduled workflows hours late (see collect.yml), so the workflow asks
# for a run every hour and this script decides what that run does when it starts:
#   after 16:30 ET or at a weekend      -> leave at once
#   more than KME_EARLY_MIN before open -> leave at once; a later start will take over
#   otherwise                           -> wait for the open, then take a snapshot every
#                                          KME_LOOP_INTERVAL seconds until 16:30 ET or
#                                          until GitHub's 6-hour job limit is near
# Each snapshot is committed at once, so a cancelled job loses nothing.
set -u
INTERVAL=${KME_LOOP_INTERVAL:-900}
DEADLINE=$(( $(date +%s) + ${KME_LOOP_MAX_MIN:-335} * 60 ))

EARLY_MIN=${KME_EARLY_MIN:-120}

# Prints: after | early | before | open   (KME_NOW overrides the clock, for tests)
phase() {
  EARLY_MIN="$EARLY_MIN" python - <<'PY'
import os
import pandas as pd
now = os.environ.get("KME_NOW")
t = pd.Timestamp(now, tz="America/New_York") if now else pd.Timestamp.now(tz="America/New_York")
m = t.hour * 60 + t.minute
start = 9 * 60 + 50
if t.weekday() >= 5 or m > 16 * 60 + 30:
    print("after")
elif m < start - int(os.environ["EARLY_MIN"]):
    print("early")
elif m < start:
    print("before")
else:
    print("open")
PY
}

if [ "${1:-}" = "--phase" ]; then phase; exit 0; fi

n=0
p=$(phase)
if [ "$p" = "early" ]; then
  echo "::notice title=session loop::started more than $EARLY_MIN min before the open; leaving it to a later start"
  exit 0
fi
while [ "$(date +%s)" -lt "$DEADLINE" ]; do
  p=$(phase)
  if [ "$p" = "after" ]; then
    echo "session over; $n snapshot(s) taken"
    break
  fi
  if [ "$p" = "open" ]; then
    python -m kme snapshot || true            # failures are recorded in data/run_log.csv
    bash scripts/commit_data.sh || echo "::warning::commit after snapshot failed"
    n=$((n + 1))
  fi
  sleep "$INTERVAL"
done
echo "::notice title=session loop::$n snapshot(s) taken"
