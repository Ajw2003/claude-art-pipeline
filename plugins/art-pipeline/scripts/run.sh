#!/bin/sh
# run.sh — the one thing every hooks.json entry in this plugin calls. Resolves a working
# Python interpreter and hands the event name + stdin payload to hook.py. Everything else
# lives in hook.py; this file's only job is finding an interpreter that actually runs code.
#
# Ported from Ajw2003/AjsClaudeCodeTools' prompt-workshop, itself from house-rules' scripts/run.sh (see that file for the full rationale on
# why this probes instead of trusting `command -v`, and why word-splitting is avoided). Only
# the env var names and the per-event fallback messages differ.
#
# Resolution order: $ART_PIPELINE_PYTHON (if set, probed as one path first, then split into words), python3,
# python, py -3. A set but unusable $ART_PIPELINE_PYTHON is reported at session start.

set -u

case "$0" in
  */*) HERE=${0%/*} ;;
  *)   HERE=. ;;
esac
EVENT="${1:-}"

probe() {
  [ "$("$@" -c 'print(9)' 2>/dev/null)" = 9 ]
}

PY=''
NOTE=''
if [ -n "${ART_PIPELINE_PYTHON:-}" ]; then
  set -- "$ART_PIPELINE_PYTHON"   # a path with a space is one word
  if probe "$@"; then
    PY=set
  else
    # shellcheck disable=SC2086
    set -- $ART_PIPELINE_PYTHON   # a command with arguments, such as py -3
    if probe "$@"; then
      PY=set
    else
      NOTE="art-pipeline plugin: ART_PIPELINE_PYTHON is set but is not a working interpreter, so another one was used."
    fi
  fi
fi

if [ -z "$PY" ]; then
  set -- python3
  if probe "$@"; then
    PY=set
  else
    set -- python
    if probe "$@"; then
      PY=set
    else
      set -- py -3
      if probe "$@"; then
        PY=set
      fi
    fi
  fi
fi

if [ -z "$PY" ]; then
  case "$EVENT" in
    start)
      printf '{"systemMessage":"art-pipeline plugin: no working Python interpreter found on PATH. The review gate and the approval gate are NOT armed this session: art writes are NOT checked."}'
      ;;
    gate)
      printf '{"systemMessage":"art-pipeline plugin: no working Python interpreter found on PATH. The review gate did NOT run - any changed models are UNREVIEWED."}'
      ;;
    pre)
      printf '{"systemMessage":"art-pipeline plugin: no working Python interpreter found on PATH, so art writes and builds are NOT checked."}'
      ;;
    *)
      # seen, after, answered: nothing to say - start already announced the missing interpreter and the
      # gate announces again at Stop.
      ;;
  esac
  exit 0
fi

if [ "${ART_PIPELINE_DEBUG:-}" = 1 ]; then
  echo "art-pipeline run.sh: HERE=$HERE interpreter=$* event=$EVENT" >&2
fi

ART_PIPELINE_NOTE="$NOTE" exec "$@" "$HERE/hook.py" "$EVENT"
