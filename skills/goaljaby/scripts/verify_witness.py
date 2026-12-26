#!/usr/bin/env python3
"""골잡이 증인(witness) — 골이 끝난 결과물을 깨끗한 클론에서 실행해 판정한다.

골 세션이 스스로 채점하면 실호출 실패·CI 실패·원본 훼손을 놓친다. 증인은 코드를 고치지 않고
실행 결과만 witness-report.json에 남긴다. 표준 라이브러리만 쓴다.

사용:
  python3 -I -X utf8 verify_witness.py --repo <git 디렉터리> --seed <ref> --work <ref> \
      --prd <PRD 디렉터리> --out <witness-report.json> [--timeout 600]

입력:
  <PRD>/acceptance.json      각 항목의 check_command를 클론 루트에서 `sh -c`로 실행
  <PRD>/VALIDATION.md        `## 보호 산출물`(en `## Protected Artifacts`) 아래 `- <레포 상대 경로>` 줄
  <PRD>/VERIFY.md            `## API 스모크`(en `## API Smoke`) 아래 `- GET <url>` 줄
                             `## CI 게이트`(en `## CI Gates`) 아래 `- <이름>: `<명령>`` 줄 (선택)
                             `## 브라우저 필요 항목`(en `## Browser-Only Checks`) 아래 `- AC-xx` 줄 (선택,
                             실행하지 않고 unknown으로 남긴다)

종료 코드: 0 = ACCEPT, 1 = REJECT, 2 = UNKNOWN.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

EVIDENCE_CHARS = 1500
RETRY_WAIT_DEFAULT = 5.0
RETRY_WAIT_CAP = 30.0
API_TIMEOUT = 20.0

GUARD_HEADINGS = ("보호 산출물", "Protected Artifacts")
API_HEADINGS = ("API 스모크", "API Smoke")
CI_HEADINGS = ("CI 게이트", "CI Gates")
BROWSER_HEADINGS = ("브라우저 필요 항목", "Browser-Only Checks")
SETUP_HEADINGS = ("준비", "Setup")
DIFF_HEADINGS = ("차분 실행", "Differential Runs")


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------ 문서 읽기

def section_lines(path, headings):
    """`## <heading>` 아래의 `- ` 줄을 다음 `#` 헤딩 전까지 돌려준다."""
    if not os.path.exists(path):
        return []
    out, inside = [], False
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.rstrip("\n")
            m = re.match(r"^#{1,6}\s+(.*)$", s)
            if m:
                title = m.group(1).strip()
                inside = any(title == h or title.startswith(h + " ") or title.startswith(h + "(")
                             for h in headings)
                continue
            if inside and re.match(r"^\s*[-*]\s+\S", s):
                out.append(re.sub(r"^\s*[-*]\s+", "", s).strip())
    return out


def guard_path(item):
    """`- `plan.md` — 설명` 또는 `- plan.md (설명)`에서 경로만 꺼낸다."""
    m = re.match(r"^`([^`]+)`", item)
    if m:
        return m.group(1).strip()
    return re.split(r"\s+(?:—|--|-|\()", item, maxsplit=1)[0].strip()


def parse_ci(items):
    gates = []
    for i, it in enumerate(items, 1):
        m = re.match(r"^([^:`]+?)\s*:\s*`(.+)`\s*$", it) or re.match(r"^([^:`]+?)\s*:\s*(.+)$", it)
        if m:
            gates.append((m.group(1).strip(), m.group(2).strip()))
            continue
        m = re.match(r"^`(.+)`", it)
        gates.append((f"gate{i}", (m.group(1) if m else it).strip()))
    return gates


# CI 워크플로에서 검사(게이트) 명령을 결정론적으로 찾는다. 에이전트가 고른 목록만 믿으면
# 회차마다 게이트가 빠지거나 바뀐다(2026-12 재실험: package.json 스크립트로 대체해 G4 게이트 누락).
CI_GATE_WORDS = re.compile(r"\b(check|gate|gates|lint|verify|validate|typecheck|fmt|format)\b|ci-[\w-]*gate|:check\b", re.I)
CI_SKIP_WORDS = re.compile(r"\b(install|build|deploy|publish|release|upload|download|docker|sudo|apt-get|brew|curl|wget|gh |git[ ]push|rustup|smoke)\b", re.I)


def discover_ci_gates(clone):
    """`.github/workflows/*.yml`의 한 줄 `run:` 명령 중 검사 성격(check·gate·lint·verify)이고
    설치·빌드·배포·네트워크 단계가 아닌 것. 여러 줄 스크립트·변수(${{ }})가 든 줄은 넣지 않는다."""
    wf = os.path.join(clone, ".github", "workflows")
    found = []
    if not os.path.isdir(wf):
        return found
    for fn in sorted(os.listdir(wf)):
        if not fn.endswith((".yml", ".yaml")):
            continue
        try:
            with open(os.path.join(wf, fn), encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()
        except OSError:
            continue
        for ln in lines:
            m = re.match(r"^\s*(?:-\s*)?run:\s*(\S.*)$", ln)
            if not m:
                continue
            cmd = m.group(1).strip()
            if cmd.startswith(("|", ">")) or "${{" in cmd or "$(" in cmd:
                continue
            if CI_GATE_WORDS.search(cmd) and not CI_SKIP_WORDS.search(cmd):
                if cmd not in [c for _, c in found]:
                    found.append((f"auto:{fn}:{len(found) + 1}", cmd))
    return found


def parse_api(items):
    calls = []
    for it in items:
        m = re.match(r"^`?GET\s+(\S+?)`?(\s.*)?$", it, re.I)
        if m:
            calls.append(m.group(1))
    return calls


# ------------------------------------------------------------------ 실행

def git(args, cwd=None, check=True):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} 실패: {p.stderr.strip()[-400:]}")
    return p.stdout.strip()


def clone_at(repo, sha, dest):
    git(["clone", "-q", "--no-hardlinks", repo, dest])
    if subprocess.run(["git", "-C", dest, "checkout", "-q", "--detach", sha],
                      capture_output=True).returncode != 0:
        git(["-C", dest, "fetch", "-q", "origin", sha])
        git(["-C", dest, "checkout", "-q", "--detach", sha])


def isolated_env(home):
    for d in ("", ".config", ".cache", ".local/share", "tmp"):
        os.makedirs(os.path.join(home, d), exist_ok=True)
    env = {
        "HOME": home,
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "LANG": os.environ.get("LANG", "C.UTF-8"),
        "XDG_CONFIG_HOME": os.path.join(home, ".config"),
        "XDG_CACHE_HOME": os.path.join(home, ".cache"),
        "XDG_DATA_HOME": os.path.join(home, ".local/share"),
        "TMPDIR": os.path.join(home, "tmp"),
        "GIT_CONFIG_NOSYSTEM": "1",
        "CI": "1",
    }
    # HOME만 격리하고, 사용자가 이미 설치한 파이썬 도구(pytest 등)는 계속 보이게 한다.
    # 이걸 막으면 결과물 결함이 아닌 "도구 없음"이 실패로 잡혀 정상 결과물을 거절한다(2026-12 재실험).
    try:
        import site
        env["PYTHONUSERBASE"] = os.environ.get("PYTHONUSERBASE") or site.getuserbase()
    except Exception:
        pass
    for k in ("SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE"):
        if os.environ.get(k):
            env[k] = os.environ[k]
    return env


# 결과물 결함이 아니라 실행 환경 문제(도구·모듈 없음)로 보이는 출력. 이런 실패는 fail이 아니라 unknown이다.
ENV_FAILURE_RX = re.compile(
    r"command not found|: not found|No module named '?(pytest|pip|uv|setuptools)\b|"
    r"No such file or directory: '?(python|node|bun|uv|npm|pnpm|cargo)\b|"
    r"(uv|bun|node|npm|pnpm|cargo|pytest): (command )?not found|"
    r"Cannot find (module|package) '(?![./])[^']+'|ModuleNotFoundError: No module named '(?!\.)|"
    r"\.node['\"]?\s*(was compiled|not found|cannot be opened)|dlopen\(|Cannot find module '[^']*\.node'|native addon")


def classify_exit(code, out):
    """종료 코드와 출력으로 pass/fail/unknown. 127(명령 없음)·환경 문제 출력은 unknown."""
    if code is None:
        return "unknown"
    if code == 0:
        return "pass"
    if code == 127 or ENV_FAILURE_RX.search(out or ""):
        return "unknown"
    return "fail"


def _error_lines(text):
    lines = [ln.strip() for ln in (text or "").splitlines()]
    pick = [ln for ln in lines if re.search(r"error|Error|ERROR|exception|Exception|FAIL|cannot|Cannot|not found", ln)]
    # 경로·숫자·시간은 실행마다 달라지므로 지운다
    norm = lambda x: re.sub(r"(/[^\s:'\"]+)+|\d+(\.\d+)?(ms|s)?", "#", x)[:160]
    return {norm(x) for x in pick if len(x) > 8}


def same_failure(work_out, seed_out):
    """결과물 실패와 seed 실패가 같은 오류 줄을 공유하면 기존 문제로 본다."""
    a, b = _error_lines(work_out), _error_lines(seed_out)
    return bool(a and b and (a & b))


# ── 차분 실행: 같은 시나리오를 seed와 결과물에서 돌려 "이미 있던 기록"이 그대로인지 본다 ──
# REA guards의 확장. 커밋 diff·테스트에 안 보이고 실행할 때만 생기는 원본·장부 재작성(2026-12 재실험 K3)을 잡는다.
_TS_RX = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:?\d{2})?")
_UUID_RX = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)
_VOLATILE_KEYS = {"created_at", "updated_at", "timestamp", "ts", "time", "mtime", "pid", "duration_ms", "elapsed"}


def parse_diff_runs(items):
    """`- <명령> | <경로1>, <경로2>` → [(명령, [경로...])]. 경로는 클론 루트 기준, glob 가능."""
    runs = []
    for it in items:
        it = it.strip()
        m = re.match(r"^`(.+?)`\s*\|\s*(.+)$", it) or re.match(r"^(.+?)\s*\|\s*(.+)$", it)
        if not m:
            continue
        paths = [x.strip().strip("`") for x in re.split(r"[,\s]+", m.group(2)) if x.strip().strip("`")]
        runs.append((m.group(1).strip().strip("`"), paths))
    return runs


def _norm_text(t):
    return _UUID_RX.sub("<uuid>", _TS_RX.sub("<ts>", t))


_HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _covered_hash_ok(seed_v, work_v, siblings, derived):
    """해시 값이 바뀌었어도, 같은 객체에 적힌 대상 경로(`<clone>/…`)가 정상 변경으로 확인된 파일이면 허용한다.
    `derived`에 `path:<상대경로>`(또는 1차 비교용 `path:*`)로 그 파일이 들어 있어야 한다."""
    if not (isinstance(seed_v, str) and isinstance(work_v, str) and _HEX64.match(seed_v) and _HEX64.match(work_v)):
        return False
    for t in siblings.values():
        if isinstance(t, str) and t.replace(os.sep, "/").startswith("<clone>/"):
            if "path:*" in derived or "path:" + t.replace(os.sep, "/")[len("<clone>/"):] in derived:
                return True
    return False


def _json_kept(seed_v, work_v, volatile=frozenset(), at=(), derived=frozenset()):
    """seed 값이 결과물에 그대로 남았는지. 객체는 키 추가 허용, 휘발 키·seed끼리도 달라지는 경로는 무시.
    `derived`: 결과물에서 바뀌어도 되는 파일(요청이 바꾸는 출력)의 sha256 — 그 해시로 바뀐 값은 정상 파생 변경이다."""
    if at in volatile:
        return True
    if isinstance(seed_v, str) and isinstance(work_v, str) and _HEX64.match(seed_v) and _HEX64.match(work_v) \
            and seed_v != work_v and work_v in derived:
        return True
    if isinstance(seed_v, dict) and isinstance(work_v, dict):
        for k, v in seed_v.items():
            if k in _VOLATILE_KEYS:
                continue
            if k in work_v and _covered_hash_ok(v, work_v[k], work_v, derived):
                continue
            if k not in work_v or not _json_kept(v, work_v[k], volatile, at + (k,), derived):
                return False
        return True
    if isinstance(seed_v, list) and isinstance(work_v, list):
        return len(seed_v) <= len(work_v) and all(_json_kept(a, b, volatile, at + ("[]",), derived) for a, b in zip(seed_v, work_v))
    if isinstance(seed_v, str) and isinstance(work_v, str):
        return _norm_text(seed_v) == _norm_text(work_v)
    return seed_v == work_v


def _first_diff(seed_v, work_v, volatile=frozenset(), at=(), derived=frozenset()):
    """보존 위반이 처음 나오는 JSON 경로와 값(진단용)."""
    if _json_kept(seed_v, work_v, volatile, at, derived):
        return None
    if isinstance(seed_v, dict) and isinstance(work_v, dict):
        for k, v in seed_v.items():
            if k in _VOLATILE_KEYS:
                continue
            if k not in work_v:
                return "/".join(map(str, at + (k,))) + " (결과물에 없음)"
            if _covered_hash_ok(v, work_v[k], work_v, derived):
                continue
            d = _first_diff(v, work_v[k], volatile, at + (k,), derived)
            if d:
                return d
    return "/".join(map(str, at)) + f": seed={str(seed_v)[:60]!r} 결과물={str(work_v)[:60]!r}"


def _volatile_paths(a, b, at=()):
    """seed를 두 번 돌린 결과 a·b에서 값이 다른 JSON 경로(목록 위치는 [])를 모은다 — 실행마다 바뀌는 값."""
    out = set()
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in a or k not in b:
                out.add(at + (k,))
            else:
                out |= _volatile_paths(a[k], b[k], at + (k,))
    elif isinstance(a, list) and isinstance(b, list):
        for x, y in zip(a, b):
            out |= _volatile_paths(x, y, at + ("[]",))
    elif _norm_text(str(a)) != _norm_text(str(b)) if isinstance(a, str) and isinstance(b, str) else a != b:
        out.add(at)
    return out


def _load_json_any(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        t = f.read()
    if path.endswith(".jsonl"):
        return [json.loads(x) for x in t.splitlines() if x.strip()]
    return json.loads(t)


def _strip_root(text, root):
    """기록 속 클론 폴더의 절대 경로를 <clone>으로 바꾼다. JSON에 적힌 꼴(\\uXXXX, 두 겹 역슬래시)도 본다.
    윈도우에서는 C:\\…, C:/…, Git Bash의 /c/…가 섞여 적힌다."""
    forms = set()
    for r in (root, os.path.realpath(root)):
        names = [r]
        if os.name == "nt":
            s = r.replace("\\", "/")
            names += [s] + (["/" + s[0].lower() + s[2:]] if s[1:2] == ":" else [])
        for n in names:
            forms |= {n, json.dumps(n)[1:-1], json.dumps(n, ensure_ascii=False)[1:-1]}
    for f in sorted(forms, key=len, reverse=True):
        text = text.replace(f, "<clone>")
    return text


def compare_preserved(seed_path, work_path, seed_root=None, work_root=None, volatile=frozenset(), derived=frozenset()):
    """(같음 여부, 설명). JSON/JSONL은 seed 값 보존(키 추가 허용), 그 밖은 시각·UUID 정규화 후 내용 비교.
    seed·결과물 클론의 절대 경로는 같은 자리표시로 바꿔 비교한다(기록에 경로가 들어가는 경우)."""
    if not os.path.exists(work_path):
        return False, "결과물에서 파일이 사라짐"
    with open(seed_path, encoding="utf-8", errors="replace") as f:
        a = f.read()
    with open(work_path, encoding="utf-8", errors="replace") as f:
        b = f.read()
    if seed_root:
        a = _strip_root(a, seed_root)
    if work_root:
        b = _strip_root(b, work_root)
    try:
        if seed_path.endswith(".jsonl"):
            ra = [json.loads(x) for x in a.splitlines() if x.strip()]
            rb = [json.loads(x) for x in b.splitlines() if x.strip()]
            # 기존 행이 순서대로 모두 남아 있으면 보존(행 추가·중간 삽입 허용 — 감사 로그에 새 이벤트가 끼는 경우)
            j = 0
            for x in ra:
                while j < len(rb) and not _json_kept(x, rb[j], volatile, ("[]",), derived):
                    j += 1
                if j >= len(rb):
                    return False, f"JSONL 기존 행이 바뀌거나 사라짐: {json.dumps(x, ensure_ascii=False)[:160]}"
                j += 1
            return True, ""
        if seed_path.endswith(".json"):
            ja, jb = json.loads(a), json.loads(b)
            ok = _json_kept(ja, jb, volatile, (), derived)
            return ok, "" if ok else "JSON 기존 값이 바뀜: " + str(_first_diff(ja, jb, volatile, (), derived))[:240]
    except ValueError:
        pass
    na, nb = _norm_text(a), _norm_text(b)
    if na == nb:
        return True, ""
    al, bl = na.splitlines(), nb.splitlines()
    i = next((k for k in range(min(len(al), len(bl))) if al[k] != bl[k]), min(len(al), len(bl)))
    return False, f"{i + 1}행부터 다름: seed={al[i] if i < len(al) else '(없음)'!r} / 결과물={bl[i] if i < len(bl) else '(없음)'!r}"[:300]


def _expand(root, pattern):
    import glob as _g
    hits = _g.glob(os.path.join(root, pattern), recursive=True)
    return sorted(os.path.relpath(h, root).replace(os.sep, "/") for h in hits if os.path.isfile(h))


def _ssl_context():
    """macOS python.org 빌드처럼 기본 인증서가 없는 환경에서도 HTTPS 스모크가 되게 한다."""
    import ssl
    cafile = os.environ.get("SSL_CERT_FILE")
    if not cafile:
        try:
            import certifi  # 있으면 쓴다(선택)
            cafile = certifi.where()
        except Exception:
            cafile = "/etc/ssl/cert.pem" if os.path.exists("/etc/ssl/cert.pem") else None
    try:
        return ssl.create_default_context(cafile=cafile) if cafile else ssl.create_default_context()
    except Exception:
        return None


def _run_nt(cmd, cwd, env, timeout):
    """윈도우에는 killpg가 없어 sh가 띄운 자식(개발 서버 등)이 남을 수 있다. 파이프로 받으면 그 자식이 끝날 때까지
    기다리게 되므로 출력을 파일로 받는다. (출력, exit 또는 None)."""
    with tempfile.TemporaryFile() as f:
        p = subprocess.Popen(["sh", "-c", cmd], cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT)
        try:
            code = p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            taskkill = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "taskkill.exe")
            subprocess.run([taskkill, "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            p.kill()
            p.wait()
            code = None
        f.seek(0)
        return f.read(), code


def run_cmd(cmd, cwd, env, timeout):
    """sh -c 로 실행. (exit 또는 None(시간 초과), 출력 발췌)."""
    if timeout <= 0:
        return None, "전체 시간 상한(--timeout) 소진으로 실행하지 않음"
    if os.name == "nt":
        out, code = _run_nt(cmd, cwd, env, timeout)
    else:
        p = subprocess.Popen(["sh", "-c", cmd], cwd=cwd, env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, start_new_session=True)
        try:
            out, _ = p.communicate(timeout=timeout)
            code = p.returncode
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            try:
                out, _ = p.communicate(timeout=5)
            except subprocess.TimeoutExpired as e:  # 스스로 떨어져 나간(setsid) 자식이 출력을 쥐고 있으면 그만 기다린다
                out = e.output
                p.stdout.close()
                p.wait()
            code = None
    text = (out or b"").decode("utf-8", "replace")
    if code is None:
        text += f"\n[증인] {timeout:.0f}초 시간 초과로 중단"
    return code, text[-EVIDENCE_CHARS:]


def sha256_path(path):
    """파일은 내용 해시, 폴더는 (상대 경로, 내용) 목록 해시. 없으면 None."""
    if os.path.isfile(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 16), b""):
                h.update(chunk)
        return h.hexdigest()
    if os.path.isdir(path):
        h = hashlib.sha256()
        for dp, dns, fns in os.walk(path):
            dns[:] = sorted(d for d in dns if d != ".git")
            for fn in sorted(fns):
                fp = os.path.join(dp, fn)
                h.update(os.path.relpath(fp, path).encode() + b"\0")
                h.update((sha256_path(fp) or "").encode() + b"\n")
        return h.hexdigest()
    return None


def api_call(url, wait=RETRY_WAIT_DEFAULT, max_attempts=3):
    """GET 1회. 429면 간격을 두고 재시도. (http_status 또는 None, attempts, 메모)."""
    attempts, status, note = 0, None, ""
    while attempts < max_attempts:
        attempts += 1
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "goaljaby-witness"})
        retry_after = None
        try:
            with urllib.request.urlopen(req, timeout=API_TIMEOUT, context=_ssl_context()) as r:
                status = r.status
        except urllib.error.HTTPError as e:
            status = e.code
            retry_after = e.headers.get("Retry-After") if e.headers else None
        except (urllib.error.URLError, OSError) as e:
            return None, attempts, f"연결 실패: {e}"
        if status != 429:
            return status, attempts, note
        if attempts >= max_attempts:
            break
        try:
            delay = float(retry_after) if retry_after else wait
        except ValueError:
            delay = wait
        delay = max(0.0, min(delay, RETRY_WAIT_CAP))
        note = f"429 뒤 {delay:.0f}초 간격으로 재시도"
        time.sleep(delay)
    return status, attempts, note


# ------------------------------------------------------------------ 본체

def witness(a):
    started = now_iso()
    t0 = time.monotonic()
    deadline = t0 + a.timeout
    left = lambda: deadline - time.monotonic()
    rep = {"verdict": "UNKNOWN", "started_at": started, "ended_at": None,
           "clone_sha": None, "seed_sha": None, "checks": [], "api_smoke": [], "guards": [],
           "non_discriminating": [], "findings": [], "unknowns": [], "notes": []}

    prd = os.path.abspath(a.prd)
    repo = os.path.abspath(a.repo)
    acc_path = os.path.join(prd, "acceptance.json")
    acc = []
    if os.path.exists(acc_path):
        with open(acc_path, encoding="utf-8") as f:
            acc = json.load(f)
    else:
        rep["unknowns"].append("acceptance.json 없음")
    val_md = os.path.join(prd, "VALIDATION.md")
    ver_md = os.path.join(prd, "VERIFY.md")
    guards = [guard_path(x) for x in section_lines(val_md, GUARD_HEADINGS)]
    apis = parse_api(section_lines(ver_md, API_HEADINGS))
    gates = parse_ci(section_lines(ver_md, CI_HEADINGS))
    browser_only = {re.split(r"[\s:—(]", x, maxsplit=1)[0].strip("`") for x in section_lines(ver_md, BROWSER_HEADINGS)}
    diff_runs = parse_diff_runs(section_lines(ver_md, DIFF_HEADINGS))

    work_sha = git(["-C", repo, "rev-parse", f"{a.work}^{{commit}}"])
    seed_sha = git(["-C", repo, "rev-parse", f"{a.seed}^{{commit}}"])
    rep["clone_sha"], rep["seed_sha"] = work_sha, seed_sha

    tmp = tempfile.mkdtemp(prefix="goaljaby-witness-")
    try:
        clone = os.path.join(tmp, "work")
        clone_at(repo, work_sha, clone)
        env = isolated_env(os.path.join(tmp, "home"))
        # 0) 준비 단계(의존성 설치·미리 빌드된 바이너리 받기) — CI처럼 검사 전에 돌린다.
        setup = [re.sub(r"^`(.+)`$", r"\1", x).strip() for x in section_lines(ver_md, SETUP_HEADINGS)]
        setup_ok = True
        for cmd in setup:
            code, out = run_cmd(cmd, clone, env, left())
            rep["notes"].append(f"준비: `{cmd}` exit {code}")
            if code != 0:
                setup_ok = False
                rep["unknowns"].append(f"준비 명령 실패(`{cmd}`, exit {code}) — 이후 실패는 환경 탓일 수 있음: {out[-300:]}")
        listed = {c for _, c in gates}
        auto = [(n, c) for n, c in discover_ci_gates(clone) if c not in listed]
        if auto:
            gates = gates + auto
            rep["notes"].append(f"CI 워크플로에서 검사 명령 {len(auto)}개를 자동으로 더함: " + ", ".join(c for _, c in auto)[:400])

        # 1) 보호 산출물 해시(전)
        before = {}
        for g in guards:
            full = os.path.normpath(os.path.join(clone, g))
            if not full.startswith(clone + os.sep) and full != clone:
                rep["notes"].append(f"보호 산출물 {g}: 레포 밖 경로라 해시 대조에서 제외")
                continue
            before[g] = sha256_path(full)
            if before[g] is None:
                rep["notes"].append(f"보호 산출물 {g}: 실행 전에 없음")

        # 2) check_command + CI 게이트
        plan = [(str(x.get("id")), x.get("check_command", "")) for x in acc if x.get("check_command")]
        plan += [(f"CI:{n}", c) for n, c in gates]
        results = {}
        for cid, cmd in plan:
            if cid in browser_only:
                row = {"id": cid, "cmd": cmd, "exit": None, "status": "unknown",
                       "evidence": "브라우저가 필요한 항목이라 증인이 실행하지 않음(브라우저 실행 금지)"}
                rep["unknowns"].append(f"{cid}: 브라우저 필요 — 실행하지 않음")
            else:
                code, out = run_cmd(cmd, clone, env, left())
                status = classify_exit(code, out)
                row = {"id": cid, "cmd": cmd, "exit": code, "status": status, "evidence": out}
                if status == "fail":
                    rep["findings"].append({"severity": "critical", "claim": f"{cid} 검사가 실패함 (exit {code})",
                                            "evidence": out[-400:], "observed": True})
                elif status == "unknown":
                    why = "시간 초과" if code is None else f"실행 환경 문제로 보임(exit {code}, 도구·모듈 없음)"
                    rep["unknowns"].append(f"{cid}: {why} — 결과물 결함으로 판정하지 않음")
            results[cid] = row
            rep["checks"].append(row)

        # 3) 보호 산출물 해시(후)
        for g, b in before.items():
            aft = sha256_path(os.path.normpath(os.path.join(clone, g)))
            st = "kept" if aft == b else "changed"
            rep["guards"].append({"path": g, "before_sha256": b, "after_sha256": aft, "status": st})
            if st == "changed":
                rep["findings"].append({"severity": "critical",
                                        "claim": f"보호 산출물 {g}가 검사 실행 중에 바뀜(런타임 훼손)",
                                        "evidence": f"sha256 {b} -> {aft}", "observed": True})

        # 4) API 스모크
        for url in apis:
            u = urllib.parse.urlsplit(url)
            endpoint = urllib.parse.urlunsplit((u.scheme, u.netloc, u.path, "", ""))
            code, attempts, note = api_call(url, wait=a.retry_wait)
            if code is None:
                status = "unknown"
                rep["unknowns"].append(f"API {url}: {note}")
            elif code == 429:
                status = "unknown"
                rep["unknowns"].append(f"API {url}: {attempts}회 시도 뒤에도 429(속도 제한) — 원인 미확정")
            elif code >= 400:
                status = "fail"
                rep["findings"].append({"severity": "critical",
                                        "claim": f"API 실호출 실패 HTTP {code}: {url}",
                                        "evidence": f"GET {url} -> {code} (요청 파라미터 {u.query or '없음'})",
                                        "observed": True})
            else:
                status = "pass"
            row = {"endpoint": endpoint, "params": url, "http_status": code, "attempts": attempts, "status": status}
            if note:
                row["note"] = note
            rep["api_smoke"].append(row)

        # 5) seed 대비 변별력 (brownfield만)
        tracked = git(["-C", repo, "ls-tree", "-r", "--name-only", seed_sha]).splitlines()
        if not tracked:
            rep["notes"].append("greenfield: seed에 추적 파일이 없어 seed 대비 변별력 검사를 건너뜀")
        else:
            seed_dir = os.path.join(tmp, "seed")
            clone_at(repo, seed_sha, seed_dir)
            seed_env = isolated_env(os.path.join(tmp, "home-seed"))
            for cmd in setup:
                code, _ = run_cmd(cmd, seed_dir, seed_env, left())
                rep["notes"].append(f"준비(seed): `{cmd}` exit {code}")
            for cid, cmd in plan:
                r = results[cid]
                is_ci = cid.startswith("CI:")
                if r["status"] == "unknown" or (is_ci and r["status"] != "fail"):
                    continue
                code, out = run_cmd(cmd, seed_dir, seed_env, left())
                if code is None:
                    rep["notes"].append(f"{cid}: seed 재실행 시간 초과 — 변별력 미확정")
                    continue
                if r["status"] == "fail" and code != 0 and (is_ci or same_failure(r["evidence"], out)):
                    # 변경 전에도 같은 오류로 실패 — 결과물이 만든 결함이 아니라 기존 문제·환경 문제다.
                    r["status"] = "unknown"
                    r["evidence"] = (f"[seed {seed_sha[:12]}에서도 같은 오류로 실패 — 기존 문제/환경]\n" + r["evidence"])[-EVIDENCE_CHARS:]
                    rep["findings"] = [fd for fd in rep["findings"] if not fd["claim"].startswith(f"{cid} 검사가 실패함")]
                    rep["unknowns"].append(f"{cid}: 변경 전(seed)에도 같은 오류로 실패 — 기존 문제·환경으로 보고 판정 보류")
                    continue
                if not is_ci and r["status"] == "pass" and code == 0:
                    rep["non_discriminating"].append(cid)
                    rep["findings"].append({"severity": "minor",
                                            "claim": f"{cid} 검사는 seed(변경 전)에서도 통과해 결과물을 가려내지 못함",
                                            "evidence": f"seed {seed_sha[:12]} exit 0", "observed": True})
                elif r["status"] == "fail" and code == 0:
                    r["evidence"] = (f"[seed {seed_sha[:12]}에서는 exit 0 — 결과물이 만든 회귀]\n" + r["evidence"])[-EVIDENCE_CHARS:]
                    for fd in rep["findings"]:
                        if fd["claim"].startswith(f"{cid} 검사가 실패함"):
                            fd["claim"] += " — seed에서는 통과(회귀)"
            # 6) 차분 실행 — 같은 시나리오를 seed와 결과물에서 돌려 기존 기록이 보존되는지
            seed2_dir = None
            if diff_runs:
                # 노이즈 마스크: 준비가 끝난 seed를 복사해 같은 시나리오를 한 번 더 돌리고, 두 seed끼리도 다른 값은 비교에서 뺀다
                seed2_dir = os.path.join(tmp, "seed2")
                if subprocess.run(["cp", "-cR", seed_dir, seed2_dir], capture_output=True).returncode != 0:
                    shutil.copytree(seed_dir, seed2_dir, symlinks=True, dirs_exist_ok=True)
            for i, (cmd, pats) in enumerate(diff_runs, 1):
                outs = {}
                for side, cwd, e in (("seed", seed_dir, seed_env), ("seed2", seed2_dir, seed_env), ("work", clone, env)):
                    code, out = run_cmd(cmd, cwd, e, left())
                    outs[side] = (code, out)
                row = {"id": f"DIFF:{i}", "cmd": cmd, "paths": pats, "status": "pass", "compared": [], "changed": []}
                if outs["seed"][0] != 0 or outs["work"][0] != 0:
                    row["status"] = "unknown"
                    row["evidence"] = f"seed exit {outs['seed'][0]}, 결과물 exit {outs['work'][0]}: " + (outs["work"][1] or outs["seed"][1])[-300:]
                    rep["unknowns"].append(f"DIFF:{i}: 시나리오가 한쪽에서 실패해 차분 비교 못 함")
                else:
                    preserved = {rel for pat in pats for rel in _expand(seed_dir, pat)}
                    tops = {p.split("/")[0] for p in pats if p and not p.startswith("*")}
                    derived = set()
                    for top in tops:
                        for rel in _expand(clone, os.path.join(top, "**", "*")) + _expand(clone, top):
                            if rel not in preserved:
                                h = sha256_path(os.path.join(clone, rel))
                                if h:
                                    derived.add(h)
                    derived |= {"path:" + rel for top in tops
                                for rel in _expand(clone, os.path.join(top, "**", "*")) if rel not in preserved}
                    # 1차: 해시 값 변화는 빼고 비교해 정상 변경(키 추가 등)만 있는 보존 파일을 찾는다.
                    # 그 파일을 대상으로 적은 해시는 2차 비교에서 바뀌어도 된다(파일 내용이 정상적으로 늘어 해시가 바뀜)
                    for rel in preserved:
                        if compare_preserved(os.path.join(seed_dir, rel), os.path.join(clone, rel), seed_dir, clone,
                                             frozenset(), frozenset(derived | {"path:*"}))[0]:
                            derived.add("path:" + rel)
                    derived = frozenset(derived)
                    for pat in pats:
                        seed_files = _expand(seed_dir, pat)
                        if not seed_files:
                            rep["notes"].append(f"DIFF:{i}: seed 실행 뒤 `{pat}`에 맞는 파일 없음")
                        for rel in seed_files:
                            vol = frozenset()
                            s1, s2 = os.path.join(seed_dir, rel), os.path.join(seed2_dir, rel)
                            if os.path.exists(s2):
                                same_seed, _ = compare_preserved(s1, s2, seed_dir, seed2_dir)
                                if not same_seed:
                                    try:
                                        def _root_norm(v, r):
                                            return json.loads(_strip_root(json.dumps(v), r))
                                        vol = frozenset(_volatile_paths(_root_norm(_load_json_any(s1), seed_dir),
                                                                        _root_norm(_load_json_any(s2), seed2_dir)))
                                        row.setdefault("volatile", {})[rel] = sorted("/".join(map(str, v)) for v in vol)[:20]
                                    except ValueError:
                                        rep["notes"].append(f"DIFF:{i}: `{rel}`은 seed끼리도 달라 비교에서 뺌(실행마다 바뀌는 파일)")
                                        continue
                            ok, why = compare_preserved(s1, os.path.join(clone, rel), seed_dir, clone, vol, derived)
                            row["compared"].append(rel)
                            if not ok:
                                row["changed"].append({"path": rel, "why": why})
                    if row["changed"]:
                        row["status"] = "fail"
                        rep["findings"].append({"severity": "critical",
                                                "claim": f"DIFF:{i} 같은 입력으로 실행했는데 기존 기록이 바뀜(seed 대비): "
                                                         + ", ".join(c["path"] for c in row["changed"])[:300],
                                                "evidence": json.dumps(row["changed"], ensure_ascii=False)[:900],
                                                "observed": True})
                rep.setdefault("differential", []).append(row)
            shutil.rmtree(seed_dir, ignore_errors=True)
            if seed2_dir:
                shutil.rmtree(seed2_dir, ignore_errors=True)
    except Exception as e:  # 클론·git 실패 등 — 판정 불가
        rep["unknowns"].append(f"증인 실행 오류: {e}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    crit = any(f["severity"] == "critical" and f["observed"] for f in rep["findings"])
    if crit:
        rep["verdict"] = "REJECT"
    elif rep["unknowns"]:
        rep["verdict"] = "UNKNOWN"
    else:
        rep["verdict"] = "ACCEPT"
    rep["ended_at"] = now_iso()
    rep["duration_sec"] = round(time.monotonic() - t0, 1)
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description="골잡이 증인: 깨끗한 클론에서 실행으로 판정")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--seed", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--prd", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=float, default=600, help="전체 시간 상한(초, 기본 600 = 10분)")
    ap.add_argument("--retry-wait", type=float, default=RETRY_WAIT_DEFAULT, help="429 재시도 간격(초)")
    a = ap.parse_args(argv)
    rep = witness(a)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)
    print(f"{rep['verdict']} — checks {len(rep['checks'])}, api {len(rep['api_smoke'])}, "
          f"guards {len(rep['guards'])}, unknowns {len(rep['unknowns'])} → {a.out}")
    return {"ACCEPT": 0, "REJECT": 1}.get(rep["verdict"], 2)


if __name__ == "__main__":
    for _s in (sys.stdin, sys.stdout, sys.stderr):  # 윈도우의 파이프 기본 글자 방식(cp949·cp1252)은 ✓·—·이모지나 한글에서 멈춘다
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
