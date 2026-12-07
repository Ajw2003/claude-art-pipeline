#!/usr/bin/env python3
"""Make generated reference images, one per view or pose, with a Gemini image model.

Each image is saved as <out>/<name>.png beside <name>.png.prompt.txt (the gate needs both), and a
reference entry for each is printed as JSON. With --spec, --item and --part, the entries are also
appended to that part of the spec. The first image (front) is sent with later prompts to keep the
subject the same.

Key: GEMINI_API_KEY (never written to disk). In a cloud session the network proxy supplies it, so a
dummy value is sent. Model: --model or GEMINI_IMAGE_MODEL.
"""
import argparse
import base64
import io
import json
import os
import sys
import urllib.request

import artlib

DEFAULT_MODEL = "gemini-2.5-flash-image"   # shortcut: unverified name; pass --model if Google lists another
MAX_SIDE = 1024                             # keeps a full set under the sheet's 15 MB limit
CAMERA = {
    "front": "front view, facing the camera",
    "back": "back view, seen from behind",
    "left": "left side view, in profile",
    "right": "right side view, in profile",
    "three-quarter": "three-quarter front view from the left, at eye level",
    "top": "top-down view from directly above",
}
LOOK = "Full figure, plain neutral grey background, even lighting, reference sheet style, no text, no border."


def build_prompt(subject, camera, style, pose=None):
    parts = [subject.rstrip(".") + "."]
    if pose:
        parts.append("Pose: %s." % pose.rstrip("."))
    parts += ["Camera: %s." % camera, LOOK, style]
    return " ".join(p for p in parts if p)


def call_model(model, prompt, anchor_png):
    """Returns PNG bytes. anchor_png is the first image made, or None."""
    parts = [{"text": prompt + (" Same subject, costume and proportions as the attached image." if anchor_png else "")}]
    if anchor_png:
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(anchor_png).decode()}})
    body = json.dumps({"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"]}}).encode()
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % model, data=body,
        headers={"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "proxy-supplied")})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline:
                return base64.b64decode(inline["data"])
    raise RuntimeError("the model returned no image: %s" % json.dumps(data)[:300])


def shrink(png):
    try:
        from PIL import Image
    except ImportError:
        print("warning: Pillow is not installed, images are saved at the size the model returned", file=sys.stderr)
        return png
    im = Image.open(io.BytesIO(png))
    im.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    im.convert("RGB").save(out, "PNG")
    return out.getvalue()


def add_to_spec(root, cfg, sid, item, part, entries):
    p = artlib.spec_path(root, cfg, sid)
    with open(p, "r", encoding="utf-8") as fh:
        spec = json.load(fh)
    match = [i for i in spec.get("items", []) if i.get("name") == item]
    if not match or part not in match[0].get("parts", {}):
        sys.exit("spec %s has no item %r with a %r part; add it first, then run this again" % (sid, item, part))
    match[0]["parts"][part].setdefault("references", []).extend(entries)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, indent=2)
        fh.write("\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subject", required=True, help="what the asset is, in one or two sentences")
    ap.add_argument("--out", required=True, help="folder under the reference dir, e.g. docs/art/reference/powder")
    ap.add_argument("--views", default=",".join(CAMERA), help="comma list of: " + ", ".join(CAMERA))
    ap.add_argument("--pose", action="append", default=[], metavar="NAME=DESCRIPTION",
                    help="one extra image per key pose, e.g. aim='barrel in the fork, butt at the cheek'")
    ap.add_argument("--style", default="", help="style line added to every prompt")
    ap.add_argument("--model", default=os.environ.get("GEMINI_IMAGE_MODEL", DEFAULT_MODEL))
    ap.add_argument("--spec")
    ap.add_argument("--item")
    ap.add_argument("--part")
    ap.add_argument("--dry-run", action="store_true", help="write the prompt files only; no network, no cost")
    a = ap.parse_args()

    info = artlib.repo_info(os.getcwd())
    if not info:
        sys.exit("generate_reference.py: not inside a git repo")
    root = info[0]
    cfg = artlib.load_config(root)
    out_rel = a.out.strip("/")
    if not artlib._under(out_rel, cfg["reference_dir"]):
        sys.exit("--out must be under %s/" % cfg["reference_dir"])
    views = [v.strip() for v in a.views.split(",") if v.strip()]
    bad = [v for v in views if v not in CAMERA]
    if bad:
        sys.exit("unknown view %s; choose from %s" % (", ".join(bad), ", ".join(CAMERA)))
    if a.spec and not (a.item and a.part):
        sys.exit("--spec needs --item and --part")
    jobs = [(v, v, CAMERA[v], None) for v in views]
    for pose in a.pose:
        name, _, desc = pose.partition("=")
        if not artlib.SLUG.match(name) or not desc:
            sys.exit("--pose needs NAME=DESCRIPTION, with NAME in lowercase letters, digits, - or _")
        jobs.append(("pose-" + name, "pose " + name, CAMERA["three-quarter"], desc))

    os.makedirs(os.path.join(root, out_rel), exist_ok=True)
    entries, anchor = [], None
    for name, label, camera, pose in jobs:
        prompt = build_prompt(a.subject, camera, a.style, pose)
        rel = "%s/%s.png" % (out_rel, name)
        with open(os.path.join(root, artlib.prompt_file(rel)), "w", encoding="utf-8") as fh:
            fh.write(prompt + "\n")
        if not a.dry_run:
            png = shrink(call_model(a.model, prompt, anchor))
            with open(os.path.join(root, rel), "wb") as fh:
                fh.write(png)
            anchor = anchor or png
        shows = ("%s of %s" % (label, a.subject))[:artlib.LIMITS["shows"]]
        entries.append({"file": rel, "source": "generated: %s" % a.model, "shows": shows})
    if a.spec and not a.dry_run:
        add_to_spec(root, cfg, a.spec, a.item, a.part, entries)
    print(json.dumps(entries, indent=2))


if __name__ == "__main__":
    main()
