#!/bin/bash
# Runs nop and oracle in Docker for every task, then rebuilds the test lists from those runs.
export PATH="/c/Program Files/Docker/Docker/resources/bin:$PATH"
cd "$(dirname "$0")/.."
HARBOR=.venv/Scripts/harbor.exe
for id in filesize duration mutex-options usage-hint result-lines; do
  $HARBOR run -p "tasks/click-$id" -a nop -k 1 -o "harbor-out/$id/nop" --no-delete -y > "pipeline/work/harbor-$id-nop.log" 2>&1
  $HARBOR run -p "tasks/click-$id" -a oracle -k 1 -o "harbor-out/$id/oracle" --no-delete -y > "pipeline/work/harbor-$id-oracle.log" 2>&1
  nop_json=$(ls harbor-out/$id/nop/*/*/verifier/results.json | head -1)
  orc_json=$(ls harbor-out/$id/oracle/*/*/verifier/results.json | head -1)
  .venv/Scripts/python.exe pipeline/linux_lists.py "tasks/click-$id" "$nop_json" "$orc_json"
done
echo ALL_DONE
