#!/usr/bin/env bash
# Snapshot loop for one GitHub Actions job.
#
# GitHub starts scheduled workflows late or not at all under load (on 2026-12-07 no
# 15-minute slot started during the US session). One job therefore stays alive and
# takes a snapshot every KME_LOOP_INTERVAL seconds while the session is open, waits
# if it started early, and stops after 16:30 ET or before GitHub's 6-hour job limit.
# Each snapshot is committed at once, so a cancelled job loses nothing.
set -u
INTERVAL=${KME_LOOP_INTERVAL:-900}
DEADLINE=$(( $(date +%s) + ${KME_LOOP_MAX_MIN:-335} * 60 ))

phase() {
  python - <<'PY'
import pandas as pd
t = pd.Timestamp.now(tz="America/New_York")
m = t.hour * 60 + t.minute
print("after" if t.weekday() >= 5 or m > 16 * 60 + 30 else ("before" if m < 9 * 60 + 50 else "open"))
PY
}

n=0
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
