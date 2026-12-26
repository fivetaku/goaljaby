#!/usr/bin/env python3
"""골잡이 교차 일관성 점검 — PRD 완료 기준 ↔ VALIDATION 완료 기준 매핑 ↔ acceptance.json.

읽기 전용이다. 파일을 고치지 않는다.

사용: python3 check_consistency.py <PRD 디렉터리> [--json]
종료 코드: 0 = 일치, 1 = 불일치(누락·고아·중복·id 불일치), 2 = 입력 파일을 못 읽음.

id 규칙
- PRD 메인 파일: 체크박스 `- [ ]` 줄이 완료 기준이다. 줄에 `AC-xx` / `AC-xx.y` id가 있으면 그 id,
  없으면 VALIDATION 매핑 표 첫 칸 문장과 같은 행의 id(SC-1·H1 등), 그것도 없으면 순서대로 AC-01, AC-02 …
- VALIDATION.md: `## 완료 기준 매핑`(en `## Acceptance Criteria Mapping`) 표의 마지막 열이 id다.
- acceptance.json: 각 항목의 `id`.
- 사람 확인(H로 시작하는 id)은 acceptance.json에 없어도 된다.
"""
import json
import os
import re
import sys

GENERATED = {"VALIDATION.md", "RECOVERY.md", "PLAN.md", "PROGRESS.md", "goal-command.md",
             "VERIFY.md", "README.md", "CHANGELOG.md"}
MAP_HEADINGS = ("완료 기준 매핑", "Acceptance Criteria Mapping")
BOX = re.compile(r"^\s*[-*] \[[ xX]\]\s+(.*)$")
AC_ID = re.compile(r"\bAC-\d+(?:\.\d+)?\b")


def norm(s):
    s = re.sub(r"^\s*[A-Z]{1,3}-?\d+(?:\.\d+)?\s*[:.)-]\s*", "", s)
    return re.sub(r"[\W_]+", "", s.lower())


def same_text(a, b):
    a, b = norm(a), norm(b)
    if min(len(a), len(b)) < 8:  # 짧은 문장은 완전히 같을 때만
        return bool(a) and a == b
    n = min(len(a), len(b), 20)
    return a[:n] == b[:n]


def find_prd(d):
    best, best_n = None, 0
    for f in sorted(os.listdir(d)):
        if not f.endswith(".md") or f in GENERATED:
            continue
        with open(os.path.join(d, f), encoding="utf-8") as fh:
            n = sum(1 for line in fh if BOX.match(line))
        if n > best_n:
            best, best_n = f, n
    return best


def read_mapping(path):
    """(id, 첫 칸 문장) 목록."""
    rows, inside = [], False
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.rstrip("\n")
            m = re.match(r"^#{1,6}\s+(.*)$", s)
            if m:
                inside = any(m.group(1).strip().startswith(h) for h in MAP_HEADINGS)
                continue
            if not inside or not s.lstrip().startswith("|"):
                continue
            cells = [c.strip() for c in s.strip().strip("|").split("|")]
            if not cells or all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            last = cells[-1].strip("` ")
            if not last or re.search(r"acceptance\.json|^id$", last, re.I):
                continue  # 머리 행
            rows.append((last, cells[0]))
    return rows


def dups(ids):
    seen, out = set(), []
    for i in ids:
        if i in seen and i not in out:
            out.append(i)
        seen.add(i)
    return out


def check(d):
    errors = []
    prd_file = find_prd(d)
    val_path = os.path.join(d, "VALIDATION.md")
    acc_path = os.path.join(d, "acceptance.json")
    if not prd_file:
        errors.append("완료 기준 체크박스(- [ ])가 있는 PRD 파일을 찾지 못함")
    for p in (val_path, acc_path):
        if not os.path.exists(p):
            errors.append(f"{os.path.basename(p)} 없음")
    if errors:
        return {"ok": False, "errors": errors}

    val_rows = read_mapping(val_path)
    val_ids = [i for i, _ in val_rows]
    with open(acc_path, encoding="utf-8") as f:
        acc = json.load(f)
    acc_ids = [str(x.get("id")) for x in acc] if isinstance(acc, list) else []

    prd_ids, seq, used_rows = [], 0, set()
    with open(os.path.join(d, prd_file), encoding="utf-8") as f:
        for line in f:
            m = BOX.match(line)
            if not m:
                continue
            text = m.group(1)
            hit = AC_ID.search(text)
            if hit:
                prd_ids.append(hit.group(0))
                continue
            match = next((k for k, (i, t) in enumerate(val_rows)
                          if k not in used_rows and not AC_ID.fullmatch(i) and same_text(text, t)), None)
            if match is not None:
                used_rows.add(match)
                prd_ids.append(val_rows[match][0])
                continue
            seq += 1
            prd_ids.append(f"AC-{seq:02d}")

    P, V, A = set(prd_ids), set(val_ids), set(acc_ids)
    human = lambda i: i.startswith("H")
    rep = {
        "prd_file": prd_file,
        "counts": {"prd": len(prd_ids), "validation": len(val_ids), "acceptance": len(acc_ids)},
        "missing_in_acceptance": sorted(i for i in (P | V) - A if not human(i)),
        "missing_in_validation": sorted((P | A) - V),
        "orphan_ids": sorted(((V | A) - P)),
        "duplicate_ids": sorted(set(dups(prd_ids) + dups(val_ids) + dups(acc_ids))),
    }
    # id 불일치: 고아와 누락이 함께 있으면 같은 기준의 id가 서로 다르게 적혔을 가능성이 크다
    rep["id_mismatch_suspects"] = (
        [{"orphan": o, "missing": sorted(set(rep["missing_in_acceptance"]) | set(rep["missing_in_validation"]))}
         for o in rep["orphan_ids"]] if rep["orphan_ids"] and (rep["missing_in_acceptance"] or rep["missing_in_validation"]) else [])
    rep["ok"] = not (rep["missing_in_acceptance"] or rep["missing_in_validation"]
                     or rep["orphan_ids"] or rep["duplicate_ids"])
    return rep


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in argv
    args = [a for a in argv if a != "--json"]
    if len(args) != 1 or not os.path.isdir(args[0]):
        print("사용: check_consistency.py <PRD 디렉터리> [--json]", file=sys.stderr)
        return 2
    try:
        rep = check(args[0])
    except (OSError, ValueError) as e:
        rep = {"ok": False, "errors": [f"입력을 읽지 못함: {e}"]}
    if as_json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    elif rep.get("errors"):
        print("FAIL: " + "; ".join(rep["errors"]))
    else:
        c = rep["counts"]
        print(f"{'OK' if rep['ok'] else 'FAIL'}: PRD({rep['prd_file']}) {c['prd']} · VALIDATION {c['validation']} · acceptance {c['acceptance']}")
        for k in ("missing_in_acceptance", "missing_in_validation", "orphan_ids", "duplicate_ids"):
            if rep[k]:
                print(f"- {k}: {', '.join(rep[k])}")
    if rep.get("errors"):
        return 2
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    for _s in (sys.stdin, sys.stdout, sys.stderr):  # 윈도우의 파이프 기본 글자 방식(cp949·cp1252)은 ✓·—·이모지나 한글에서 멈춘다
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
