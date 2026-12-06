#!/bin/bash
# Verifier for the mutex-options task. Runs after the agent finishes.
# Always rewrites the reward file, so nothing the agent wrote can change the score.
mkdir -p /logs/verifier
rm -f /logs/verifier/reward.txt

cd /app || exit 1

# Put the hidden feature tests where the repo's own test runner will find them.
cp /tests/feature_test.py tests/test_feature_mutex_options.py

PYTHONPATH=/tests GRADE_OUT=/logs/verifier/results.json \
  python -m pytest -p grade_plugin -q -p no:cacheprovider --continue-on-collection-errors || true

python /tests/grade.py /tests /logs/verifier/results.json /logs/verifier/reward.txt

# Fallback so the reward file always exists, even if grading crashed.
if [ ! -s /logs/verifier/reward.txt ]; then
  echo 0.0 > /logs/verifier/reward.txt
fi
