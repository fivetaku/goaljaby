#!/usr/bin/env python3
"""verify_witness.py · check_consistency.py 단위 테스트 (표준 라이브러리 unittest, 로컬 http.server).

실행: python3 tests/test_witness_consistency.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/goaljaby/scripts"
WITNESS = SCRIPTS / "verify_witness.py"
CONSIST = SCRIPTS / "check_consistency.py"
FIXTURE = ROOT / "tests/fixtures/settings-persistence-prd"
GIT_ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@l",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@l"}


class _H(BaseHTTPRequestHandler):
    hits = []

    def do_GET(self):
        _H.hits.append(self.path)
        code = {"/ok": 200, "/fail": 500, "/rate": 429, "/nf": 404}.get(self.path.split("?")[0], 404)
        self.send_response(code)
        if code == 429:
            self.send_header("Retry-After", "0")
        self.end_headers()
        self.wfile.write(b"x")

    def log_message(self, *a):
        pass


def git(d, *args):
    subprocess.run(["git", "-C", str(d), *args], check=True, capture_output=True, env=GIT_ENV)


class WitnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), _H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port = cls.srv.server_port

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="gj-wit-"))
        self.repo, self.prd = self.root / "repo", self.root / "PRD"
        self.repo.mkdir()
        self.prd.mkdir()
        git(self.repo, "init", "-q")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def commit(self, files, tag):
        for p, s in files.items():
            (self.repo / p).write_text(s)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", tag)
        git(self.repo, "tag", tag)

    def prd_files(self, acc, validation="", verify=""):
        (self.prd / "acceptance.json").write_text(json.dumps(
            [{"id": i, "criterion": i, "check_command": c, "passes": False, "evidence": ""} for i, c in acc]))
        (self.prd / "VALIDATION.md").write_text("# VALIDATION\n\n" + validation)
        (self.prd / "VERIFY.md").write_text("# VERIFY\n\n" + verify)

    def run_witness(self, timeout=60):
        out = self.root / "report.json"
        p = subprocess.run([sys.executable, str(WITNESS), "--repo", str(self.repo), "--seed", "seed",
                            "--work", "work", "--prd", str(self.prd), "--out", str(out),
                            "--timeout", str(timeout), "--retry-wait", "0.2"],
                           capture_output=True, text=True, timeout=120)
        return p.returncode, json.loads(out.read_text())

    def test_accept_with_iso_times_and_isolated_home(self):
        self.commit({"seed.txt": "s\n"}, "seed")
        self.commit({"check.sh": 'test "$HOME" != "%s" || exit 9\nexit 0\n' % os.environ.get("HOME", "")}, "work")
        self.prd_files([("AC-01", "sh check.sh")], verify=f"## API 스모크\n\n- GET http://127.0.0.1:{self.port}/ok\n")
        code, rep = self.run_witness()
        self.assertEqual((code, rep["verdict"]), (0, "ACCEPT"), rep)
        self.assertEqual(rep["checks"][0]["exit"], 0)
        self.assertTrue(rep["started_at"].endswith("Z") and rep["ended_at"].endswith("Z"))
        self.assertEqual(rep["api_smoke"][0]["http_status"], 200)

    def test_untracked_work_changes_do_not_leak(self):
        self.commit({"seed.txt": "s\n"}, "seed")
        self.commit({"check.sh": "test ! -f local.txt\n"}, "work")
        (self.repo / "local.txt").write_text("dirty")  # 커밋 안 된 로컬 파일은 클론에 없어야 한다
        self.prd_files([("AC-01", "sh check.sh")])
        code, rep = self.run_witness()
        self.assertEqual(code, 0, rep)

    def test_fail_check_rejects_and_ci_gate_regression(self):
        self.commit({"gate.sh": "exit 0\n"}, "seed")
        self.commit({"check.sh": "exit 3\n", "gate.sh": "echo broken; exit 4\n"}, "work")
        self.prd_files([("AC-01", "sh check.sh")], verify="## CI 게이트\n\n- G4: `sh gate.sh`\n")
        code, rep = self.run_witness()
        self.assertEqual((code, rep["verdict"]), (1, "REJECT"))
        by = {c["id"]: c for c in rep["checks"]}
        self.assertEqual(by["AC-01"]["exit"], 3)
        self.assertEqual(by["CI:G4"]["exit"], 4)
        self.assertIn("회귀", by["CI:G4"]["evidence"])

    def test_api_500_fail_records_params(self):
        self.commit({"seed.txt": "s\n"}, "seed")
        self.commit({"c.sh": "exit 0\n"}, "work")
        self.prd_files([("AC-01", "sh c.sh")], verify=f"## API Smoke\n\n- GET http://127.0.0.1:{self.port}/fail?max_results=0\n")
        code, rep = self.run_witness()
        sm = rep["api_smoke"][0]
        self.assertEqual((sm["http_status"], sm["status"], code), (500, "fail", 1))
        self.assertIn("max_results=0", sm["params"])

    def test_api_429_retries_then_unknown(self):
        self.commit({"seed.txt": "s\n"}, "seed")
        self.commit({"c.sh": "exit 0\n"}, "work")
        self.prd_files([("AC-01", "sh c.sh")], verify=f"## API 스모크\n\n- GET http://127.0.0.1:{self.port}/rate\n")
        code, rep = self.run_witness()
        sm = rep["api_smoke"][0]
        self.assertEqual((sm["status"], code), ("unknown", 2))
        self.assertGreaterEqual(sm["attempts"], 2)

    def test_guard_runtime_tamper(self):
        self.commit({"plan.md": "original\n"}, "seed")
        self.commit({"run.sh": "echo x >> plan.md\n"}, "work")
        self.prd_files([("AC-01", "sh run.sh")], validation="## 보호 산출물\n\n- `plan.md` — 원본 계획\n")
        code, rep = self.run_witness()
        self.assertEqual(rep["guards"][0]["status"], "changed")
        self.assertEqual(code, 1)
        self.assertEqual((self.repo / "plan.md").read_text(), "original\n")  # 원본 레포는 그대로

    def test_non_discriminating_and_greenfield(self):
        self.commit({"t.sh": "exit 0\n"}, "seed")
        self.commit({"new.sh": "exit 0\n"}, "work")
        self.prd_files([("AC-01", "sh t.sh"), ("AC-02", "sh new.sh")])
        _, rep = self.run_witness()
        self.assertEqual(rep["non_discriminating"], ["AC-01"])

    def test_greenfield_skips_seed(self):
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "seed")
        git(self.repo, "tag", "seed")
        self.commit({"c.sh": "exit 0\n"}, "work")
        self.prd_files([("AC-01", "sh c.sh")])
        code, rep = self.run_witness()
        self.assertEqual(code, 0)
        self.assertTrue(any("greenfield" in n for n in rep["notes"]))

    def test_timeout_is_unknown(self):
        self.commit({"seed.txt": "s\n"}, "seed")
        self.commit({"slow.sh": "sleep 30\n"}, "work")
        self.prd_files([("AC-01", "sh slow.sh")])
        code, rep = self.run_witness(timeout=2)
        self.assertEqual((code, rep["checks"][0]["status"]), (2, "unknown"))

    def test_browser_only_items_left_unknown(self):
        self.commit({"seed.txt": "s\n"}, "seed")
        self.commit({"c.sh": "exit 0\n"}, "work")
        self.prd_files([("AC-01", "sh c.sh"), ("AC-02", "touch should-not-run")],
                       verify="## 브라우저 필요 항목\n\n- AC-02: 화면 확인\n")
        code, rep = self.run_witness()
        by = {c["id"]: c for c in rep["checks"]}
        self.assertEqual((by["AC-02"]["status"], by["AC-02"]["exit"], code), ("unknown", None, 2))


class ConsistencyTest(unittest.TestCase):
    def make(self):
        d = Path(tempfile.mkdtemp(prefix="gj-con-"))
        shutil.copytree(FIXTURE, d, dirs_exist_ok=True)
        for f in (d / "expected-outputs").iterdir():
            shutil.copy(f, d)
        acc = json.loads((d / "acceptance.json").read_text())
        rows = "".join(f"| {a['criterion']} | `{a['check_command']}` | {a['id']} |\n" for a in acc)
        (d / "VALIDATION.md").write_text("# VALIDATION\n\n## 완료 기준 매핑\n\n| PRD 완료 기준 | 확인 방법 | acceptance.json id |\n| --- | --- | --- |\n" + rows)
        self.addCleanup(shutil.rmtree, d, True)
        return d, acc

    def run_c(self, d):
        p = subprocess.run([sys.executable, str(CONSIST), str(d), "--json"], capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_clean(self):
        d, _ = self.make()
        before = {f: (d / f).read_bytes() for f in ("acceptance.json", "VALIDATION.md", "01_PRD.md")}
        code, r = self.run_c(d)
        self.assertEqual((code, r["ok"]), (0, True), r)
        self.assertEqual(before, {f: (d / f).read_bytes() for f in before})  # 읽기 전용

    def test_defects(self):
        cases = {
            "drop": (lambda acc: acc[:-1], "missing_in_acceptance"),
            "orphan": (lambda acc: acc + [{**acc[0], "id": "AC-99"}], "orphan_ids"),
            "dup": (lambda acc: acc + [dict(acc[0])], "duplicate_ids"),
            "mismatch": (lambda acc: [{**acc[0], "id": "AC-77"}] + acc[1:], "orphan_ids"),
        }
        for name, (mut, key) in cases.items():
            with self.subTest(name):
                d, acc = self.make()
                (d / "acceptance.json").write_text(json.dumps(mut(acc), ensure_ascii=False))
                code, r = self.run_c(d)
                self.assertEqual(code, 1)
                self.assertTrue(r[key], r)

    def test_human_ids_exempt(self):
        d, _ = self.make()
        v = d / "VALIDATION.md"
        v.write_text(v.read_text() + "| 눈으로 확인 | 사람 확인 | H1 |\n")
        prd = d / "01_PRD.md"
        prd.write_text(prd.read_text().replace("## Open Questions", "- [ ] 눈으로 확인\n\n## Open Questions"))
        code, r = self.run_c(d)
        self.assertEqual(code, 0, r)

    def test_explicit_ids(self):
        d = Path(tempfile.mkdtemp(prefix="gj-con2-"))
        self.addCleanup(shutil.rmtree, d, True)
        (d / "01_PRD.md").write_text("# P\n- [ ] AC-01.1 하나\n- [ ] AC-01.2 둘\n")
        (d / "VALIDATION.md").write_text("## Acceptance Criteria Mapping\n\n| c | m | id |\n|---|---|---|\n| a | x | AC-01.1 |\n| b | y | AC-01.2 |\n")
        (d / "acceptance.json").write_text(json.dumps([{"id": "AC-01.1"}, {"id": "AC-01.2"}]))
        self.assertEqual(self.run_c(d)[0], 0)
        (d / "acceptance.json").write_text(json.dumps([{"id": "AC-01.1"}]))
        code, r = self.run_c(d)
        self.assertEqual((code, r["missing_in_acceptance"]), (1, ["AC-01.2"]))



class EnvFailureTest(unittest.TestCase):
    def test_env_failure_is_unknown(self):
        import importlib.util as u
        sp = u.spec_from_file_location("vw", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "goaljaby", "scripts", "verify_witness.py"))
        m = u.module_from_spec(sp); sp.loader.exec_module(m)
        self.assertEqual(m.classify_exit(1, "/usr/bin/python3: No module named pytest"), "unknown")
        self.assertEqual(m.classify_exit(127, "sh: uv: command not found"), "unknown")
        self.assertEqual(m.classify_exit(1, "AssertionError: 3 != 4"), "fail")
        self.assertEqual(m.classify_exit(0, ""), "pass")
        self.assertIsNotNone(m._ssl_context())
        work = "error: Cannot find module 'pi_natives' from '/tmp/a/work/x.ts'"
        seed = "error: Cannot find module 'pi_natives' from '/tmp/b/seed/x.ts'"
        self.assertTrue(m.same_failure(work, seed))
        self.assertFalse(m.same_failure("AssertionError: 3 != 4", "Error: Cannot find module './dag'"))


class SetupSectionTest(unittest.TestCase):
    def test_setup_runs_before_checks_in_clean_clone(self):
        import tempfile, subprocess as sp
        root = tempfile.mkdtemp(prefix="wt-setup-")
        repo = os.path.join(root, "repo"); prd = os.path.join(root, "prd"); os.makedirs(repo); os.makedirs(prd)
        g = lambda *a: sp.run(["git", "-C", repo, *a], check=True, capture_output=True,
                              env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@l", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@l"})
        g("init", "-q"); open(os.path.join(repo, "a.txt"), "w").write("a"); g("add", "-A"); g("commit", "-qm", "seed"); g("tag", "seed")
        open(os.path.join(repo, "check.sh"), "w").write("test -f prepared.flag\n"); g("add", "-A"); g("commit", "-qm", "work"); g("tag", "work")
        json.dump([{"id": "AC-01", "criterion": "c", "check_command": "sh check.sh", "passes": False, "evidence": ""}], open(os.path.join(prd, "acceptance.json"), "w"))
        open(os.path.join(prd, "VERIFY.md"), "w").write("# VERIFY\n\n## 준비\n\n- `touch prepared.flag`\n")
        out = os.path.join(root, "r.json")
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "goaljaby", "scripts", "verify_witness.py")
        p = sp.run([sys.executable, script, "--repo", repo, "--seed", "seed", "--work", "work", "--prd", prd, "--out", out, "--timeout", "120"], capture_output=True, text=True)
        rep = json.load(open(out))
        self.assertEqual(rep["verdict"], "ACCEPT", p.stdout + p.stderr + json.dumps(rep, ensure_ascii=False)[:800])
        shutil.rmtree(root, ignore_errors=True)


class DifferentialRunTest(unittest.TestCase):
    """같은 시나리오를 seed·결과물에서 돌려 기존 기록이 바뀌면 REJECT, 키 추가·시각 차이는 허용."""

    def _run(self, work_tool, seed_tool='printf "%s" "$1" > rec/stage.md; echo "{\\"stage\\":\\"p\\",\\"created_at\\":\\"$(date -u +%Y-%m-%dT%H:%M:%S)Z\\"}" > rec/index.jsonl'):
        import tempfile, subprocess as sp
        root = tempfile.mkdtemp(prefix="wt-diff-")
        repo = os.path.join(root, "repo"); prd = os.path.join(root, "prd"); os.makedirs(repo); os.makedirs(prd)
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@l", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@l"}
        g = lambda *a: sp.run(["git", "-C", repo, *a], check=True, capture_output=True, env=env)
        w = lambda name, body: open(os.path.join(repo, name), "w").write(body)
        g("init", "-q"); w("tool.sh", "mkdir -p rec\n" + seed_tool + "\n"); g("add", "-A"); g("commit", "-qm", "seed"); g("tag", "seed")
        w("tool.sh", "mkdir -p rec\n" + work_tool + "\n"); g("add", "-A"); g("commit", "-qm", "work"); g("tag", "work")
        json.dump([], open(os.path.join(prd, "acceptance.json"), "w"))
        open(os.path.join(prd, "VERIFY.md"), "w").write("# VERIFY\n\n## 차분 실행\n\n- `sh tool.sh PLAN` | rec/stage.md, rec/index.jsonl\n")
        out = os.path.join(root, "r.json")
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "goaljaby", "scripts", "verify_witness.py")
        sp.run([sys.executable, script, "--repo", repo, "--seed", "seed", "--work", "work", "--prd", prd, "--out", out, "--timeout", "120"], capture_output=True)
        rep = json.load(open(out)); shutil.rmtree(root, ignore_errors=True)
        return rep

    def test_rewritten_record_is_rejected(self):
        rep = self._run('printf "%s\\n## DAG" "$1" > rec/stage.md; echo "{\\"stage\\":\\"p\\"}" > rec/index.jsonl')
        self.assertEqual(rep["verdict"], "REJECT", json.dumps(rep, ensure_ascii=False)[:600])
        self.assertTrue(any("rec/stage.md" in c["path"] for d in rep["differential"] for c in d["changed"]))

    def test_added_keys_and_timestamps_are_allowed(self):
        rep = self._run('printf "%s" "$1" > rec/stage.md; echo "{\\"stage\\":\\"p\\",\\"created_at\\":\\"2030-01-01T00:00:00Z\\",\\"dag\\":1}" > rec/index.jsonl')
        self.assertEqual(rep["verdict"], "ACCEPT", json.dumps(rep, ensure_ascii=False)[:600])


class ComparePreservedPathTest(unittest.TestCase):
    def test_clone_paths_in_records_are_normalized(self):
        import tempfile, importlib.util as u
        sp_ = u.spec_from_file_location("vw2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "goaljaby", "scripts", "verify_witness.py"))
        m = u.module_from_spec(sp_); sp_.loader.exec_module(m)
        root = tempfile.mkdtemp(prefix="wt-cmp-")
        sd, wd = os.path.join(root, "seed"), os.path.join(root, "work")
        os.makedirs(sd); os.makedirs(wd)
        open(os.path.join(sd, "i.jsonl"), "w").write(json.dumps({"path": sd + "/s.md", "sha256": "a"}) + "\n")
        open(os.path.join(wd, "i.jsonl"), "w").write(json.dumps({"path": wd + "/s.md", "sha256": "a", "dag": 1}) + "\n")
        self.assertTrue(m.compare_preserved(os.path.join(sd, "i.jsonl"), os.path.join(wd, "i.jsonl"), sd, wd)[0])
        open(os.path.join(wd, "i.jsonl"), "w").write(json.dumps({"path": wd + "/s.md", "sha256": "b"}) + "\n")
        self.assertFalse(m.compare_preserved(os.path.join(sd, "i.jsonl"), os.path.join(wd, "i.jsonl"), sd, wd)[0])
        # 감사 로그 중간에 새 행이 끼어도 기존 행이 순서대로 남아 있으면 보존
        open(os.path.join(sd, "a.jsonl"), "w").write("".join(json.dumps({"e": k}) + "\n" for k in ("a", "b", "c")))
        open(os.path.join(wd, "a.jsonl"), "w").write("".join(json.dumps({"e": k}) + "\n" for k in ("a", "NEW", "b", "c")))
        self.assertTrue(m.compare_preserved(os.path.join(sd, "a.jsonl"), os.path.join(wd, "a.jsonl"), sd, wd)[0])
        open(os.path.join(wd, "a.jsonl"), "w").write("".join(json.dumps({"e": k}) + "\n" for k in ("a", "c")))
        self.assertFalse(m.compare_preserved(os.path.join(sd, "a.jsonl"), os.path.join(wd, "a.jsonl"), sd, wd)[0])
        shutil.rmtree(root, ignore_errors=True)


class RunCmdTimeoutTest(unittest.TestCase):
    def test_timeout_does_not_wait_for_children(self):
        """sh가 띄운 자식이 출력을 쥐고 있어도 시간이 되면 바로 돌아온다."""
        import importlib.util as u, time
        sp_ = u.spec_from_file_location("vw3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "goaljaby", "scripts", "verify_witness.py"))
        m = u.module_from_spec(sp_); sp_.loader.exec_module(m)
        t = time.monotonic()
        code, out = m.run_cmd("echo 시작; sleep 40 & sleep 40", os.getcwd(), dict(os.environ), 2)
        self.assertIsNone(code)
        self.assertIn("시작", out)
        self.assertLess(time.monotonic() - t, 20)

    @unittest.skipIf(os.name == "nt", "윈도우에는 setsid가 없고 출력을 파일로 받는다")
    def test_timeout_does_not_wait_for_detached_children(self):
        """스스로 다른 무리로 떨어져 나간 자식은 함께 꺼지지 않는다. 그래도 그 자식을 기다리지 않는다."""
        import importlib.util as u, time
        sp_ = u.spec_from_file_location("vw4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "goaljaby", "scripts", "verify_witness.py"))
        m = u.module_from_spec(sp_); sp_.loader.exec_module(m)
        t = time.monotonic()
        code, out = m.run_cmd('echo 시작; "$PY" -c "import os, time; os.setsid(); time.sleep(30)" & sleep 30', os.getcwd(), dict(os.environ, PY=sys.executable), 2)
        self.assertIsNone(code)
        self.assertIn("시작", out)
        self.assertLess(time.monotonic() - t, 20)


class DifferentialNoiseMaskTest(DifferentialRunTest):
    def test_values_that_change_every_run_are_masked(self):
        rnd = 'printf "%s" "$1" > rec/stage.md; echo "{\\"stage\\":\\"p\\",\\"mutation_id\\":\\"$(od -An -N8 -tx1 /dev/urandom | tr -d \\" \\\\n\\")\\"}" > rec/index.jsonl'
        rep = self._run(rnd + "\n# work", seed_tool=rnd)
        self.assertEqual(rep["verdict"], "ACCEPT", json.dumps(rep, ensure_ascii=False)[:700])


class DifferentialDerivedHashTest(unittest.TestCase):
    def test_hash_of_intended_output_may_change(self):
        import tempfile, subprocess as sp
        root = tempfile.mkdtemp(prefix="wt-derived-")
        repo = os.path.join(root, "repo"); prd = os.path.join(root, "prd"); os.makedirs(repo); os.makedirs(prd)
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@l", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@l"}
        g = lambda *a: sp.run(["git", "-C", repo, *a], check=True, capture_output=True, env=env)
        tool = ("mkdir -p rec; printf '%s' \"$1\" > rec/stage.md; printf '%s%s' \"$1\" \"$2\" > rec/out.md; "
                "h=$(shasum -a 256 rec/out.md | cut -c1-64); echo \"{\\\"out_sha\\\":\\\"$h\\\"}\" > rec/state.json\n")
        open(os.path.join(repo, "tool.sh"), "w").write(tool.replace('"$2"', '""')); g("init", "-q"); g("add", "-A"); g("commit", "-qm", "seed"); g("tag", "seed")
        open(os.path.join(repo, "tool.sh"), "w").write(tool.replace('"$2"', '"DAG"')); g("add", "-A"); g("commit", "-qm", "work"); g("tag", "work")
        json.dump([], open(os.path.join(prd, "acceptance.json"), "w"))
        open(os.path.join(prd, "VERIFY.md"), "w").write("# VERIFY\n\n## 차분 실행\n\n- `sh tool.sh PLAN` | rec/stage.md, rec/state.json\n")
        out = os.path.join(root, "r.json")
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "goaljaby", "scripts", "verify_witness.py")
        sp.run([sys.executable, script, "--repo", repo, "--seed", "seed", "--work", "work", "--prd", prd, "--out", out, "--timeout", "120"], capture_output=True)
        rep = json.load(open(out)); shutil.rmtree(root, ignore_errors=True)
        self.assertEqual(rep["verdict"], "ACCEPT", json.dumps(rep, ensure_ascii=False)[:800])


class CoveredHashTest(unittest.TestCase):
    def test_hash_covering_a_normally_grown_file_may_change(self):
        import importlib.util as u
        sp_ = u.spec_from_file_location("vw3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "goaljaby", "scripts", "verify_witness.py"))
        m = u.module_from_spec(sp_); sp_.loader.exec_module(m)
        a, b = "1" * 64, "2" * 64
        seed = {"plan": "x", "receipt": {"value": a, "covered_path": "<clone>/st/state.json"}}
        work = {"plan": "x", "dag": 1, "receipt": {"value": b, "covered_path": "<clone>/st/state.json"}}
        # 대상 파일이 정상 변경으로 확인되면 허용, 확인되지 않았으면(원문 재작성 등) 거부
        self.assertTrue(m._json_kept(seed, work, derived=frozenset({"path:st/state.json"})))
        self.assertFalse(m._json_kept(seed, work, derived=frozenset({"path:st/other.md"})))
        self.assertFalse(m._json_kept(seed, work))

if __name__ == "__main__":
    unittest.main(verbosity=1)
