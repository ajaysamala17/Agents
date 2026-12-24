#!/usr/bin/env python3
"""
tcg_tools.py - deterministic helpers for the /generate-test-cases pipeline.
Standard library only (Python 3.8+). Works on Windows, macOS, Linux.

Commands
  init     <session_dir> [--output <dir>]
           Create the session folder. Move any previous run's tcg-* files (and existing
           TestCases.md / TestCaseDashboard.html in --output) into
           <session_dir>/previous-run-<timestamp>/ so nothing is deleted.

  check    <session_dir> [--attempts A=1,B=1,C=1,D=1,E=1]
           Parse tcg-inventory.md and the three generator files, run coverage checks A-E
           and per-test quality checks, write <session_dir>/tcg-metrics.json, print a summary.
           Exit code 0 = all checks pass, 1 = gaps remain, 2 = fatal (inventory missing/unparseable).

  assemble <session_dir> <output_md>
           Build TestCases.md from the inventory and generator files. Test-case blocks are
           copied verbatim. Requires tcg-metrics.json (run check first).

  verify   <session_dir> <output_md> <output_html>
           Check F (report integrity). Writes <session_dir>/tcg-checkf.json.
           Exit code 0 = pass, 1 = fail.
"""
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

GEN_FILES = {
    "positive": ("tcg-positive.md", {"Positive"}),
    "negative": ("tcg-negative.md", {"Negative"}),
    "boundary-edge": ("tcg-boundary-edge.md", {"Boundary", "Edge"}),
}
ROUTE = {
    "positive": "tcg-positive-tests",
    "negative": "tcg-negative-error-tests",
    "boundary-edge": "tcg-boundary-edge-tests",
}
TYPE_CODE = {"Positive": "P", "Negative": "N", "Boundary": "B", "Edge": "E"}
TYPE_ORDER = ["Positive", "Negative", "Boundary", "Edge"]
PRIORITIES = ["High", "Medium", "Low"]
REQUIRED_SECTIONS = ["Title", "Type", "Priority", "Description", "Preconditions", "Inputs",
                     "Test Steps", "Expected Results", "Acceptance Criteria Covered",
                     "Error Scenarios Covered"]
ID_RE = re.compile(r"\[((?:AC|IN|OUT|ERR)-[^\]\s]+)\]")
TC_RE = re.compile(r"^TC_(.+)_([PNBE])(\d{2,})$")
PLACEHOLDER_RE = re.compile(
    r"\b(valid (data|value|input|values|inputs)|invalid (data|value)|some (value|data)|"
    r"appropriate value|any value|TBD|TODO|xxx)\b|<[^<>\n]{2,40}>", re.I)
VAGUE_RE = re.compile(
    r"^\s*-?\s*(\[[^\]]+\]\s*)?(the )?(system|application|it|operation|process|response)\s+"
    r"(works|is correct|behaves correctly|works as expected|succeeds|is successful|fails)\.?\s*$"
    r"|^\s*-?\s*(\[[^\]]+\]\s*)?(as expected|works as expected|correct result)\.?\s*$", re.I)


def read(p):
    return Path(p).read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def strip_comments(t):
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)


def pct(covered, total):
    return None if total == 0 else round(covered * 100.0 / total, 1)


# --------------------------------------------------------------------------- init
def cmd_init(args):
    session = Path(args[0]).resolve()
    out = None
    if "--output" in args:
        out = Path(args[args.index("--output") + 1]).resolve()
    session.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    archive = session / f"previous-run-{stamp}"
    moved = []
    for f in sorted(session.glob("tcg-*")):
        if f.is_file():
            archive.mkdir(exist_ok=True)
            shutil.move(str(f), str(archive / f.name))
            moved.append(f.name)
    conv = session / "converted"
    if conv.is_dir():
        archive.mkdir(exist_ok=True)
        shutil.move(str(conv), str(archive / "converted"))
        moved.append("converted/")
    if out:
        for name in ("TestCases.md", "TestCaseDashboard.html"):
            f = out / name
            if f.is_file():
                archive.mkdir(exist_ok=True)
                shutil.copy2(str(f), str(archive / name))
                moved.append(f"{name} (copied from output path)")
    print(json.dumps({"session_dir": str(session), "archived_to": str(archive) if moved else None,
                      "archived": moved}, indent=2))
    return 0


# --------------------------------------------------------------------------- parsing
def parse_inventory(path):
    text = strip_comments(read(path))
    stories, order = {}, []
    parts = re.split(r"(?m)^## User Story:\s*", text)
    for part in parts[1:]:
        lines = part.split("\n")
        sid = lines[0].strip().split()[0] if lines[0].strip() else ""
        if not sid:
            continue
        body = "\n".join(lines[1:])

        def field(label):
            m = re.search(r"(?m)^\*\*" + re.escape(label) + r":\*\*\s*(.*)$", body)
            return m.group(1).strip() if m else ""

        desc = ""
        m = re.search(r"(?ms)^### Story Description\s*\n(.*?)(?=^### |\Z)", body)
        if m:
            desc = m.group(1).strip()
        items = {"AC": [], "IN": [], "OUT": [], "ERR": []}
        for line in body.split("\n"):
            m = re.match(r"^\s*-\s*\[((AC|IN|OUT|ERR)-[^\]\s]+)\]\s*(.*)$", line)
            if m:
                iid, kind, rest = m.group(1), m.group(2), m.group(3).strip()
                entry = {"id": iid, "text": rest}
                if kind == "AC":
                    km = re.match(r"^\((success|error)\)\s*(.*)$", rest, re.I)
                    entry["kind"] = km.group(1).lower() if km else "success"
                    entry["text"] = km.group(2) if km else rest
                items[kind].append(entry)
        stories[sid] = {
            "id": sid, "epic": field("Epic"), "actor": field("Actor"), "module": field("Module"),
            "brd": field("BRD Reference"), "story_type": field("Story Type"), "description": desc,
            "AC": items["AC"], "IN": items["IN"], "OUT": items["OUT"], "ERR": items["ERR"],
        }
        order.append(sid)
    return stories, order


def section_text(block, label):
    m = re.search(r"(?ms)^\*\*" + re.escape(label) + r":\*\*[ \t]*(.*?)(?=^\*\*[A-Z][^*\n]*:\*\*|\Z)", block)
    return m.group(1).strip() if m else None


def parse_tests(path, file_key):
    text = strip_comments(read(path))
    tests = []
    chunks = re.split(r"(?m)^(?=### Test Case ID:)", text)
    for ch in chunks:
        if not ch.startswith("### Test Case ID:"):
            continue
        ch = re.split(r"(?m)^## ", ch)[0]               # stop at next story heading
        ch = re.sub(r"(?s)\n-{3,}\s*$", "", ch.rstrip()) + "\n"
        first = ch.split("\n", 1)[0]
        tcid = first.replace("### Test Case ID:", "").strip()
        sections = {lab: section_text(ch, lab) for lab in REQUIRED_SECTIONS}
        ttype = (sections["Type"] or "").strip().split("\n")[0].strip()
        prio = (sections["Priority"] or "").strip().split("\n")[0].strip()
        m = TC_RE.match(tcid)
        tests.append({
            "id": tcid, "file": file_key, "block": ch.rstrip() + "\n",
            "story": m.group(1) if m else None, "code": m.group(2) if m else None,
            "seq": int(m.group(3)) if m else None,
            "type": ttype, "priority": prio, "title": (sections["Title"] or "").split("\n")[0].strip(),
            "sections": sections,
            "ids_all": set(ID_RE.findall(ch)),
            "ids_inputs": set(ID_RE.findall((sections["Inputs"] or "") + "\n" + (sections["Test Steps"] or ""))),
            "ids_expected": set(ID_RE.findall(sections["Expected Results"] or "")),
            "ids_ac": set(ID_RE.findall(sections["Acceptance Criteria Covered"] or "")),
            "ids_err": set(ID_RE.findall(sections["Error Scenarios Covered"] or "")),
        })
    return tests


# --------------------------------------------------------------------------- check
def cmd_check(args):
    session = Path(args[0]).resolve()
    attempts = {}
    if "--attempts" in args:
        for kv in args[args.index("--attempts") + 1].split(","):
            if "=" in kv:
                k, v = kv.split("=", 1)
                attempts[k.strip().upper()] = int(v)
    inv_path = session / "tcg-inventory.md"
    if not inv_path.is_file():
        print(json.dumps({"fatal": f"inventory not found: {inv_path}"}))
        return 2
    stories, order = parse_inventory(inv_path)
    if not stories:
        print(json.dumps({"fatal": "inventory has no '## User Story: <ID>' sections"}))
        return 2

    tests, missing_files, warnings = [], [], []
    for key, (fname, _) in GEN_FILES.items():
        p = session / fname
        if p.is_file():
            tests.extend(parse_tests(p, key))
        else:
            missing_files.append(fname)

    inv_ids = {}
    for s in stories.values():
        for kind in ("AC", "IN", "OUT", "ERR"):
            for it in s[kind]:
                inv_ids[it["id"]] = (s["id"], kind, it)

    # ---- per-test quality checks
    seen = {}
    q = {"traceable": 0, "concrete": 0, "structured": 0}
    for t in tests:
        w = []
        if t["id"] in seen:
            w.append(("duplicate_id", f"Test ID also used in {seen[t['id']]}"))
        seen.setdefault(t["id"], t["file"])
        if t["story"] is None:
            w.append(("bad_id_format", "Test ID does not match TC_<US-ID>_<P|N|B|E><NN>"))
        elif t["story"] not in stories:
            w.append(("unknown_story", f"{t['story']} is not in the inventory"))
        allowed = GEN_FILES[t["file"]][1]
        if t["type"] not in TYPE_CODE:
            w.append(("invalid_type", f"Type '{t['type']}' is not exactly one of Positive/Negative/Boundary/Edge"))
        else:
            if t["type"] not in allowed:
                w.append(("cross_type", f"Type {t['type']} found in {GEN_FILES[t['file']][0]}"))
            if t["code"] and TYPE_CODE[t["type"]] != t["code"]:
                w.append(("code_mismatch", f"ID code {t['code']} does not match Type {t['type']}"))
        if t["priority"] not in PRIORITIES:
            w.append(("invalid_priority", f"Priority '{t['priority']}' is not High/Medium/Low"))
        missing = [s for s in REQUIRED_SECTIONS if t["sections"][s] is None]
        if missing:
            w.append(("missing_sections", "Missing: " + ", ".join(missing)))
        unknown = sorted(i for i in t["ids_all"] if i not in inv_ids)
        if unknown:
            w.append(("fabricated_ids", "IDs not in inventory: " + ", ".join(unknown)))
        foreign = sorted(i for i in t["ids_all"] if i in inv_ids and inv_ids[i][0] != t["story"])
        if foreign:
            w.append(("foreign_ids", "IDs belong to another story: " + ", ".join(foreign)))
        valid_ids = [i for i in t["ids_all"] if i in inv_ids]
        if not valid_ids:
            w.append(("untraceable", "No AC/ERR/IN/OUT ID from the inventory"))
        inputs = t["sections"]["Inputs"] or ""
        if PLACEHOLDER_RE.search(inputs):
            w.append(("placeholder_input", "Inputs contain a placeholder: " + PLACEHOLDER_RE.search(inputs).group(0)))
        exp = t["sections"]["Expected Results"] or ""
        vague = [ln for ln in exp.split("\n") if ln.strip() and VAGUE_RE.match(ln)]
        if vague:
            w.append(("vague_expected", "Vague expected result: " + vague[0].strip()))
        t["warnings"] = [{"code": c, "detail": d} for c, d in w]
        codes = {c for c, _ in w}
        if valid_ids and not codes & {"fabricated_ids", "untraceable", "unknown_story", "bad_id_format"}:
            q["traceable"] += 1
        if not codes & {"placeholder_input", "vague_expected"}:
            q["concrete"] += 1
        if not codes & {"missing_sections", "invalid_type", "invalid_priority", "cross_type",
                        "code_mismatch", "duplicate_id", "bad_id_format"}:
            q["structured"] += 1
        for c, d in w:
            warnings.append({"test": t["id"], "file": GEN_FILES[t["file"]][0], "code": c, "detail": d})

    by_story = {sid: [t for t in tests if t["story"] == sid] for sid in order}

    # ---- coverage checks
    checks = {}
    # A
    gaps = [{"id": sid, "text": "has zero test cases", "route": ROUTE["positive"]}
            for sid in order if not by_story[sid]]
    checks["A"] = {"name": "User Story Coverage", "total": len(order), "covered": len(order) - len(gaps), "gaps": gaps}
    # B
    total = covered = 0
    gaps = []
    for sid in order:
        for ac in stories[sid]["AC"]:
            total += 1
            if any(ac["id"] in t["ids_ac"] for t in by_story[sid]):
                covered += 1
            else:
                gaps.append({"id": ac["id"], "story": sid, "text": ac["text"], "kind": ac["kind"],
                             "route": ROUTE["negative"] if ac["kind"] == "error" else ROUTE["positive"]})
    checks["B"] = {"name": "Acceptance Criteria Coverage", "total": total, "covered": covered, "gaps": gaps}
    # C
    total = covered = 0
    gaps = []
    for sid in order:
        for e in stories[sid]["ERR"]:
            total += 1
            if any(e["id"] in t["ids_err"] for t in by_story[sid] if t["file"] == "negative"):
                covered += 1
            else:
                gaps.append({"id": e["id"], "story": sid, "text": e["text"], "route": ROUTE["negative"]})
    checks["C"] = {"name": "Error Scenario Coverage", "total": total, "covered": covered, "gaps": gaps}
    # D
    total = covered = 0
    gaps = []
    in_tot = in_cov = out_tot = out_cov = 0
    for sid in order:
        for i in stories[sid]["IN"]:
            total += 1; in_tot += 1
            if any(i["id"] in t["ids_inputs"] for t in by_story[sid]):
                covered += 1; in_cov += 1
            else:
                gaps.append({"id": i["id"], "story": sid, "text": i["text"],
                             "detail": "not referenced in any test's Inputs or Test Steps", "route": ROUTE["positive"]})
        for o in stories[sid]["OUT"]:
            total += 1; out_tot += 1
            if any(o["id"] in t["ids_expected"] for t in by_story[sid]):
                covered += 1; out_cov += 1
            else:
                gaps.append({"id": o["id"], "story": sid, "text": o["text"],
                             "detail": "not referenced in any test's Expected Results", "route": ROUTE["positive"]})
    checks["D"] = {"name": "Input/Output Field Coverage", "total": total, "covered": covered, "gaps": gaps,
                   "inputs": {"total": in_tot, "covered": in_cov}, "outputs": {"total": out_tot, "covered": out_cov}}
    # E
    gaps = []
    for sid in order:
        types = {t["type"] for t in by_story[sid] if t["type"] in TYPE_CODE}
        if len(types) < 2:
            if not types & {"Boundary", "Edge"}:
                route, need = ROUTE["boundary-edge"], "Boundary or Edge"
            elif "Negative" not in types:
                route, need = ROUTE["negative"], "Negative"
            else:
                route, need = ROUTE["positive"], "Positive"
            have = ", ".join(sorted(types)) or "none"
            gaps.append({"id": sid, "text": f"has only {have} tests - add {need}", "route": route})
    checks["E"] = {"name": "Test Type Diversity", "total": len(order), "covered": len(order) - len(gaps), "gaps": gaps}

    for k, c in checks.items():
        c["pct"] = pct(c["covered"], c["total"])
        c["status"] = "PASS" if not c["gaps"] else "FAIL"
        c["attempts"] = attempts.get(k, 1)
    for fname in missing_files:
        for k in ("A", "B", "C", "D", "E"):
            checks[k]["status"] = "FAIL"
        warnings.append({"test": "-", "file": fname, "code": "missing_file", "detail": "generator output file is missing"})

    # ---- counts
    by_type = {ty: sum(1 for t in tests if t["type"] == ty) for ty in TYPE_ORDER}
    by_type["Invalid"] = sum(1 for t in tests if t["type"] not in TYPE_CODE)
    by_priority = {p: sum(1 for t in tests if t["priority"] == p) for p in PRIORITIES}
    by_priority["Invalid"] = sum(1 for t in tests if t["priority"] not in PRIORITIES)

    story_rows = []
    for sid in order:
        ts = by_story[sid]
        s = stories[sid]
        story_rows.append({
            "id": sid, "epic": s["epic"] or s["module"] or "(no epic)", "module": s["module"],
            "total": len(ts), **{ty: sum(1 for t in ts if t["type"] == ty) for ty in TYPE_ORDER},
            "ac_total": len(s["AC"]), "ac_covered": len(s["AC"]) - sum(1 for g in checks["B"]["gaps"] if g["story"] == sid),
            "err_total": len(s["ERR"]), "err_covered": len(s["ERR"]) - sum(1 for g in checks["C"]["gaps"] if g["story"] == sid),
        })
    epics = []
    for ep in dict.fromkeys(r["epic"] for r in story_rows):
        rows = [r for r in story_rows if r["epic"] == ep]
        e = {"epic": ep, "stories": [r["id"] for r in rows], "total": sum(r["total"] for r in rows)}
        for ty in TYPE_ORDER:
            e[ty] = sum(r[ty] for r in rows)
        e["ac_total"] = sum(r["ac_total"] for r in rows); e["ac_covered"] = sum(r["ac_covered"] for r in rows)
        e["err_total"] = sum(r["err_total"] for r in rows); e["err_covered"] = sum(r["err_covered"] for r in rows)
        e["ac_pct"] = pct(e["ac_covered"], e["ac_total"]); e["err_pct"] = pct(e["err_covered"], e["err_total"])
        vals = [v for v in (e["ac_pct"], e["err_pct"]) if v is not None]
        e["coverage_pct"] = min(vals) if vals else None
        cp = e["coverage_pct"]
        e["risk"] = "N/A" if cp is None else ("Low" if cp >= 95 else "Medium" if cp >= 80 else "High")
        epics.append(e)

    n = len(tests)
    check_pcts = [c["pct"] for c in checks.values() if c["pct"] is not None]
    quality = {
        "coverage": round(sum(check_pcts) / len(check_pcts), 1) if check_pcts else None,
        "traceability": pct(q["traceable"], n), "concreteness": pct(q["concrete"], n),
        "structure": pct(q["structured"], n),
    }
    qv = [v for v in quality.values() if v is not None]
    quality["index"] = round(sum(qv) / len(qv)) if qv else None

    overall = "PASS" if all(c["status"] == "PASS" for c in checks.values()) else "FAIL"
    flat = {
        "total_tests": n, "stories_total": len(order), "epics_total": len(epics),
        **{ty.lower(): by_type[ty] for ty in TYPE_ORDER},
        **{"priority_" + p.lower(): by_priority[p] for p in PRIORITIES},
        "checks_passed": sum(1 for c in checks.values() if c["status"] == "PASS"),
        "quality_index": quality["index"], "quality_coverage": quality["coverage"],
        "quality_traceability": quality["traceability"], "quality_concreteness": quality["concreteness"],
        "quality_structure": quality["structure"], "warnings_total": len(warnings),
    }
    for k, c in checks.items():
        kl = k.lower()
        flat[f"check_{kl}_covered"], flat[f"check_{kl}_total"], flat[f"check_{kl}_pct"] = c["covered"], c["total"], c["pct"]
    flat.update({"ac_covered": checks["B"]["covered"], "ac_total": checks["B"]["total"], "ac_pct": checks["B"]["pct"],
                 "err_covered": checks["C"]["covered"], "err_total": checks["C"]["total"], "err_pct": checks["C"]["pct"],
                 "in_covered": in_cov, "in_total": in_tot, "in_pct": pct(in_cov, in_tot),
                 "out_covered": out_cov, "out_total": out_tot, "out_pct": pct(out_cov, out_tot)})
    for ty in TYPE_ORDER:
        flat[ty.lower() + "_share_pct"] = pct(by_type[ty], n)
    for r in story_rows:
        flat[f"story.{r['id']}.total"] = r["total"]
        for ty in TYPE_ORDER:
            flat[f"story.{r['id']}.{ty.lower()}"] = r[ty]
    for i, e in enumerate(epics, 1):
        flat[f"epic.{i}.total"] = e["total"]
        flat[f"epic.{i}.stories"] = len(e["stories"])
        for ty in TYPE_ORDER:
            flat[f"epic.{i}.{ty.lower()}"] = e[ty]
        flat[f"epic.{i}.coverage_pct"] = e["coverage_pct"]

    metrics = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "overall_status": overall, "missing_files": missing_files,
        "checks": checks, "counts": {"total": n, "by_type": by_type, "by_priority": by_priority},
        "stories": story_rows, "epics": epics, "quality": quality,
        "tests": [{"id": t["id"], "story": t["story"], "type": t["type"], "priority": t["priority"],
                   "title": t["title"], "file": GEN_FILES[t["file"]][0]} for t in tests],
        "warnings": warnings, "dashboard_metrics": flat,
    }
    (session / "tcg-metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Overall: {overall}   tests={n}   " + "  ".join(f"{t}={by_type[t]}" for t in TYPE_ORDER))
    for k, c in checks.items():
        shown = "N/A" if c["pct"] is None else f"{c['pct']}%"
        print(f"  Check {k} {c['name']:30} {c['status']:4}  {c['covered']}/{c['total']} ({shown})  gaps={len(c['gaps'])}")
    if missing_files:
        print("  Missing generator files: " + ", ".join(missing_files))
    print(f"  Quality warnings: {len(warnings)}   Quality index: {quality['index']}")
    print(f"  Wrote {session / 'tcg-metrics.json'}")
    return 0 if overall == "PASS" else 1


# --------------------------------------------------------------------------- assemble
def cmd_assemble(args):
    session, out_md = Path(args[0]).resolve(), Path(args[1]).resolve()
    mpath = session / "tcg-metrics.json"
    if not mpath.is_file():
        print("tcg-metrics.json not found - run 'check' first", file=sys.stderr)
        return 2
    metrics = json.loads(mpath.read_text(encoding="utf-8"))
    stories, order = parse_inventory(session / "tcg-inventory.md")
    tests = []
    for key, (fname, _) in GEN_FILES.items():
        p = session / fname
        if p.is_file():
            tests.extend(parse_tests(p, key))
    rank = {ty: i for i, ty in enumerate(TYPE_ORDER)}
    fm = metrics["dashboard_metrics"]

    def show(v):
        return "N/A" if v is None else f"{v}%"

    lines = ["# Test Cases Document", "",
             f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}  ",
             f"Total user stories: {fm['stories_total']} | Total test cases: {fm['total_tests']}  ",
             f"Coverage: AC {show(fm['ac_pct'])} | Error Scenarios {show(fm['err_pct'])} | "
             f"Inputs {show(fm['in_pct'])} | Outputs {show(fm['out_pct'])}  ",
             f"Validation status: {metrics['overall_status']}", "", "---", ""]
    for sid in order:
        s = stories[sid]
        lines += [f"## User Story ID: {sid}"]
        for label, key in (("Epic", "epic"), ("Actor", "actor"), ("Module", "module"),
                           ("Story Type", "story_type"), ("BRD Reference", "brd")):
            if s[key]:
                lines.append(f"**{label}:** {s[key]}  ")
        lines += ["", "### User Story", s["description"] or "(none provided)", "", "### Acceptance Criteria"]
        lines += [f"- [{a['id']}] {a['text']}" for a in s["AC"]] or ["- (none provided)"]
        lines += ["", "---", "", "## Test Cases", ""]
        ts = sorted((t for t in tests if t["story"] == sid),
                    key=lambda t: (rank.get(t["type"], 9), t["seq"] or 0, t["id"]))
        if not ts:
            lines += ["_No test cases were generated for this story. See the validation report._", ""]
        for t in ts:
            lines += [t["block"].rstrip(), "", "---", ""]
    orphans = [t for t in tests if t["story"] not in stories]
    if orphans:
        lines += ["## Test cases not matched to an inventory story", ""]
        for t in orphans:
            lines += [t["block"].rstrip(), "", "---", ""]
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote {out_md} ({len(tests)} test cases, {len(order)} stories)")
    return 0


# --------------------------------------------------------------------------- verify (Check F)
def num(text):
    t = re.sub(r"<[^>]+>", "", text).strip().replace(",", "").rstrip("%").strip()
    if t in ("", "—", "-", "N/A", "n/a"):
        return None
    try:
        return float(t)
    except ValueError:
        return "unparseable:" + t


def cmd_verify(args):
    session, out_md, out_html = (Path(a).resolve() for a in args[:3])
    fails, notes = [], []
    metrics = json.loads((session / "tcg-metrics.json").read_text(encoding="utf-8"))
    flat = metrics["dashboard_metrics"]
    if not out_md.is_file():
        fails.append(f"{out_md.name} does not exist")
    if not out_html.is_file():
        fails.append(f"{out_html.name} does not exist")
    if fails:
        return finish(session, fails, notes)
    md, html = read(out_md), read(out_html)

    md_ids = re.findall(r"(?m)^### Test Case ID:\s*(\S+)", md)
    expected = [t["id"] for t in metrics["tests"]]
    if len(md_ids) != len(expected):
        fails.append(f"TestCases.md has {len(md_ids)} test cases; session files have {len(expected)}")
    missing_md = sorted(set(expected) - set(md_ids))
    if missing_md:
        fails.append("Missing from TestCases.md: " + ", ".join(missing_md[:20]))
    missing_html = sorted(i for i in set(expected) if i not in html)
    if missing_html:
        fails.append("Test IDs missing from the dashboard: " + ", ".join(missing_html[:20])
                     + (" ..." if len(missing_html) > 20 else ""))
    missing_us = [s["id"] for s in metrics["stories"] if s["id"] not in html]
    if missing_us:
        fails.append("User stories missing from the dashboard: " + ", ".join(missing_us))

    tags = re.findall(r'<(\w+)\b[^>]*\bdata-metric="([^"]+)"[^>]*>(.*?)</\1\s*>', html, flags=re.S)
    if not tags:
        fails.append("Dashboard has no data-metric elements; numbers cannot be traced to tcg-metrics.json")
    used = set()
    for _, key, inner in tags:
        used.add(key)
        if key not in flat:
            fails.append(f"data-metric '{key}' is not a known metric")
            continue
        want, got = flat[key], num(inner)
        if isinstance(got, str):
            fails.append(f"data-metric '{key}' text is not a number: {got[13:]!r}")
        elif want is None:
            if got is not None:
                fails.append(f"data-metric '{key}' shows {got}; source value is N/A")
        elif got is None:
            fails.append(f"data-metric '{key}' shows N/A; source value is {want}")
        else:
            tol = 1.0 if key.endswith("pct") or key.startswith("quality") else 0.0
            if abs(got - float(want)) > tol:
                fails.append(f"data-metric '{key}' shows {got}; source value is {want}")
    core = ["total_tests", "positive", "negative", "boundary", "edge", "ac_pct", "err_pct",
            "check_a_pct", "check_b_pct", "check_c_pct", "check_d_pct", "check_e_pct"]
    absent = [k for k in core if k not in used]
    if absent:
        fails.append("Core metrics not shown with data-metric: " + ", ".join(absent))

    ext = re.findall(r'<script[^>]+src\s*=\s*["\']?(?:https?:)?//[^"\'>\s]+'
                     r'|<link[^>]+href\s*=\s*["\']?(?:https?:)?//[^"\'>\s]+'
                     r'|@import\s+(?:url\()?["\']?(?:https?:)?//[^"\')\s]+'
                     r'|url\(\s*["\']?(?:https?:)?//[^"\')\s]+'
                     r'|<img[^>]+src\s*=\s*["\']?(?:https?:)?//[^"\'>\s]+', html, flags=re.I)
    if ext:
        fails.append("External resources found (dashboard must be self-contained): " + "; ".join(ext[:5]))
    if "</html>" not in html.lower():
        fails.append("Dashboard HTML is truncated (no closing </html>)")
    if "Validation & Analysis Status" not in html and "Validation &amp; Analysis Status" not in html:
        fails.append("Section 7 'Validation & Analysis Status' not found")
    notes.append(f"{len(tags)} data-metric values checked; {len(expected)} test IDs; {len(metrics['stories'])} stories")
    return finish(session, fails, notes)


def finish(session, fails, notes):
    res = {"check": "F", "status": "PASS" if not fails else "FAIL", "failures": fails, "notes": notes,
           "checked": datetime.now().isoformat(timespec="seconds")}
    (session / "tcg-checkf.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Check F: {res['status']}")
    for f in fails:
        print("  - " + f)
    for n in notes:
        print("  · " + n)
    return 0 if not fails else 1


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd, args = sys.argv[1], sys.argv[2:]
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if cmd == "init":
        return cmd_init(args)
    if cmd == "check":
        return cmd_check(args)
    if cmd == "assemble" and len(args) >= 2:
        return cmd_assemble(args)
    if cmd == "verify" and len(args) >= 3:
        return cmd_verify(args)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
