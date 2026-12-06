#!/bin/bash
# Final verification: nop and oracle in Docker for every task, with the rebuilt test lists.
export PATH="/c/Program Files/Docker/Docker/resources/bin:$PATH"
cd "$(dirname "$0")/.."
HARBOR=.venv/Scripts/harbor.exe
for id in filesize duration mutex-options usage-hint result-lines; do
  $HARBOR run -p "tasks/click-$id" -a nop -k 1 -o "harbor-out/final/$id/nop" --no-delete -y > "pipeline/work/final-$id-nop.log" 2>&1
  $HARBOR run -p "tasks/click-$id" -a oracle -k 1 -o "harbor-out/final/$id/oracle" --no-delete -y > "pipeline/work/final-$id-oracle.log" 2>&1
  for role in nop oracle; do
    r=$(ls harbor-out/final/$id/$role/*/*/verifier/reward.txt 2>/dev/null | head -1)
    echo "$id $role reward=$(cat "$r" 2>/dev/null)"
  done
done
echo FINAL_DONE
