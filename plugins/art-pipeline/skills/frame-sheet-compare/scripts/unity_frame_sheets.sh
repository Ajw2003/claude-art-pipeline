#!/usr/bin/env bash
# Renders Unity frame sheets (unity_frame_sheets.cs) in the project's running Editor, in Edit mode, then labels them.
# The camera, light and layout come from frame_camera.txt, which blender_frame_sheets.py reads too.
# Usage:
#   bash unity_frame_sheets.sh --project <Unity project> --out <dir> [--steps 5] [--gap BoneA BoneB] [--dir Bone] \
#        <entry> [<entry> ...]
# An entry is a prefab, a model file or a folder of prefabs, project-relative (Assets/...), optionally followed by
# =<controller or clip file>. Writes <out>/<name>.png (labelled), <out>/raw/<name>.png and <out>/raw/<name>.json.
# Needs the `unity` CLI connected to that project's Editor. Never enters Play mode and never recompiles the project.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
project="" out="" steps="" gap="" dir=""
entries=()
while [ $# -gt 0 ]; do
    case "$1" in
        --project) [ $# -ge 2 ] || { echo "--project needs a value" >&2; exit 2; }; project="$2"; shift 2 ;;
        --out) [ $# -ge 2 ] || { echo "--out needs a value" >&2; exit 2; }; out="$2"; shift 2 ;;
        --steps) [ $# -ge 2 ] || { echo "--steps needs a value" >&2; exit 2; }; steps="$2"; shift 2 ;;
        --gap) [ $# -ge 3 ] || { echo "--gap needs two bone names" >&2; exit 2; }; gap="$2 $3"; shift 3 ;;
        --dir) [ $# -ge 2 ] || { echo "--dir needs a bone name" >&2; exit 2; }; dir="$2"; shift 2 ;;
        -h|--help) sed -n 2,9p "$0"; exit 0 ;;
        -*) echo "unknown option $1 (see --help)" >&2; exit 2 ;;
        *) entries+=("$1"); shift ;;
    esac
done
if [ -z "$project" ] || [ -z "$out" ] || [ ${#entries[@]} -eq 0 ]; then
    echo "usage: unity_frame_sheets.sh --project <Unity project> --out <dir> <entry> [...]" >&2; exit 2
fi
[ -d "$project/Assets" ] || { echo "not a Unity project (no Assets folder): $project" >&2; exit 2; }
command -v unity >/dev/null 2>&1 || { echo "the unity CLI is not on PATH; it connects to the project's running Unity Editor" >&2; exit 2; }
if [ -n "$steps" ] && { ! [ "$steps" -ge 2 ] 2>/dev/null; }; then echo "--steps must be a whole number of at least 2" >&2; exit 2; fi
win() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }
mkdir -p "$out" "$project/Temp"
project="$(cd "$project" && pwd)"; out="$(cd "$out" && pwd)"
cfg="$project/Temp/art-pipeline-frame-sheets.txt"
{
    echo "run $(date +%s)-$$"
    echo "out $(win "$out")"
    echo "camera_sha $(tr -d '\r' < "$HERE/frame_camera.txt" | { sha256sum 2>/dev/null || shasum -a 256; } | cut -d' ' -f1)"
    sed -e 's/#.*//' -e '/^[[:space:]]*$/d' "$HERE/frame_camera.txt"  # the camera both renderers share
    [ -n "$steps" ] && echo "steps $steps"
    [ -n "$gap" ] && echo "gap $gap"
    [ -n "$dir" ] && echo "dir $dir"
    for e in "${entries[@]}"; do echo "entry $e"; done
} > "$cfg"

PY=python3; "$PY" -c 1 >/dev/null 2>&1 || PY=python  # Windows ships a python3 stub that only opens the Store
"$PY" -c 'import numpy, PIL' 2>/dev/null || { echo "needs numpy and Pillow for the python at hand: pip install numpy pillow" >&2; exit 2; }
started="$(date +%s)"
finished=""
busy=0
# Each call renders one entry (the CLI stops a call after 5 s of main-thread time); keep calling until "done".
for _ in $(seq 1 500); do
    res="$(unity command eval_file --file "$(win "$HERE/unity_frame_sheets.cs")" --project-path "$(win "$project")" \
           --timeout 600 --no-banner --format json 2>&1 || true)"
    text="$(printf '%s' "$res" | "$PY" -c '
import json, sys
t = sys.stdin.read(); s = t.find("{")
if s < 0: print(t.strip()); sys.exit(0)
try:
    env, _ = json.JSONDecoder().raw_decode(t[s:])
except ValueError:
    print(t.strip()); sys.exit(0)
r = (env.get("data") or {}).get("result")
if isinstance(r, str):
    try: r = json.loads(r)
    except Exception: pass
if isinstance(r, dict) and "result" in r:
    for d in r.get("diagnostics") or []: print("diag:", d)
    print(r.get("result"))
elif not env.get("success"): print("FAIL", json.dumps(env.get("errors"))[:3000])
else: print(r)
')"
    printf '%s\n' "$text"
    case "$text" in
        *"timed out"*|*busy*) busy=$((busy + 1)); [ "$busy" -le 5 ] && { sleep 2; continue; } ;;
    esac
    case "$text" in
        *FAIL*|*diag:*error*|*"error CS"*) echo "unity_frame_sheets: the Editor call failed (above); nothing more rendered." >&2; exit 1 ;;
    esac
    case "$text" in *done) finished=1; break ;; esac
    case "$text" in *more) ;; *) echo "unity_frame_sheets: unexpected reply (above); stopping." >&2; exit 1 ;; esac
done
[ -n "$finished" ] || { echo "unity_frame_sheets: the loop ended before the Editor said done (more than 500 entries?); nothing was labelled." >&2; exit 1; }
fresh=0
for j in "$out"/raw/*.json; do [ -e "$j" ] && [ "$(stat -c %Y "$j" 2>/dev/null || stat -f %m "$j")" -ge "$started" ] && fresh=1; done
[ "$fresh" = 1 ] || { echo "unity_frame_sheets: no sheet was written in this run (old files in $out/raw are not relabelled)." >&2; exit 1; }
"$PY" "$(win "$HERE/frame_sheet_pages.py")" label "$(win "$out")"
