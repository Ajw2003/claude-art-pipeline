"""artlib.py - the one place the art-pipeline gate logic lives. hook.py and review.py both
import it. Stdlib only."""

import fnmatch
import hashlib
import json
import os
import re
import subprocess
import time

DEFAULT_GLOBS = ["*.fbx", "*.glb", "*.gltf", "*.blend", "*.obj"]
DEFAULT_EXCLUDE = ["node_modules/", "Library/", "Temp/", ".git/"]
DEFAULT_REVIEW_DIR = "docs/art/reviews"
MIN_SEEN = 40
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")
AUDIO_EXT = (".wav", ".ogg", ".mp3", ".flac")
VIDEO_EXT = (".mp4", ".webm")
MAX_BLOCKS = 3
DOC_PATHS = ["docs/**", "**/*.json"]
DOC_TIMEOUT = 20   # shorter than the Stop hook timeout in hooks.json, so a slow check reports "not checked" itself
GIT_TIMEOUT = 20   # a hung git must not outlast the hook that called it
# Anything that makes art: meshes, clips, audio, textures, sprites, VFX, shaders, materials, UI art.
# Basename globs match the file name, globs with a slash the whole path.
DEFAULT_PRODUCTION = DEFAULT_GLOBS + [
    "*.wav", "*.ogg", "*.mp3", "*.flac", "*.aif", "*.aiff",
    "*.anim", "*.bvh", "*.vfx", "*.shadergraph", "*.shader", "*.hlsl", "*.mat",
    "*.psd", "*.kra", "*.aseprite", "*.ase", "*.tga", "*.exr", "*.dds", "*.hdr",
    "*/art/*", "*/audio/*", "*/sound/*", "*/sounds/*", "*/sfx/*", "*/music/*", "*/textures/*",
    "*/sprites/*", "*/icons/*", "*/vfx/*", "*/particles/*", "*/shaders/*", "*/materials/*",
    "*/animations/*", "*/models/*", "*/fonts/*"]
# Forma counts as a producer only when it writes a file (--out, --render, --draw), so `forma spec`, `forma lint`
# and a bare `forma eval --strict` dry run name no item, are not refused and spend no build budget.
DEFAULT_PRODUCERS = [r"(^|[\s/;&|(])blender(\.exe)?(\s|$)",
                     r"(^|[\s/;&|(])(forma|forma-3d)(\.exe)?\s+eval\b[^;&|\n]*\s--(out|render|draw)\b"]
KINDS = ("animation", "model", "rig", "vfx", "sfx", "music", "texture", "sprite", "ui", "other")
AUDIO_KINDS = ("sfx", "music")
# Art-gated files that are the code or data an asset is made FROM, not the asset: writing them
# still needs an approval, but changing them is not a build and spends no budget.
DEFAULT_SOURCES = ["*.py", "*.cs", "*.js", "*.ts", "*.json", "*.md", "*.txt", "*.sh", "*.yaml", "*.yml", "*.toml"]
# Clip files, controllers and their engine import settings (<file>.meta): changing one needs frame sheets of every clip
# rendered in Unity and in Blender, opened, and a rest-pose comparison of the clip file against the model.
DEFAULT_ANIM = ["*.anim", "*.bvh", "*.controller", "*.overridecontroller", "*@*.fbx", "*/animations/*.fbx",
                "*/animation/*.fbx", "*/anims/*.fbx", "*/clips/*.fbx"]
FRAME_SHEETS = ("unity_sheet", "blender_sheet")
DEFAULT_ITERATIONS = 5
MAX_ITERATIONS = 20
HERE = os.path.dirname(os.path.abspath(__file__))


def git(cwd, *args):
    try:
        p = subprocess.run(["git", "-c", "core.quotepath=off"] + list(args), cwd=cwd,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=GIT_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise RuntimeError("git %s took longer than %d s" % (" ".join(args), GIT_TIMEOUT))
    except FileNotFoundError:   # Windows words this without the program's name
        raise RuntimeError("git is not installed or not on PATH")
    if p.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), p.stderr.decode("utf-8", "replace").strip()))
    return p.stdout.decode("utf-8", "replace")


def repo_info(start_dir):
    """(toplevel, absolute git dir) or None when start_dir is not in a git repo. Any other failure (git
    missing, a refused repo such as dubious ownership, a hang) raises, so the hook announces it."""
    try:
        top = git(start_dir, "rev-parse", "--show-toplevel").strip()
        gd = git(start_dir, "rev-parse", "--absolute-git-dir").strip()
    except RuntimeError as exc:
        if "not a git repository" in str(exc):
            return None
        raise
    return os.path.normpath(top), os.path.normpath(gd)


EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"   # git's empty tree: the "start" of a repo with no commits


def head_sha(root):
    try:
        return git(root, "rev-parse", "HEAD").strip()
    except RuntimeError:  # no commits yet: a start of "" would mean "unknown" and hide the session's first commits
        return EMPTY_TREE


def load_config(root):
    cfg = {"model_globs": DEFAULT_GLOBS, "exclude": DEFAULT_EXCLUDE, "review_dir": DEFAULT_REVIEW_DIR,
           "doc_check": "", "doc_check_paths": DOC_PATHS,
           "production_paths": DEFAULT_PRODUCTION, "production_exclude": ["*.meta", "docs/*"],
           "producer_commands": DEFAULT_PRODUCERS, "source_paths": DEFAULT_SOURCES,
           "checks": [], "gated_commands": [], "clip_review_views": [], "spec_dir": "docs/art/specs",
           "reference_dir": "docs/art/reference", "approval_dir": "docs/art/approvals", "anim_globs": DEFAULT_ANIM}
    path = os.path.join(root, ".art-pipeline.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8-sig") as fh:
            user = json.load(fh)  # a bad config raises; callers announce it
        if not isinstance(user, dict):
            raise ValueError("config: .art-pipeline.json must hold one JSON object")
        for k in user:
            if k not in cfg:
                raise ValueError("config: unknown key %r in .art-pipeline.json (known: %s)" % (k, ", ".join(sorted(cfg))))
            want = type(cfg[k])   # str keys stay strings, list keys lists: "*.fbx" for a list was read one letter at a time
            if not isinstance(user[k], want) or (want is list and k != "checks" and not all(isinstance(x, str) for x in user[k])):
                raise ValueError("config: key %r in .art-pipeline.json must be %s" % (k, "a list of strings" if want is list else "text"))
            cfg[k] = user[k]
    return cfg


def excluded(rel, cfg):
    low = rel.lower()
    # an entry with no "/" and no "." names a folder: "build" must not exclude buildings/x.fbx or Template.fbx
    exs = [e.lower() + ("/" if "/" not in e and "." not in e else "") for e in cfg["exclude"]]
    return any(low.startswith(ex) or ("/" + ex) in ("/" + low) for ex in exs)


def matches(rel, globs):
    low = rel.lower()
    base = low.rsplit("/", 1)[-1]
    # a glob with a slash such as */textures/* must also match a top-level textures/a.png
    return any(fnmatch.fnmatch(base, g.lower()) if "/" not in g
               else fnmatch.fnmatch(low, g.lower()) or fnmatch.fnmatch("/" + low, g.lower()) for g in globs)


def is_model(rel, cfg):
    return not excluded(rel, cfg) and matches(rel, cfg["model_globs"])


def _under(rel, d):
    d = d.strip("/")
    return rel == d or rel.startswith(d + "/")


def is_production(rel, cfg):
    """True when writing rel is making art. The spec, reference, approval and review folders never are."""
    if any(_under(rel, cfg[k]) for k in ("spec_dir", "reference_dir", "approval_dir", "review_dir")):
        return False
    return not excluded(rel, cfg) and not matches(rel, cfg["production_exclude"]) \
        and matches(rel, cfg["production_paths"])


def tracked_has_art(root, cfg):
    out = git(root, "ls-files", "--cached", "--others", "--exclude-standard")
    return any(is_model(f, cfg) for f in out.splitlines())


COMMIT_MARK = "\x01"   # starts the line that gives a commit's time in `git log` output; a file name never contains it
SAME_SECOND = 2         # commit times are whole seconds: a commit this close to the start is treated as the session's


def own_commit_files(root, start, began):
    """The files changed by commits THIS session made since `start`. A commit counts when it is on the session's own line of
    history (`--first-parent`, so a branch merged in is left out), is not a merge, and, when the start time is known, was made
    after it. A fast-forward pull keeps its old commit times, so it is left out as well. `git diff start..HEAD` could not tell
    these apart, so merging main into a branch made every art file on main look like this session's."""
    span = "HEAD" if start == EMPTY_TREE else "%s..HEAD" % start   # a tree is not a commit: no range starts there
    out = git(root, "log", "--first-parent", "--no-merges", "--format=" + COMMIT_MARK + "%ct", "--name-only", span)
    names, mine = set(), True
    for line in out.splitlines():
        if line.startswith(COMMIT_MARK):
            mine = not began or int(line[1:] or 0) >= began - SAME_SECOND
        elif line and mine:
            names.add(line)
    return names


def changed_files(root, start, began=0):
    names = set()
    if start and start != head_sha(root):
        names.update(own_commit_files(root, start, began))
    toks = git(root, "status", "--porcelain", "-uall", "-z").split("\0")
    i = 0
    while i < len(toks):
        t = toks[i]
        i += 1
        if len(t) < 4:
            continue
        names.add(t[3:])
        if t[0] in "RC":
            i += 1  # skip the rename source
    return sorted(names)


def changed_models(root, start, cfg, began=0):
    return [n for n in changed_files(root, start, began) if is_model(n, cfg) and os.path.isfile(os.path.join(root, n))]


def _path_match(rel, pat):
    return fnmatch.fnmatch(rel, pat) or (pat.startswith("**/") and fnmatch.fnmatch(rel, pat[3:]))


def run_doc_check(root, cfg, names):
    """None when not configured / nothing relevant changed, else ('ok'|'fail'|'timeout', [detail])."""
    cmd = cfg.get("doc_check")
    if not cmd:
        return None
    pats = cfg.get("doc_check_paths") or DOC_PATHS
    if not any(is_model(n, cfg) or any(_path_match(n, g) for g in pats) for n in names):
        return None
    try:
        p = subprocess.run(cmd, shell=True, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=DOC_TIMEOUT)
    except subprocess.TimeoutExpired:
        return "timeout", ["doc_check `%s` timed out after %ds; not checked" % (cmd, DOC_TIMEOUT)]
    if p.returncode == 0:
        return "ok", []
    tail = p.stdout.decode("utf-8", "replace").strip().splitlines()[-20:]
    return "fail", ["doc_check `%s` exited %d:" % (cmd, p.returncode)] + tail


# --- ledger -----------------------------------------------------------------------------

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sha_text(path):
    """sha of a text file with CRLF read as LF: a checkout with core.autocrlf rewrites line endings, and
    that must not make a committed approval or spec read as changed."""
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest()


def same_text(path, want):
    return sha(path) == want or sha_text(path) == want


def read_json(fh):
    """json.load that accepts stray characters after the closing brace. Two sessions writing the same ledger at once
    left `{...}garbage`, which json.load refuses; the first complete document is the data, so read that."""
    text = fh.read().lstrip("﻿").lstrip()
    value, _end = json.JSONDecoder().raw_decode(text)
    return value


class locked:
    """`with locked(path):` around a load-change-save of one ledger, so two hooks running at once (a burst of Reads)
    do not each save over the other's change. A lock file made with O_EXCL; one older than STALE seconds, left by a
    killed hook, is taken over. After 5 s of waiting it carries on unlocked rather than hold up a tool call."""
    STALE, WAIT = 10.0, 5.0

    def __init__(self, path):
        self.lock, self.held = path + ".lock", False

    def __enter__(self):
        os.makedirs(os.path.dirname(self.lock) or ".", exist_ok=True)
        deadline = time.time() + self.WAIT
        while True:
            try:
                os.close(os.open(self.lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                self.held = True
                return self
            except FileExistsError:
                try:
                    if time.time() - os.path.getmtime(self.lock) > self.STALE:
                        os.remove(self.lock)
                        continue
                except OSError:
                    continue
                if time.time() > deadline:
                    return self
                time.sleep(0.01)

    def __exit__(self, *exc):
        if self.held:
            try:
                os.remove(self.lock)
            except OSError:
                pass


def write_json_atomic(path, text):
    """Writes the whole file or none of it: a temp file in the same folder, then a rename, so a reader or a second
    writer never meets a half-written or interleaved file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    for attempt in range(5):   # Windows refuses a rename onto a file another process has open for a moment
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(0.05)


def registry_dir():
    """Per-user list of the repos each session has acted in, so the Stop gate checks every one of
    them and not only the session's working directory. Protected like the ledger."""
    return os.path.join(os.path.expanduser("~"), ".claude", "art-pipeline")


def register_repo(session_id, root):
    p = os.path.join(registry_dir(), re.sub(r"[^A-Za-z0-9_.-]", "_", session_id or "") or "nosession")
    p += ".repos.json"
    try:
        with open(p, "r", encoding="utf-8") as fh:
            roots = read_json(fh)
    except (OSError, ValueError):
        roots = []
    if root not in roots:
        write_json_atomic(p, json.dumps(roots + [root]))
        _baseline_new_repo(session_id, root)


def _baseline_new_repo(session_id, root):
    """A repo first used mid-session has no ledger, so its dirty art would all read as this session's. Record
    what is dirty now (this runs before the command that touches it), exactly as the SessionStart hook does."""
    info = repo_info(root)
    if not info:
        return
    path = ledger_path(info[1], session_id)
    if not os.path.exists(path):
        save_ledger(path, new_ledger(head_sha(info[0]), changed_art(info[0], load_config(info[0]))))


def registered_repos(session_id):
    p = os.path.join(registry_dir(), (re.sub(r"[^A-Za-z0-9_.-]", "_", session_id or "") or "nosession") + ".repos.json")
    try:
        with open(p, "r", encoding="utf-8") as fh:
            roots = read_json(fh)
    except (OSError, ValueError):
        return []
    return [i for i in (repo_info(r) for r in roots if isinstance(r, str) and os.path.isdir(r)) if i]


def ledger_path(gitdir, session_id):
    sid = re.sub(r"[^A-Za-z0-9_.-]", "_", session_id or "") or "nosession"
    return os.path.join(gitdir, "art-pipeline", sid + ".json")


def load_ledger(path):
    if not os.path.exists(path):
        return new_ledger("")
    with open(path, "r", encoding="utf-8") as fh:
        led = read_json(fh)
    if not isinstance(led, dict) or not isinstance(led.get("seen"), list):
        raise ValueError("ledger %s has the wrong shape" % path)
    led.setdefault("baseline", dict(led.get("known") or {}))   # a ledger from before `baseline` existed
    led.setdefault("began", 0)   # a ledger from before `began` existed: 0 means "unknown", never "now"
    for k, v in new_ledger("").items():
        led.setdefault(k, v)
    return led


def new_ledger(start, known=None):
    """known: art file -> sha already accepted (dirty at session start, or built under an approval);
    t0: when the running Bash call started; counted: whether pre already charged it to a budget;
    began: when the session began, so a commit made before it is known not to be the session's."""
    return {"start": start, "seen": [], "blocks": {}, "granted": [], "iter": {},
            "known": known or {}, "baseline": dict(known or {}), "t0": 0, "counted": False, "charges": {}, "notes": [],
            "checks": {}, "check_cmd": "", "mine": [], "began": time.time()}


def claim(led, rels):
    """Records the files this session wrote, so another session's gate leaves them alone."""
    mine = led.setdefault("mine", [])
    mine += [r for r in rels if r not in mine]


def foreign_claims(gitdir, session_id, led):
    """(files another session in this repo claimed and this one did not, unreadable ledger notes).
    A file both sessions wrote stays this session's."""
    mine = set(led.get("mine") or [])
    own = os.path.normcase(ledger_path(gitdir, session_id))
    theirs, bad = set(), []
    d = os.path.join(gitdir, "art-pipeline")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        p = os.path.join(d, f)
        if not f.endswith(".json") or not os.path.isfile(p) or os.path.normcase(p) == own:
            continue
        try:
            with open(p, "r", encoding="utf-8") as fh:
                theirs.update(read_json(fh).get("mine") or [])
        except (OSError, ValueError, AttributeError) as exc:
            bad.append("session ledger %s unreadable, its files are not excluded (%s)" % (f, exc))
    return theirs - mine, bad


def is_importer_sidecar(rel):
    """A Unity .meta file: the Editor rewrites these on every import, in whichever checkout it has open, so a dirty one
    says nothing about who changed it. It counts as this session's only when the session wrote it with Edit or Write."""
    return rel.lower().endswith(".meta")


def claim_changed(root, gitdir, session_id, led):
    """After a Bash call: claims every file the call changed (mtime since it started) that no other
    session has claimed. shortcut: two sessions writing within the same call window are not told apart,
    upgrade to per-call file snapshots if that happens."""
    t0 = led.get("t0") or 0
    if not t0:
        return
    foreign, _bad = foreign_claims(gitdir, session_id, led)
    base = led.get("baseline") or {}
    new = []
    for n in changed_files(root, led["start"], led.get("began") or 0):
        a = os.path.join(root, n)
        if n in foreign or is_importer_sidecar(n) or not os.path.isfile(a) or os.path.getmtime(a) < t0 - 1 or base.get(n) == sha(a):
            continue
        new.append(n)
    claim(led, new)


def changed_art(root, cfg):
    """{art file: sha} for every art file that differs from HEAD or is untracked, and exists."""
    out = {}
    for n in changed_files(root, ""):
        a = os.path.join(root, n)
        if is_production(n, cfg) and os.path.isfile(a):
            out[n] = sha(a)
    return out


def save_ledger(path, led):
    write_json_atomic(path, json.dumps(led, separators=(",", ":")))


def norm(p):
    return os.path.normcase(os.path.realpath(p))


# --- review records ---------------------------------------------------------------------

def record_name(model):
    return model.replace("/", "__") + ".review.json"


def load_records(root, cfg, suffix=".review.json"):
    d = os.path.join(root, cfg["review_dir"])
    recs, bad = [], []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith(suffix):
                try:
                    with open(os.path.join(d, f), "r", encoding="utf-8") as fh:
                        r = read_json(fh)
                    if not isinstance(r, dict):
                        raise ValueError("not an object")
                    recs.append(r)
                except Exception as exc:
                    bad.append("%s/%s (%s)" % (cfg["review_dir"], f, exc))
    return recs, bad


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def reviewer_of(r):
    v = r.get("reviewer")
    return v.strip() if isinstance(v, str) and v.strip() else ""


def opened_problem(r, key, sheet, sabs, seen_paths, what):
    """The 'opened this session' problem for a sheet, or None. A record with a reviewer skips the Read requirement but
    must carry the sheet's sha256 (<key>_sha256), and the sheet must still match it."""
    who = reviewer_of(r)
    if not who:
        return "%s was not opened (Read) this session" % what if norm(sabs) not in seen_paths else None
    want = r.get(key + "_sha256")
    if not isinstance(want, str) or not want:
        return "%s: reviewer %s's record has no %s_sha256" % (what, who, key)
    if file_sha256(sabs) != want:
        return "%s changed since reviewer %s's verdict" % (what, who)
    return None


def check_model(root, model, recs, seen_paths, cfg):
    """('ok'|'waived'|'fail', [problems]). Passes if any record for the model is satisfied."""
    mine = [r for r in recs if r.get("model") == model]
    if not mine:
        return "fail", ["no review record in %s/ with \"model\": \"%s\"" % (cfg["review_dir"], model)]
    last = None
    for r in mine:
        probs = []
        verdict = r.get("verdict")
        seen_txt = r.get("seen") if isinstance(r.get("seen"), str) else ""
        sheet = r.get("sheet") if isinstance(r.get("sheet"), str) else ""
        sheet_abs = os.path.join(root, sheet) if sheet else ""
        if verdict not in ("pass", "fail", "waived"):
            probs.append("verdict must be pass, fail or waived (got %r)" % (verdict,))
        elif verdict == "fail":
            probs.append("the record's verdict is fail - fix the model, re-render the sheet, re-review")
        if len(seen_txt.strip()) < MIN_SEEN:
            probs.append("\"seen\" must say what the reviewer saw (>= %d chars)" % MIN_SEEN)
        if not sheet or not os.path.isfile(sheet_abs):
            probs.append("sheet %r does not exist" % sheet)
        else:
            if os.path.getmtime(sheet_abs) < os.path.getmtime(os.path.join(root, model)):
                probs.append("sheet %s is older than the model - re-render it" % sheet)
            op = opened_problem(r, "sheet", sheet, sheet_abs, seen_paths, "sheet %s" % sheet)
            if op:
                probs.append(op)
        if not probs:
            return ("waived" if verdict == "waived" else "ok"), []
        last = probs
    return "fail", last


def anim_asset(rel, cfg):
    """The clip file or controller rel is, or whose import settings it is (<asset>.meta); None when it is neither."""
    asset = rel[:-5] if rel.lower().endswith(".meta") else rel
    return asset if not excluded(asset, cfg) and matches(asset, cfg.get("anim_globs") or []) else None


def frames_record_name(covers):
    key = "|".join(sorted(covers))
    return "%s.%s.frames.json" % (slugify(os.path.basename(sorted(covers)[0])),
                                  hashlib.sha1(key.encode("utf-8")).hexdigest()[:8])


def frames_hint(asset):
    sk = os.path.normpath(os.path.join(HERE, "..", "skills", "frame-sheet-compare", "scripts"))
    return ("render every clip as frame sheets in Unity (bash \"%s\" ...) and in Blender (blender -b --factory-startup -P "
            "\"%s\" -- ...), open both with Read, then: python \"%s\" frames --covers %s --unity-sheet <png> "
            "--blender-sheet <png> --rest-pose <name>_rest.json --verdict pass --seen \"<what you saw, >= %d chars>\"" % (
                os.path.join(sk, "unity_frame_sheets.sh"), os.path.join(sk, "blender_frame_sheets.py"),
                os.path.join(HERE, "review.py"), asset, MIN_SEEN))


def rest_pose_problems(root, rec, clip=None):
    """Problems with the record's rest-pose comparison: missing, unreadable, or bones turned past its limit and not
    explained in rest_ok (a clip exported on another rest pose turns every prop on those bones by the difference).
    With clip (repo-relative), a comparison older than that file is stale: it was made on an earlier export."""
    rp = rec.get("rest_pose") if isinstance(rec.get("rest_pose"), str) else ""
    if not rp or not os.path.isfile(os.path.join(root, rp)):
        return ["rest-pose comparison %r does not exist (blender_frame_sheets.py writes <name>_rest.json)" % rp]
    try:
        with open(os.path.join(root, rp), "r", encoding="utf-8-sig") as fh:
            rest = json.load(fh)
        mis = rest.get("mismatch") or []
    except Exception as exc:
        return ["rest-pose comparison %s is unreadable (%s)" % (rp, exc)]
    if "bones" in rest and not rest["bones"]:   # blender_frame_sheets.py always writes the list; hand-made files may lack it
        return ["the rest-pose comparison %s compared 0 bones (no clip file given, no armature in it, or other bone names), "
                "so it proves nothing: pass --clips with the clip file and run blender_frame_sheets.py again" % rp]
    if isinstance(rest.get("max_deg"), (int, float)) and rest["max_deg"] > 5:   # --max-deg 180 would empty "mismatch"
        return ["the rest-pose comparison %s used --max-deg %s; the gate accepts nothing above 5 degrees" % (rp, rest["max_deg"])]
    unmatched = (rest.get("only_in_model") or []) + (rest.get("only_in_clips") or [])
    if unmatched and len(str(rec.get("rest_ok") or "").strip()) < MIN_SEEN:
        return ["%d bones exist in only one of the model and the clip file (%s): the comparison skipped them; fix the names or "
                "say in --rest-ok why that does no harm" % (len(unmatched), ", ".join(unmatched[:6]))]
    if mis and len(str(rec.get("rest_ok") or "").strip()) < MIN_SEEN:
        worst = sorted(mis, key=lambda m: -m.get("deg", 0))[:6]
        return ["the clip file was exported on another rest pose than the model (%s): re-export the clips on the "
                "model's own rest pose, or say in --rest-ok why the difference does no harm" % ", ".join(
                    "%s %.0f deg" % (m.get("bone"), m.get("deg", 0)) for m in worst)]
    if clip and os.path.isfile(os.path.join(root, clip)) and os.path.getmtime(os.path.join(root, rp)) < os.path.getmtime(os.path.join(root, clip)):
        return ["the rest-pose comparison %s is older than %s: run blender_frame_sheets.py again on the current clip file" % (rp, clip)]
    return []


def check_frames(root, rel, asset, recs, seen_paths):
    """('ok'|'fail', [problems]) for a changed clip file, controller or import setting: a record must cover it with a
    Unity and a Blender frame sheet, both newer than the change and opened this session, a pass verdict, and a
    rest-pose comparison without unexplained mismatches."""
    mine = [r for r in recs if asset in (r.get("covers") or [])]
    if not mine:
        return "fail", ["no frame-sheet review covers it: " + frames_hint(asset)]
    changed = os.path.getmtime(os.path.join(root, rel))
    best = None
    for r in mine:
        probs = []
        if r.get("verdict") != "pass":
            probs.append("the frame-sheet review's verdict is %r, not pass" % r.get("verdict"))
        if len(str(r.get("seen") or "").strip()) < MIN_SEEN:
            probs.append("\"seen\" must say what the reviewer saw (>= %d chars)" % MIN_SEEN)
        for k in FRAME_SHEETS:
            sh = r.get(k) if isinstance(r.get(k), str) else ""
            sabs = os.path.join(root, sh)
            what = k.replace("_", " ")
            if not sh or not os.path.isfile(sabs):
                probs.append("%s %r does not exist" % (what, sh))
            elif os.path.getmtime(sabs) < changed:
                probs.append("%s %s is older than %s: render it again" % (what, sh, rel))
            else:
                op = opened_problem(r, k, sh, sabs, seen_paths, "%s %s" % (what, sh))
                if op:
                    probs.append(op)
        probs += rest_pose_problems(root, r, rel if rel == asset else None)
        if not probs:
            return "ok", []
        if best is None or len(probs) < len(best):
            best = probs
    return "fail", best


MODE_FILE = "house-rules-mode.json"   # the house-rules plugin's switch file; its `unattended on` line is read here too


def _typed_unattended(start):
    """aj's typed `unattended on|off` ("on"/"off"/None), read from house-rules' switch files so one line
    covers both plugins: the repo's .claude/ (a worktree's main checkout too) beats the Claude config folder."""
    dirs = []
    info = repo_info(start) if start else None
    if info:
        dirs.append(info[0])
        try:
            common = git(info[0], "rev-parse", "--git-common-dir").strip()
            dirs.append(os.path.dirname(os.path.normpath(os.path.join(info[0], common))))
        except RuntimeError:
            pass
    elif start:
        dirs.append(start)
    files = [os.path.join(d, ".claude", MODE_FILE) for d in dirs]
    files.append(os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), MODE_FILE))
    for f in files:   # first file that says anything wins: this folder before everywhere
        try:
            with open(f, encoding="utf-8-sig") as fh:
                val = json.load(fh).get("unattended")
        except (OSError, ValueError, AttributeError):
            continue
        if val in ("on", "off"):
            return val
    return None


def unattended(start=None):
    """ART_PIPELINE=unattended in the environment Claude Code starts in, or `unattended on` typed in chat
    (house-rules' switch file): nobody is there to approve a spec, so art needs no approval - everything
    else (forged-approval and protected-file guards, model and frame-sheet reviews) still applies."""
    if os.environ.get("ART_PIPELINE", "").strip().lower() == "unattended":
        return True
    return _typed_unattended(start) == "on"


def evaluate(root, gitdir, session_id):
    """Shared by the Stop gate and `review.py status`. Returns (cfg, ledger, results, bad)
    where results = [(model, status, problems)]."""
    cfg = load_config(root)
    led = load_ledger(ledger_path(gitdir, session_id))
    if not led["start"]:   # no session ledger (status on a fresh clone): judge committed approvals against HEAD
        led["start"] = head_sha(root)
    seen = {norm(e["path"]) for e in led["seen"] if isinstance(e, dict) and "path" in e}
    recs, bad = load_records(root, cfg)
    res = []
    # art already dirty when the session (or this repo's first use in it) began, and still byte-identical, is
    # the person's or another session's work, not this session's: it is never listed or reviewed here.
    # `baseline` is only what was dirty at the start; `known` also holds art built under an approval, which must
    # be listed again if that approval is later voided.
    base = led.get("baseline") or {}
    foreign, fbad = foreign_claims(gitdir, session_id, led)   # another session's art is that session's to review
    bad = bad + fbad
    mine = set(led.get("mine") or [])
    names = [n for n in changed_files(root, led["start"], led.get("began") or 0) if n not in foreign
             and (n in mine or not is_importer_sidecar(n))
             and not (n in base and os.path.isfile(os.path.join(root, n)) and sha(os.path.join(root, n)) == base[n])]
    for m in names:
        if is_model(m, cfg) and os.path.isfile(os.path.join(root, m)):
            st, pr = check_model(root, m, recs, seen, cfg)
            res.append((m, st, pr))
    frecs, fbad = load_records(root, cfg, suffix=".frames.json")
    bad = bad + fbad
    for n in names:
        asset = anim_asset(n, cfg)
        if asset and os.path.isfile(os.path.join(root, n)):
            st, pr = check_frames(root, n, asset, frecs, seen)
            res.append((n + " (frame sheets)", st, pr))
    approvals = load_approvals(root, cfg, led)
    for sid, rec, pr in approvals:
        if rec is None:  # "forged" never releases the stop: a fake approval must be removed, not outlasted
            res.append(("%s/%s.json" % (cfg["approval_dir"].strip("/"), sid), "forged",
                        pr + ["remove it with git rm; only a human grant writes approvals"]))
    for n in names:
        if is_production(n, cfg) and os.path.isfile(os.path.join(root, n)):
            cov = covering(n, approvals)
            if not any(not pr for _, _, pr in cov):  # a spent budget does not undo what was built within it
                why = [x for _, _, pr in cov for x in pr] or \
                      ["no human-approved spec covers this file: " + approval_hint(cfg)]
                # unattended: listed for the morning instead of blocking the stop
                res.append((n, "unapproved" if unattended(root) else "fail", why))
    for sid, rec, pr in approvals:
        bp = builds_path(rec or {})
        # only a build count this session spent is its to commit; another session's is that session's
        if bp and os.path.isfile(bp) and any(k.startswith(rec["_sha"] + ":") for k in led["iter"]):
            rel = os.path.relpath(bp, root).replace(os.sep, "/")
            if git(root, "status", "--porcelain", "--", rel).strip():
                res.append((rel, "fail", ["the build count must survive this session: commit it "
                                          "(git add %s && git commit)" % rel]))
    if cfg.get("checks"):
        for sid, rec, pr in approvals:
            for it in (rec or {}).get("items", []):
                if any(matches(n, it["paths"]) for n in names):
                    ok, why = check_state(root, cfg, led, it)
                    if not ok:
                        res.append(("%s (unchecked)" % it["name"], "fail", why))
    dc = run_doc_check(root, cfg, names)
    if dc:
        res.append(("doc_check", dc[0], dc[1]))
    return cfg, led, res, bad


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def fix_hint(cfg):
    return ("make a review sheet PNG of the model beside its concept (art-pipeline skill), open it "
            "with Read, then: python \"%s\" record --model <model> --sheet <sheet.png> "
            "--verdict pass --seen \"<what you saw, >= %d chars>\"" % (os.path.join(HERE, "review.py"), MIN_SEEN))


# --- specs and human approvals ----------------------------------------------------------
# A spec (<spec_dir>/<id>.json) lists one or more items (an enemy, a prop, a sound set), and for
# each item the parts to make (model, animation, texture, sfx...) with real-world reference per
# part. Only a human approves one: by answering "Approve" to an AskUserQuestion that carries the
# spec's token (hook.py records it), or with `approve.py grant` in a real terminal. An approval
# counts only if this session's hook wrote it or it was committed, unchanged, before the session
# started. Text limits keep the review sheet short enough to read the same way every time.

TOKEN = re.compile(r"art-approve:([a-z0-9][a-z0-9_-]*)@([0-9a-f]{12})")
SLUG = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
# Fixed on purpose, not per project: every review sheet keeps the same shape and length.
LIMITS = {"title": 60, "name": 40, "shows": 120, "pose": 100, "check": 100}
MAX_CHECKS = 3


def spec_path(root, cfg, sid):
    return os.path.join(root, cfg["spec_dir"], sid + ".json")


def sheet_path(root, cfg, sid):
    return os.path.join(root, cfg["spec_dir"], sid + ".sheet.html")


def approval_path(root, cfg, sid):
    return os.path.join(root, cfg["approval_dir"], sid + ".json")


GENERATED = "generated:"   # a reference whose source starts with this was made from a text prompt


def is_generated(ref):
    src = ref.get("source") if isinstance(ref, dict) else None
    return isinstance(src, str) and src.strip().lower().startswith(GENERATED)


def prompt_file(f):
    return f + ".prompt.txt"


def _prompt_ok(root, f):
    p = os.path.join(root, prompt_file(f))
    return os.path.isfile(p) and os.path.getsize(p) > 0


def _text(v, lo, hi=10 ** 6):
    return isinstance(v, str) and lo <= len(v.strip()) <= hi


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _check_part(root, cfg, where, kind, part, probs):
    """Validates one part of one item, appending to probs."""
    if kind not in KINDS:
        probs.append("%s: part %r must be one of %s" % (where, kind, ", ".join(KINDS)))
        return
    part = part if isinstance(part, dict) else {}
    w = "%s %s" % (where, kind)
    refs = part.get("references")
    files, real = [], []
    if not isinstance(refs, list) or not refs:
        probs.append("%s: needs references, real-world or generated [{file, source, shows}]" % w)
        refs = []
    for i, r in enumerate(refs):
        r = r if isinstance(r, dict) else {}
        f = r.get("file") if isinstance(r.get("file"), str) else ""
        if not f or not _under(f, cfg["reference_dir"]):
            probs.append("%s: reference %d must be a file under %s/" % (w, i + 1, cfg["reference_dir"]))
        elif not os.path.isfile(os.path.join(root, f)):
            probs.append("%s: reference %s does not exist" % (w, f))
        elif not f.lower().endswith(IMG_EXT + AUDIO_EXT + VIDEO_EXT):   # the human would approve a file name they cannot see
            probs.append("%s: reference %s cannot be shown on the review sheet; use %s" % (w, f, ", ".join(IMG_EXT + AUDIO_EXT + VIDEO_EXT)))
        else:
            files.append(f)
            if not is_generated(r):
                real.append(f)
            elif kind in AUDIO_KINDS:
                probs.append("%s: reference %s cannot be generated; only images can" % (w, f))
            elif not _text(r["source"].strip()[len(GENERATED):], 3):
                probs.append("%s: reference %d source must name the generator after \"generated:\"" % (w, i + 1))
            elif not _prompt_ok(root, f):
                probs.append("%s: generated reference %s needs its prompt file %s" % (w, f, prompt_file(f)))
        if not _text(r.get("source"), 10):
            probs.append("%s: reference %d needs \"source\", a URL or citation (>= 10 chars)" % (w, i + 1))
        if not _text(r.get("shows"), 10, LIMITS["shows"]):
            probs.append("%s: reference %d needs \"shows\", what to take from it (10-%d chars)" % (w, i + 1, LIMITS["shows"]))
    want = AUDIO_EXT if kind in AUDIO_KINDS else IMG_EXT
    if refs and not any(f.lower().endswith(want) for f in real):
        probs.append("%s: needs at least one real-world %s reference (%s)%s" % (
            w, "audio" if kind in AUDIO_KINDS else "image", "/".join(want),
            ", beside any generated ones" if len(real) < len(files) else ""))
    checks = part.get("check")
    if not isinstance(checks, list) or not 1 <= len(checks) <= MAX_CHECKS or \
            not all(_text(c, 10, LIMITS["check"]) for c in checks):
        probs.append("%s: needs \"check\", 1-%d things to compare with the reference (10-%d chars each)"
                     % (w, MAX_CHECKS, LIMITS["check"]))
    if kind == "animation":
        kp = part.get("key_poses")
        if not isinstance(kp, list) or not kp:
            probs.append("%s: needs \"key_poses\" [{at, ref, pose}], each taken from a reference image" % w)
        for i, k in enumerate(kp if isinstance(kp, list) else []):
            k = k if isinstance(k, dict) else {}
            ref = k.get("ref") if isinstance(k.get("ref"), str) else ""
            if ref not in files or not ref.lower().endswith(IMG_EXT):
                probs.append("%s: key pose %d \"ref\" must be one of this part's reference images" % (w, i + 1))
            if not _text(k.get("at"), 1, 20) or not _text(k.get("pose"), 10, LIMITS["pose"]):
                probs.append("%s: key pose %d needs \"at\" and \"pose\" (10-%d chars)" % (w, i + 1, LIMITS["pose"]))
    if kind in AUDIO_KINDS and not isinstance(part.get("duration_s"), (int, float)):
        probs.append("%s: needs \"duration_s\"" % w)


def validate_spec(root, cfg, sid):
    """(spec dict or None, [problems]). Problems empty means a human may be asked to approve it."""
    p = spec_path(root, cfg, sid)
    if not SLUG.match(sid or ""):
        return None, ["spec id %r must be lowercase letters, digits, - or _" % sid]
    if not os.path.isfile(p):
        return None, ["no spec at %s/%s.json" % (cfg["spec_dir"], sid)]
    try:
        with open(p, "r", encoding="utf-8") as fh:
            s = json.load(fh)
    except Exception as exc:
        return None, ["spec %s is not valid JSON (%s)" % (sid, exc)]
    if not isinstance(s, dict):
        return None, ["spec %s must be a JSON object" % sid]
    probs = []
    if s.get("id") != sid:
        probs.append("\"id\" must equal the file name (%s)" % sid)
    if not _text(s.get("title"), 5, LIMITS["title"]):
        probs.append("\"title\" must name the batch (5-%d chars)" % LIMITS["title"])
    it = s.get("iterations", DEFAULT_ITERATIONS)
    if not isinstance(it, int) or isinstance(it, bool) or not 1 <= it <= MAX_ITERATIONS:
        probs.append("\"iterations\" (builds per item) must be a whole number from 1 to %d" % MAX_ITERATIONS)
    items = s.get("items")
    if not isinstance(items, list) or not items:
        probs.append("\"items\" must list at least one item: {name, parts, paths}")
        items = []
    names = set()
    for n, item in enumerate(items):
        item = item if isinstance(item, dict) else {}
        name = item.get("name")
        where = "item %d" % (n + 1)
        if not _text(name, 2, LIMITS["name"]):
            probs.append("%s: needs \"name\" (2-%d chars)" % (where, LIMITS["name"]))
            name = ""
        else:
            where = name
            if slugify(name) in names:
                probs.append("%s: two items have this name" % name)
            names.add(slugify(name))
        parts = item.get("parts")
        if not isinstance(parts, dict) or not parts:
            probs.append("%s: needs \"parts\", e.g. {\"model\": {...}, \"animation\": {...}, \"sfx\": {...}}" % where)
            parts = {}
        for kind, part in parts.items():
            _check_part(root, cfg, where, kind, part, probs)
        paths = item.get("paths")
        if not isinstance(paths, list) or not paths or not all(isinstance(g, str) and g for g in paths):
            probs.append("%s: needs \"paths\", the globs of every file it writes" % where)
        match = item.get("match", [slugify(name)])
        if not isinstance(match, list) or not match or not all(isinstance(t, str) and len(t) >= 3 for t in match):
            probs.append("%s: \"match\" must list words (>= 3 chars) that name it in a build command" % where)
    return s, probs


def spec_refs(spec):
    return sorted({r["file"] for item in spec["items"] for part in item["parts"].values() for r in part["references"]})


def spec_token(root, cfg, sid):
    return "art-approve:%s@%s" % (sid, sha(spec_path(root, cfg, sid))[:12])


def make_approval(root, cfg, sid, spec, by, answer):
    """The approval record a human grant writes: hashes lock the spec, the sheet and every reference."""
    sp = sheet_path(root, cfg, sid)
    return {"id": sid, "spec": "%s/%s.json" % (cfg["spec_dir"], sid),
            "spec_sha": sha(spec_path(root, cfg, sid)),
            "sheet_sha": sha(sp) if os.path.isfile(sp) else "",
            "references": {f: sha(os.path.join(root, f)) for f in spec_refs(spec)},
            "items": [{"name": it["name"], "match": it.get("match", [slugify(it["name"])]), "paths": it["paths"],
                       "images": sorted({r["file"] for p in it["parts"].values() for r in p["references"]
                                         if r["file"].lower().endswith(IMG_EXT)})}
                      for it in spec["items"]],
            "iterations": spec.get("iterations", DEFAULT_ITERATIONS),
            "approved_by": by, "answer": answer, "date": now(), "grant": os.urandom(8).hex()}


def write_approval(root, cfg, rec):
    """Writes the record and returns the sha of the bytes written, for the ledger."""
    p = approval_path(root, cfg, rec["id"])
    os.makedirs(os.path.dirname(p), exist_ok=True)
    data = (json.dumps(rec, indent=2) + "\n").encode("utf-8")
    with open(p, "wb") as fh:
        fh.write(data)
    return hashlib.sha256(data).hexdigest()


def _committed_at(root, start, rel):
    if not start:
        return None
    try:
        out = subprocess.run(["git", "show", "%s:%s" % (start, rel)], cwd=root,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout
        return hashlib.sha256(out.replace(b"\r\n", b"\n")).hexdigest()
    except subprocess.CalledProcessError:
        return None


def human_granted(root, led, rel):
    """True when the approval file at rel was written by a human grant: recorded this session, or
    committed unchanged before the session started."""
    h, ht = sha(os.path.join(root, rel)), sha_text(os.path.join(root, rel))
    if h in led["granted"] or ht in led["granted"] or _committed_at(root, led["start"], rel) in (h, ht):
        return True
    info = repo_info(root)   # a grant another session of this repo recorded is just as human
    d = os.path.join(info[1], "art-pipeline") if info else ""
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        try:
            with open(os.path.join(d, f), "r", encoding="utf-8") as fh:
                if {h, ht} & set(json.load(fh).get("granted") or []):
                    return True
        except (OSError, ValueError, AttributeError):
            continue   # not a ledger (quarantine folder, stray file): it grants nothing
    return False


def load_approvals(root, cfg, led):
    """[(id, record or None, [problems])] for every file in the approval folder."""
    d = os.path.join(root, cfg["approval_dir"])
    out = []
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if not f.endswith(".json"):
            continue
        rel = "%s/%s" % (cfg["approval_dir"].strip("/"), f)
        sid = f[:-5]
        if not human_granted(root, led, rel):
            out.append((sid, None, ["%s was not written by a human grant: not recorded this session and "
                                    "not committed before it started" % rel]))
            continue
        probs = []
        try:
            with open(os.path.join(d, f), "r", encoding="utf-8") as fh:
                rec = json.load(fh)
            sp = os.path.join(root, rec["spec"])
            if not os.path.isfile(sp) or not same_text(sp, rec["spec_sha"]):
                probs.append("spec %s changed after it was approved - ask the human again" % rec["spec"])
            for rf, rh in rec["references"].items():
                rp = os.path.join(root, rf)
                if not os.path.isfile(rp) or sha(rp) != rh:
                    probs.append("reference %s is missing or changed since approval" % rf)
            for it in rec["items"]:
                it["name"], it["paths"], it["match"], it["images"]  # noqa: B018 - shape check
        except Exception as exc:
            out.append((sid, None, ["%s is unreadable (%s)" % (rel, exc)]))
            continue
        rec["_sha"] = sha(os.path.join(d, f))  # the budget is counted per grant, so a re-approval starts it again
        rec["_builds"] = os.path.join(d, sid + ".builds")
        out.append((sid, rec, probs))
    return out


def seen_paths(led):
    return {norm(e["path"]) for e in led["seen"] if isinstance(e, dict) and "path" in e}


def budget_key(rec, item):
    return "%s:%s" % (rec["_sha"], slugify(item["name"]))


# The build count of each grant also lives beside its approval, <approval_dir>/<id>.builds, written
# only by the hooks (the approval folder is closed to the agent) and committed with git, so a new or
# restarted session, or a fresh clone, does not start the budget again. A session ledger alone did.

def builds_path(rec):
    return rec.get("_builds") or ""


def read_builds(rec):
    try:
        with open(builds_path(rec), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def used(rec, item, led):
    """Builds spent on an item under this grant: the session's count or the repo's, whichever is more."""
    k = "%s:%s" % (rec.get("grant", ""), slugify(item["name"]))
    return max(led["iter"].get(budget_key(rec, item), 0), int((read_builds(rec).get(k) or {}).get("n", 0)))


def persist_build(rec, item, n, why):
    p = builds_path(rec)
    if not p:
        return
    data = read_builds(rec)
    k = "%s:%s" % (rec.get("grant", ""), slugify(item["name"]))
    entry = data.get(k) or {"n": 0, "charges": []}
    entry["n"] = max(int(entry.get("n", 0)), n)
    entry["charges"] = (list(entry.get("charges") or []) + [why[:100]])[-30:]
    data[k] = entry
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data, indent=1, sort_keys=True) + "\n")


def usable(root, rec, item, led):
    """Problems that stop an item of a valid approval being built right now."""
    probs = []
    seen = seen_paths(led)
    if item["images"] and not any(norm(os.path.join(root, f)) in seen for f in item["images"]):
        probs.append("open a reference image of %s with Read before building it (%s)" % (item["name"], item["images"][0]))
    if used(rec, item, led) >= rec["iterations"]:
        spent = led.get("charges", {}).get(budget_key(rec, item)) or []
        probs.append("%s has used all %d builds the human approved%s. Stop refining: show the human the "
                     "last render beside its reference and ask them to accept it, add reference, or "
                     "re-approve for more builds" % (item["name"], rec["iterations"],
                                                     " (charged for: %s)" % "; ".join(spent) if spent else ""))
    return probs


def charge(led, rec, item, why):
    """Spends one build of an item's budget and says so: the ledger keeps what each build was charged
    for, and a note for the next hook output, so a spent budget is never a mystery."""
    k = budget_key(rec, item)
    led["iter"][k] = used(rec, item, led) + 1
    led.setdefault("charges", {}).setdefault(k, []).append(why[:100])
    led["charges"][k] = led["charges"][k][-30:]
    persist_build(rec, item, led["iter"][k], why)
    led.setdefault("notes", []).append("charged a build to %s for %s (%d of %d used)" % (
        item["name"], why[:100], led["iter"][k], rec["iterations"]))


# --- checks: a clip or model is verified by a tool before it is shown or exported ------------
# `checks` lists the project's verification commands: {"command": regex, "pass": regex, "fail": regex}
# matched against the command and its output. A check is never a build. Its verdict is kept per item
# with a fingerprint of the item's source files, so any later edit makes it stale. `gated_commands`
# (movies, exports) are refused unless every item they name has a fresh passing check, and the Stop
# gate blocks while an item changed this session has none.

def is_source(rel, cfg):
    return matches(rel, cfg.get("source_paths") or [])


def item_sources(root, cfg, item):
    out = git(root, "ls-files", "--cached", "--others", "--exclude-standard")
    return sorted(f for f in set(out.splitlines()) if matches(f, item["paths"]) and is_source(f, cfg)
                  and os.path.isfile(os.path.join(root, f)))


def fingerprint(root, cfg, item):
    """Changes whenever any source file of the item is edited, added or removed."""
    h = hashlib.sha256()
    for rel in item_sources(root, cfg, item):
        st = os.stat(os.path.join(root, rel))
        h.update(("%s\0%d\0%d\n" % (rel, st.st_size, st.st_mtime_ns)).encode("utf-8"))
    return h.hexdigest()[:16]


def check_key(item):
    return "check:" + slugify(item["name"])


def check_entries(cmd, cfg):
    return [e for e in cfg.get("checks") or [] if isinstance(e, dict) and isinstance(e.get("command"), str)
            and re.search(e["command"], cmd)]


def check_verdict(entries, output):
    """'fail' if any entry's fail pattern is in the output, 'pass' if a pass pattern is, else 'unknown'."""
    if any(e.get("fail") and re.search(e["fail"], output, re.M) for e in entries):
        return "fail"
    if any(e.get("pass") and re.search(e["pass"], output, re.M) for e in entries):
        return "pass"
    return "unknown"


SHELL_WORDS = {"python", "python3", "cd", "sh", "bash", "env", "timeout", "nice", "time", "exec", "sudo"}
# commands that only read or move text: a build tool named in them is not being run
READ_ONLY = {"git", "cat", "less", "more", "head", "tail", "grep", "egrep", "rg", "ls", "wc", "diff", "echo",
             "printf", "file", "stat", "sed", "awk", "find", "which", "type", "cd", "pushd", "popd", "true", "test"}
WRAPPERS = {"timeout", "nice", "time", "env", "sudo", "exec", "command", "nohup"}


def run_part(cmd):
    """The parts of a shell command that run something, for matching build, check and gated patterns:
    quoted text (commit messages, -c programs) is dropped, the command is split at ; & | && || and new
    lines, and parts whose program only reads (git, cat, grep, sed, ls...) are left out. `git add
    Tools/ArtForge/attack.py` named a build tool and was charged as a build."""
    # text a shell is told to run (bash -c "...", eval "...") is a command in its own right: look inside it too
    inner = []
    for m in re.finditer(r"\b(?:bash|sh|zsh|dash|eval)\b(?:\s+-\w*c\w*)?\s+(?:\"((?:[^\"\\\\]|\\\\.)*)\"|'([^']*)')", cmd):
        inner.append(m.group(1) if m.group(1) is not None else m.group(2))
    extra = " ; ".join(x for x in (run_part(i) for i in inner) if x)
    # a quoted single word (a path) stays; quoted text with spaces (a message, a -c program) goes
    s = re.sub(r"'([^']*)'|\"((?:[^\"\\\\]|\\\\.)*)\"",
               lambda m: " " if re.search(r"\s", m.group(1) if m.group(1) is not None else m.group(2))
               else (m.group(1) if m.group(1) is not None else m.group(2)), cmd)
    keep = []
    for seg in re.split(r"&&|\|\||[;&|\n]", s):
        toks = seg.split()
        while toks and (re.match(r"^\w+=", toks[0]) or toks[0] in WRAPPERS or re.match(r"^-|^\d+[smh]?$", toks[0])):
            toks = toks[1:]
        prog = os.path.basename(toks[0]) if toks else ""
        runs_other = prog == "xargs" or (prog == "find" and any(t in ("-exec", "-execdir", "-ok") for t in toks)) \
            or (prog in ("sed", "awk") and any(t.startswith("-i") or "system(" in t for t in toks))
        if toks and (prog not in READ_ONLY or runs_other):
            keep.append(" ".join(toks))
    return " ; ".join(keep + ([extra] if extra else []))


def cmd_words(cmd, patterns):
    """The plain words a command names besides its tool (clip names, enemy names), from the part of
    the command that matches one of `patterns`, with the pattern itself, paths, flags and numbers
    removed: `attack.py movie musketeer gun_reload | tail` -> {musketeer, gun_reload}."""
    segs = [s for s in re.split(r"&&|\|\||[;&|\n]", cmd) if any(re.search(rx, s) for rx in patterns)]
    out = set()
    for s in segs:
        for rx in patterns:
            s = re.sub(rx, " ", s)
        out |= {t.lower() for t in re.findall(r"(?<![\w./=-])[A-Za-z][\w-]{2,}(?![\w./])", s)
                if not re.match(r"python3?\.?\d*$", t.lower())}
    return out - SHELL_WORDS


def clip_record_name(item_name, clips):
    return "%s.%s.clip-review.json" % (slugify(item_name), "-".join(sorted(slugify(c) for c in clips)) or "all")


def clip_review_state(root, cfg, led, item, gated_cmd):
    """(True, []) when `clip_review_views` is off, or a passing clip review covers every clip the gated
    command names, shows every required view, and has a sheet opened this session that is newer than
    the item's last source edit. A side view cannot show a prop inside the body; a top view can."""
    views = [v.lower() for v in cfg.get("clip_review_views") or []]
    if not views:
        return True, []
    want = cmd_words(gated_cmd, cfg.get("gated_commands") or []) - {t.lower() for t in item["match"]}
    srcs = item_sources(root, cfg, item)
    newest = max([os.path.getmtime(os.path.join(root, f)) for f in srcs] or [0])
    seen = seen_paths(led)
    recs, _bad = load_records(root, cfg, suffix=".clip-review.json")
    mine = [r for r in recs if r.get("item") == item["name"]]
    hint = ("render stills that show %s, put them beside the reference in a sheet, open it with Read, then: "
            "python \"%s\" clip --item \"%s\" --clips %s --views %s --sheet <sheet.png> --verdict pass "
            "--seen \"<what you saw, >= %d chars>\"" % (", ".join(views), os.path.join(HERE, "review.py"),
                                                        item["name"], " ".join(sorted(want)) or "<clip>",
                                                        " ".join(views), MIN_SEEN))
    if not mine:
        return False, ["%s has no clip review: %s" % (item["name"], hint)]
    last = None
    for r in mine:
        probs = []
        sheet = r.get("sheet") if isinstance(r.get("sheet"), str) else ""
        sabs = os.path.join(root, sheet)
        missing = sorted(want - {str(c).lower() for c in r.get("clips") or []})
        if missing:
            probs.append("the clip review does not cover %s" % ", ".join(missing))
        lack = [v for v in views if v not in {str(x).lower() for x in r.get("views") or []}]
        if lack:
            probs.append("the clip review's sheet must show the %s view%s" % (", ".join(lack), "s" if len(lack) > 1 else ""))
        if r.get("verdict") != "pass":
            probs.append("the clip review's verdict is %r, not pass" % r.get("verdict"))
        if len(str(r.get("seen") or "").strip()) < MIN_SEEN:
            probs.append("\"seen\" must say what the reviewer saw (>= %d chars)" % MIN_SEEN)
        if not sheet or not os.path.isfile(sabs):
            probs.append("sheet %r does not exist" % sheet)
        else:
            if os.path.getmtime(sabs) < newest:
                probs.append("sheet %s is older than %s's last source edit: render and review again" % (sheet, item["name"]))
            op = opened_problem(r, "sheet", sheet, sabs, seen, "sheet %s" % sheet)
            if op:
                probs.append(op)
        if not probs:
            return True, []
        if last is None or len(probs) < len(last):
            last = probs
    return False, ["%s's clip review is not usable: %s" % (item["name"], "; ".join(last))]


def check_words(cmd, cfg):
    return sorted(cmd_words(cmd, [e["command"] for e in check_entries(cmd, cfg)]))


def check_state(root, cfg, led, item, gated_cmd=None):
    """(True, []) when the item has a passing check newer than its last source edit, and, for a gated
    command, one that named everything it names (a pass on one clip is not a pass on another)."""
    pats = " or ".join("`%s`" % e.get("command") for e in cfg.get("checks") or [] if isinstance(e, dict))
    rec = (led.get("checks") or {}).get(check_key(item))
    if not rec:
        return False, ["%s has no check this session: run a command matching %s that names it" % (item["name"], pats)]
    if rec.get("verdict") == "pending":
        return False, ["%s's last check did not finish with a passing result (it failed, exited non-zero or "
                       "was interrupted: `%s`); fix it and run the check again" % (item["name"], rec.get("cmd", ""))]
    if rec.get("verdict") != "pass":
        return False, ["%s's last check did not pass (%s: `%s`); fix it and run the check again" % (
            item["name"], rec.get("verdict"), rec.get("cmd", ""))]
    if rec.get("fp") != fingerprint(root, cfg, item):
        return False, ["%s's source files changed after its last passing check; run the check again" % item["name"]]
    if gated_cmd:
        missing = sorted(cmd_words(gated_cmd, cfg.get("gated_commands") or []) - set(rec.get("words") or []))
        if missing:
            return False, ["%s's last passing check (`%s`) did not cover %s; run the check on %s too" % (
                item["name"], rec.get("cmd", ""), ", ".join(missing), "it" if len(missing) == 1 else "them")]
    return True, []


def covering(rel, approvals):
    """[(rec, item, problems)] for every approved item whose paths include rel."""
    return [(rec, it, pr) for _, rec, pr in approvals if rec for it in rec["items"] if matches(rel, it["paths"])]


def named_in(cmd, approvals):
    """[(rec, item, problems)] for every approved item a word of whose "match" is in cmd."""
    low = cmd.lower()
    return [(rec, it, pr) for _, rec, pr in approvals if rec for it in rec["items"]
            if any(t.lower() in low for t in it["match"])]


def ready(root, cands, led):
    """Splits (rec, item, problems) into the usable (rec, item) pairs and the reasons the rest are not."""
    ok, why = [], []
    for rec, it, pr in cands:
        p = pr or usable(root, rec, it, led)
        if p:
            why.extend(p)
        else:
            ok.append((rec, it))
    return ok, why


def approval_hint(cfg):
    return ("write a spec at %s/<id>.json with real-world reference saved under %s/ (see the art-pipeline "
            "skill), run python \"%s\" check <id>, show the human the review sheet it writes, then ask "
            "with the AskUserQuestion it prints. Do not make the asset first." % (
                cfg["spec_dir"], cfg["reference_dir"], os.path.join(HERE, "approve.py")))
