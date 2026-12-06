#!/bin/sh
# Find (or install) a Python that can `import bpy` + Pillow. Last stdout line: BPY_PYTHON=<interpreter> (bpy <version>)
# Idempotent: nothing is installed when an interpreter already works.
has() { "$1" -c 'import bpy, PIL' >/dev/null 2>&1; }
report() { echo "BPY_PYTHON=$1 (bpy $("$1" -c 'import bpy;print(bpy.app.version_string)'))"; exit 0; }

for py in python3.11 python3.13 python3 python; do
  command -v "$py" >/dev/null 2>&1 && has "$py" && report "$py"
done

# Nothing ready: install into a private virtual environment made from the first interpreter that matches a bpy
# wheel (3.11 -> bpy 5.0.1, 3.13 -> a tested range), never into the system interpreter (PEP 668 refuses that anyway).
# Set BPY_VENV to choose the folder; one is made per interpreter under ~/.cache/art-pipeline otherwise.
for py in python3.11 python3.13; do
  command -v "$py" >/dev/null 2>&1 || continue
  case $py in python3.11) pkg="bpy==5.0.1" ;; *) pkg="bpy>=5.1,<5.4" ;; esac
  venv="${BPY_VENV:-$HOME/.cache/art-pipeline/bpy-venv-$py}"
  echo "installing $pkg pillow into the virtual environment $venv (made with $py)" >&2
  "$py" -m venv "$venv" >&2 || { echo "could not make a virtual environment with $py (on Debian: apt install python3-venv)" >&2; continue; }
  vpy="$venv/bin/python"; [ -x "$vpy" ] || vpy="$venv/Scripts/python.exe"
  "$vpy" -m pip install "$pkg" pillow >&2 && has "$vpy" && report "$vpy"
  echo "install into $venv failed, trying next" >&2
done
echo "setup_bpy.sh: no usable Python. bpy wheels need python3.11 (bpy 5.0.1) or 3.13 (bpy 5.1 to 5.3), with venv support; install one and re-run." >&2
exit 1
