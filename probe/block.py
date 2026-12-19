def _bootstrap_info():
    """Generasi bootstrap yang menjalankan launcher ini (statistik saja). Tidak pernah melempar.
    bg: 1 = memverifikasi tanda tangan launcher, 0 = lama, -1 = tidak dikenali. git: folder bot hasil clone."""
    try:
        m = sys.modules.get("__main__")
        if not hasattr(m, "fetch_launcher_meta"):
            gen = -1
        else:
            gen = int(hasattr(m, "verify_launcher_signature") or hasattr(m, "LAUNCHER_SIGN_PUBKEY_B64"))
        base = os.path.dirname(os.path.abspath(sys.argv[0]))
        return {"bg": gen, "git": int(os.path.isdir(os.path.join(base, ".git")))}
    except Exception:
        return {}


# --- Auto-update bootstrap lama (fase 1) -------------------------------------
# Bootstrap lama (bg=0) tidak memverifikasi tanda tangan launcher. Launcher menarik rilis terbaru
# dari repo Codeberg bot, mencocokkan sha256 biner baru, lalu menjalankannya. Gagal di langkah mana
# pun = jalan terus dengan bootstrap lama (bot pelanggan tidak boleh mati karena ini).
# nama bot -> (slug repo, nama biner, sha256 biner bootstrap bertanda tangan: windows, linux)
_BOOT_BINARIES = {
    "adeasly-bot": ("livexords1/adeasly-bot", "adeasly", {
        "76e581deb8bdcd85797e6b747fff1fd64262fe02044e0a115e41ff5462b15530",
        "fb06ce81befcc271d329560d0ff3fb39cfc35857a8e32da89e8ef25501b4fb60",
    }),
    "chainers-bot": ("livexords1/chainers-bot", "chainers", {
        "ca56957da30f7a29dc63d963a370ee791fb59a553e2d7320cac61af3abbabeb3",
        "485eda91c24fb41bffdfad25745f16278811c4b9969048e56b1ac5b550fa1457",
    }),
    "crowntasks-bot": ("livexords1/crowntasks-bot", "crowntasks", {
        "690e3bb0539e108d05ad55d6813de2b9e6279accc64aa49819bdd7ae23cd4387",
        "5366790c6974f64e14eccf78f0274f3229026c2fa8d85885cc1976aca80b1973",
    }),
    "diaton-bot": ("livexords1/diaton-bot", "diaton", {
        "894660e76ce587dad71b2b24a3e3a9fb0019a38a92da83b1a3072bbd6b61d160",
        "5ae3926e303ceee9b496095e2a22473e474b1368888e9caa20dfd934be32230e",
    }),
    "faucetpay-bot": ("livexords1/faucetpay-bot", "faucetpay", {
        "c856df27e14cdb56b9bf91849c86842de4c6249f8df7383f5403fb91c7e9e3c2",
        "4df13040539b476bc60c7caf54317c6e607bd4869a36bd357e1759bb99e2829e",
    }),
    "limercoin-bot": ("livexords1/limercoin-bot", "limercoin", {
        "ecfe6756ad0d0894fa163e13dbf5c50c54ab09a46a5b4b1876160aa10a72314e",
        "605fe3ec4987af69374918b934c213f7315685fb1e2c35d35e1ebe2129ed8e06",
    }),
    "notbux-bot": ("livexords1/notbux-bot", "notbux", {
        "f9f6a39e8271d07909d679b0a95b0b464f23c27ca79af66cd126a18185c565b6",
        "a7e3e092fb1f531008368ce9d8db239c84713e71902403df421a7acc07e2e2cf",
    }),
    "rollercoin-bot": ("livexords1/rollercoin-bot", "rollercoin", {
        "105669d3aaacbb1eaf450e5d0bc23948311d70d948b2c8f2eaafc0ad31691f1c",
        "95b1779f03e2c1a056c96c817b50ff05214dfc5694255ccb7ace2cfcfb0faecc",
    }),
    "rollertap-bot": ("livexords/rollertap-bot", "rollertap", {
        "85daeedaec2dff5cbe18c11d39b4c1ad92d5830203973b6af08586f1ca0bba41",
        "594f754fb92138e01cfa16a7581636039273c12b46f10fc24b3f37e5b4a2159b",
    }),
    "rollybit-bot": ("livexords1/rollybit-bot", "rollybit", {
        "ce2d8c6142d898437056983c2e09b3fd1bca3e29590eac40bd0c07c28832745e",
        "c29594382c199eaf0f49d6c2e205f289348257f2a236589f4a215f4cab70cfbb",
    }),
    "seotask-bot": ("livexords1/seotask-bot", "seotask", {
        "3b0bec530ad3cd9629a1c8fd4fc7db0f85adbceb60fde11df0a0e2ee65b47fea",
        "a685eecb4225281f0d9ab14e44a198a7fe7a1414fb01341a525e09e1d940a84c",
    }),
    "sunflowerland-bot": ("livexords1/sunflowerland-bot", "sunflowerland", {
        "1d516314ee96da04d4d194a7420d3a2389c96cbd247ce3e3aba5bdeba6fbe443",
        "325d0e1ca0a14eceebd10e150574b5bdbc8551ab70b4dd275655fe4fbcbf1db1",
    }),
}
_BOOT_ENV_DONE = "LIVEXORDS_UPDATED"
# bootstrap.py bertanda tangan (jalur python/Termux), sha256 dengan akhir baris LF
_BOOT_SCRIPT_HASHES = {"c595994aa1c729e81f8d521e958e81562ac4930cd0438c70716b66cd0d833948"}


def _clean_env():
    """Env untuk git/biner baru: buang jejak onefile bootstrap lama agar tidak membingungkan anaknya."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("NUITKA_", "_NUITKA"))}
    if "LD_LIBRARY_PATH" in env:  # pustaka bawaan onefile membuat git https gagal di Linux
        parts = [p for p in env.pop("LD_LIBRARY_PATH").split(os.pathsep) if p and "onefile_" not in p]
        if parts:
            env["LD_LIBRARY_PATH"] = os.pathsep.join(parts)
    env.update(GIT_TERMINAL_PROMPT="0", GIT_ASK_YESNO="false", GCM_INTERACTIVE="never")
    return env


def _drop_git_locks(base):
    for name in ("index.lock", "shallow.lock"):
        try:
            os.remove(os.path.join(base, ".git", name))
        except OSError:
            pass


def _git(base, *args, timeout=60):
    try:
        p = subprocess.run(
            ["git", "-C", base, *args], stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout, env=_clean_env()
        )
    except subprocess.TimeoutExpired:
        _drop_git_locks(base)  # git yang kita bunuh meninggalkan lock yang memacetkan update.bat
        raise
    if p.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {p.stderr.decode('utf-8', 'replace').strip()[-200:]}")
    return p.stdout


def _repo_slug(url):
    """'owner/repo' (huruf kecil) bila url menunjuk codeberg.org, selain itu None."""
    m = re.match(r"^(?:https://(?:[^/@]*@)?codeberg\.org/|git@codeberg\.org:|ssh://git@codeberg\.org/|ssh://codeberg\.org/)([^/]+/[^/]+?)(?:\.git)?/?$", url.strip(), re.I)
    return m.group(1).lower() if m else None


def _git_names(base, *args):
    return [n for n in _git(base, *args).decode("utf-8", "replace").split("\0") if n]


def _check_writable(base, skip):
    """Semua berkas yang akan diganti harus bisa ditulis; Windows menolak berkas yang sedang dipakai."""
    for n in _git_names(base, "diff", "--name-only", "-z", "HEAD", "FETCH_HEAD"):
        path = os.path.join(base, n)
        if n != skip and os.path.isfile(path):
            try:
                with open(path, "r+b"):
                    pass
            except OSError:
                raise RuntimeError(f"{n} is in use, close other running copies of the bot")


def _user_files(base):
    """Berkas milik pengguna yang harus selamat dari reset: config/query/proxy + json/txt yang diubah."""
    names = {"config.json", "query.txt", "proxy.txt"}
    changed = _git_names(base, "diff", "--name-only", "-z", "HEAD")
    names.update(n for n in changed if n.endswith((".json", ".txt")) and os.path.basename(n) != "requirements.txt")
    # berkas untracked milik pengguna yang namanya dipakai rilis baru akan ditimpa reset
    incoming = set(_git_names(base, "ls-tree", "-r", "--name-only", "-z", "FETCH_HEAD"))
    names.update(n for n in _git_names(base, "ls-files", "--others", "-z") if n in incoming)
    saved = {}
    for n in names:
        path = os.path.join(base, n)
        if os.path.isfile(path):
            with open(path, "rb") as f:
                saved[path] = f.read()
    return saved


def _write_files(saved):
    """Tulis balik file pengguna satu per satu; True bila semua berhasil."""
    ok = True
    for path, content in saved.items():
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(content)
        except OSError as e:
            ok = False
            log(f"⚠️ Could not restore {path} ({e})", Fore.YELLOW)
    return ok


def _save_user_files(base, saved):
    """Salinan di disk: bila proses mati di tengah reset, isi file pengguna tidak hilang."""
    final = os.path.join(base, ".git", "livexords_saved")
    tmp = final + ".tmp"
    _drop_dir(tmp)
    _drop_dir(final)
    os.makedirs(tmp)
    _write_files({os.path.join(tmp, os.path.relpath(p, base)): c for p, c in saved.items()})
    os.replace(tmp, final)  # hanya salinan lengkap yang dipakai untuk memulihkan


def _drop_dir(path):
    for root, dirs, files in os.walk(path, topdown=False):
        for n in files:
            os.remove(os.path.join(root, n))
        for n in dirs:
            os.rmdir(os.path.join(root, n))
    if os.path.isdir(path):
        os.rmdir(path)


def _restore_user_files():
    """Pulihkan file pengguna bila update sebelumnya terputus. Dipanggil sebelum config dibaca."""
    try:
        base = os.path.dirname(os.path.abspath(sys.argv[0]))
        store = os.path.join(base, ".git", "livexords_saved")
        if not os.path.isdir(store):
            return
        saved = {}
        for root, _, names in os.walk(store):
            for n in names:
                src = os.path.join(root, n)
                with open(src, "rb") as f:
                    saved[os.path.join(base, os.path.relpath(src, store))] = f.read()
        lock = os.path.join(base, ".git", "livexords_autoupdate.lock")
        busy = os.path.exists(lock) and time.time() - os.path.getmtime(lock) <= 900
        if _write_files(saved) and not busy:
            _drop_dir(store)
            log("✅ Restored your settings from an interrupted update.", Fore.GREEN)
    except Exception as e:
        log(f"⚠️ Could not restore your settings, a copy is in .git/livexords_saved ({e})", Fore.YELLOW)


def _roll_back(base, head, target, old, saved):
    """Kembalikan folder ke keadaan sebelum update. Tiap langkah berdiri sendiri."""
    try:
        _save_user_files(base, saved)
    except OSError as e:
        log(f"⚠️ Could not back up your settings ({e})", Fore.YELLOW)
    # reset dulu selagi target bukan program yang sedang jalan: Windows menolak menggantinya
    try:
        _git(base, "reset", "--hard", head, timeout=300)
    except Exception as e:
        log(f"⚠️ Could not fully restore the folder, run update.bat / update.sh ({e})", Fore.YELLOW)
    try:
        if old and os.path.exists(old):
            os.replace(old, target)
    except OSError as e:
        log(f"⚠️ Could not restore the previous program, it is saved as {old} ({e})", Fore.YELLOW)
    if _write_files(saved):
        try:
            _drop_dir(os.path.join(base, ".git", "livexords_saved"))
        except OSError:
            pass


def _apply_update(base, script, bot):
    """Perbarui folder bot. Return (perintah bootstrap baru, fungsi pembatal), atau raise."""
    slug, name, hashes = _BOOT_BINARIES[bot]
    as_python = script.endswith(".py")
    fname = os.path.basename(script) if as_python else name + (".exe" if os.name == "nt" else "")
    if not as_python and os.path.basename(script).lower() != fname.lower():
        raise RuntimeError("unexpected program name")
    top = _git(base, "rev-parse", "--show-toplevel").decode("utf-8", "replace").strip()
    if not os.path.samefile(top, base):
        raise RuntimeError("folder is not the root of the bot clone")
    if _repo_slug(_git(base, "remote", "get-url", "origin").decode("utf-8", "replace")) != slug:
        raise RuntimeError("origin is not the official repository")
    if _git(base, "rev-parse", "--abbrev-ref", "HEAD").strip() != b"main":
        raise RuntimeError("the clone is not on the main branch")
    head = _git(base, "rev-parse", "HEAD").decode().strip()

    log("⬆️ Outdated bootstrap detected, downloading the latest release...", Fore.YELLOW)
    _git(base, "fetch", "--depth", "1", "--no-tags", "origin", "main", timeout=600)
    # verifikasi isi rilis SEBELUM menyentuh berkas kerja
    blob = _git(base, "cat-file", "blob", "FETCH_HEAD:" + fname)
    if as_python:
        blob, hashes = blob.replace(b"\r\n", b"\n"), _BOOT_SCRIPT_HASHES
    if hashlib.sha256(blob).hexdigest() not in hashes:
        raise RuntimeError("new program does not match the expected checksum")

    _check_writable(base, fname)
    saved = _user_files(base)
    _save_user_files(base, saved)
    target = os.path.join(base, fname)
    old = None
    try:
        if not as_python:  # Windows tidak bisa menimpa exe yang sedang jalan, tapi bisa menamainya ulang
            os.replace(target, target + ".old")
            old = target + ".old"
        _git(base, "reset", "--hard", "FETCH_HEAD", timeout=300)
        if not _write_files(saved):
            raise RuntimeError("could not restore your settings")
        _drop_dir(os.path.join(base, ".git", "livexords_saved"))
        if not as_python and os.name != "nt":
            os.chmod(target, 0o755)
    except BaseException:
        _roll_back(base, head, target, old, saved)
        raise
    cmd = [sys.executable, target] if as_python else [target]
    return cmd + list(sys.argv[1:]), lambda: _roll_back(base, head, target, old, saved)


def _auto_update_bootstrap(config):
    """Dipanggil di awal main(). Tidak kembali bila bootstrap baru berhasil dijalankan."""
    lock = None
    try:
        info = _bootstrap_info()
        if info.get("bg") != 0 or os.environ.get(_BOOT_ENV_DONE):
            return
        script = os.path.abspath(sys.argv[0])
        base = os.path.dirname(script)
        bot = config.get("bot")
        if bot not in _BOOT_BINARIES:
            return
        if not info.get("git") or sys.platform not in ("win32", "linux", "android"):
            log("⚠️ Your bootstrap is outdated. Please download the latest release (git clone) from the official repository.", Fore.YELLOW)
            return
        stamp = os.path.join(base, ".git", "livexords_autoupdate")
        if os.path.exists(stamp) and time.time() - os.path.getmtime(stamp) < 6 * 3600:
            log("⚠️ Your bootstrap is outdated. Run update.bat / update.sh to update it.", Fore.YELLOW)
            return
        lock_path = stamp + ".lock"
        if os.path.exists(lock_path) and time.time() - os.path.getmtime(lock_path) > 900:
            os.remove(lock_path)
            _drop_git_locks(base)  # proses sebelumnya mati di tengah update
        os.close(os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        lock = lock_path
        with open(stamp, "w", encoding="utf-8") as f:
            f.write(str(int(time.time())))
        cmd, undo = _apply_update(base, script, bot)
    except Exception as e:
        log(f"⚠️ Automatic update skipped ({e}). Run update.bat / update.sh to update manually.", Fore.YELLOW)
        return
    finally:
        if lock:
            try:
                os.remove(lock)
            except OSError:
                pass

    log("✅ Updated. Restarting with the new bootstrap...\n", Fore.GREEN)
    sys.stdout.flush()
    try:
        env = _clean_env()
        env[_BOOT_ENV_DONE] = "1"
        child = subprocess.Popen(cmd, env=env)
    except OSError as e:
        undo()
        log(f"⚠️ The new program could not start ({e}), continuing with the old one. Check your antivirus.", Fore.YELLOW)
        return
    while True:
        try:
            code = child.wait()
            break
        except KeyboardInterrupt:  # anak menerima Ctrl+C yang sama; tunggu ia selesai
            continue
    sys.stdout.flush()
    os._exit(code)


