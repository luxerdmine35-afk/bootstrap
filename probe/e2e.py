"""E2E auto-update dengan biner onefile asli. Pakai: e2e.py <old> <new>"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# runner Windows: pipe default cp1252, log berisi emoji
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OLD, NEW = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
NAME = OLD.name
BLOCK = (Path(__file__).parent / "block.py").read_text(encoding="utf-8")
HEAD = """
import hashlib, os, re, subprocess, sys, time
from colorama import Fore
def log(m, c=None):
    print(m, flush=True)
"""
TAIL = """
_slug, _name, _ = _BOOT_BINARIES["rollercoin-bot"]
_BOOT_BINARIES["rollercoin-bot"] = (_slug, _name, {"__HASH__"})
_repo_slug = lambda u: _slug
info = _bootstrap_info()
print("PROBE info", info, "argv0", sys.argv[0], "args", sys.argv[1:], flush=True)
print("PROBE env", sorted(k for k in os.environ if "NUITKA" in k.upper() or k == "LD_LIBRARY_PATH"), flush=True)
if info.get("bg") == 1:
    print("PROBE NEW", flush=True)
    sys.exit(7)
if os.environ.get("PROBE_FAIL_START"):
    _real_popen = subprocess.Popen

    def _popen(cmd, *a, **k):
        if cmd[0] != "git":
            raise OSError("blocked by test")
        return _real_popen(cmd, *a, **k)

    subprocess.Popen = _popen
_restore_user_files()
base = os.path.dirname(os.path.abspath(sys.argv[0]))
print("PROBE https", _git(base, "ls-remote", "https://codeberg.org/LIVEXORDS1/rollercoin-bot.git", "HEAD").split()[0].decode(), flush=True)
_auto_update_bootstrap({"bot": "rollercoin-bot"})
print("PROBE OLD continues", flush=True)
sys.exit(3)
"""


def git(d, *a):
    subprocess.run(["git", "-C", str(d), *a], check=True, capture_output=True)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def scenario(label, allow_hash, expect_code, expect_hash, fail_start=False):
    root = Path(tempfile.mkdtemp(prefix="e2e "))
    origin, seed, client = root / "origin.git", root / "seed", root / "bot folder"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
    subprocess.run(["git", "clone", "-q", str(origin), str(seed)], check=True, capture_output=True)
    for k, v in (("user.email", "t@t"), ("user.name", "t"), ("core.autocrlf", "false")):
        git(seed, "config", k, v)
    shutil.copy2(OLD, seed / NAME)
    os.chmod(seed / NAME, 0o755)
    (seed / "config.json").write_text('{"template": 1}')
    git(seed, "add", "-A")
    git(seed, "commit", "-qm", "old")
    git(seed, "push", "-q", "origin", "HEAD:main")
    subprocess.run(["git", "clone", "-q", "-c", "core.autocrlf=false", str(origin), str(client)], check=True)
    (client / "config.json").write_text('{"mine": 1}')
    shutil.copy2(NEW, seed / NAME)
    git(seed, "commit", "-qam", "new")
    git(seed, "push", "-q", "origin", "HEAD:main")
    launcher = root / "launcher.py"
    launcher.write_text(HEAD + BLOCK + TAIL.replace("__HASH__", allow_hash), encoding="utf-8")
    env = dict(os.environ, PROBE_LAUNCHER=str(launcher), PYTHONIOENCODING="utf-8")
    if fail_start:
        env["PROBE_FAIL_START"] = "1"
    old_head = subprocess.run(["git", "-C", str(client), "rev-parse", "HEAD"], check=True, capture_output=True).stdout

    def run():
        # cwd sengaja bukan folder bot (seperti shortcut)
        p = subprocess.run([str(client / NAME), "a1", "b 2"], cwd=root, env=env, capture_output=True, timeout=300)
        out = (p.stdout + p.stderr).decode("utf-8", "replace")
        print(f"----- {label}: exit={p.returncode}\n{out}", flush=True)
        return p.returncode, out

    code, out = run()
    assert code == expect_code, f"{label}: exit {code}"
    assert sha(client / NAME) == expect_hash, f"{label}: program hash"
    assert (client / "config.json").read_text() == '{"mine": 1}', f"{label}: config lost"
    assert not (client / ".git" / "index.lock").exists(), f"{label}: index.lock left"
    assert not (client / ".git" / "livexords_saved").exists(), f"{label}: backup left"
    if fail_start:
        assert "could not start" in out and "Could not" not in out, f"{label}: rollback warnings"
        head = subprocess.run(["git", "-C", str(client), "rev-parse", "HEAD"], check=True, capture_output=True).stdout
        assert head == old_head, f"{label}: HEAD not restored"
        dirty = subprocess.run(["git", "-C", str(client), "status", "--porcelain"], check=True, capture_output=True, text=True).stdout
        assert dirty.split() == ["M", "config.json"], f"{label}: tree {dirty!r}"
    if expect_code == 7:
        after = out.split("Restarting", 1)[1]
        assert "args ['a1', 'b 2']" in after, f"{label}: args"
        code, out = run()
        assert code == 7 and "Restarting" not in out, f"{label}: second run"
    print(f"PASS {label}", flush=True)


assert sha(OLD) != sha(NEW)
scenario("update", sha(NEW), 7, sha(NEW))
scenario("bad-checksum", "0" * 64, 3, sha(OLD))
scenario("start-failure", sha(NEW), 3, sha(OLD), fail_start=True)
