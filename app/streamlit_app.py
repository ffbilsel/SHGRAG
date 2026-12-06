"""Demo UI: inspect a case, a whole-home scan and a verified repair.

    streamlit run app/streamlit_app.py

The scan and repair tabs replay the recorded runs in results/ (no API calls).
The case tab calls the LLM only when "Ask the LLM" is ticked (cached).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shgrag.loader import load_scenarios  # noqa: E402
from shgrag.prompts import text_only_prompt  # noqa: E402
from shgrag.reasoners import SymbolicReasoner, get_retrieval, make_reasoner  # noqa: E402
from shgrag.scan import scan_gold, score_home  # noqa: E402
from shgrag.visualize import draw_graph  # noqa: E402

st.set_page_config(page_title="SHGRAG demo", layout="wide")

SPLITS = {
    "dev (20 homes)": (ROOT / "data" / "scenarios", ROOT / "results" / "scan_dev"),
    "test (8 held-out homes)": (ROOT / "data" / "test_scenarios", ROOT / "results" / "scan_test"),
}
SCAN_CONDITIONS = ["text", "text_deps", "graph", "graph_noaffects", "symbolic"]
REPAIR_RESULTS = ROOT / "results" / "repair_plan" / "repair_results.jsonl"


@st.cache_resource
def _scenarios(split: str):
    # errata applied: the corrected labels are the ones the report scores against
    return {s.id: s for s in load_scenarios(SPLITS[split][0], errata=True)}


@st.cache_resource
def _llm():
    from shgrag.llm import LLMClient

    return LLMClient()


@st.cache_data
def _jsonl(path: str) -> list[dict]:
    p = Path(path)
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()] if p.exists() else []


def _rules(rule_ids) -> str:
    return " + ".join(sorted(rule_ids))


st.title("SHGRAG - graph-assisted rule conflict detection")

with st.sidebar:
    split = st.radio("Split", list(SPLITS))
    scenarios = _scenarios(split)
    sid = st.selectbox("Home", list(scenarios), format_func=lambda k: f"{k} - {scenarios[k].name}")
    s = scenarios[sid]

st.caption(s.description)
tab_case, tab_scan, tab_repair = st.tabs(["1 · Case analysis", "2 · Whole-home scan", "3 · Repair and verify"])

# --- 1. one candidate rule set -------------------------------------------------------------
with tab_case:
    c1, c2, c3 = st.columns([2, 2, 2])
    cid = c1.selectbox("Case", [c.id for c in s.cases])
    ablation = c2.checkbox("Ablation: drop AFFECTS edges", value=False)
    use_llm = c3.checkbox("Ask the LLM (uses API credits, cached)", value=False)
    case = next(c for c in s.cases if c.id == cid)

    st.subheader("Rules under analysis")
    for rid in case.rules:
        st.markdown(f"**{rid}** - {s.rule(rid).text}")

    retrieval = get_retrieval(s, case.rules, include_effects=not ablation)
    col_graph, col_ctx = st.columns([3, 2])
    with col_graph:
        st.subheader("Retrieved subgraph")
        img = ROOT / ".cache" / "figures" / f"{cid}{'_noaffects' if ablation else ''}.png"
        if not img.exists():
            draw_graph(retrieval.subgraph, img, title=f"{cid} ({retrieval.num_nodes} nodes, {retrieval.num_edges} edges)")
        st.image(str(img))
    with col_ctx:
        st.subheader("Graph evidence sent to the LLM")
        st.code(retrieval.text, language="text")

    st.subheader("Verdicts")
    sym = SymbolicReasoner(include_effects=not ablation).predict(s, case.rules)
    truth = case.justification
    if case.situation and case.undesired_outcome:
        truth = f"{case.situation} → {case.undesired_outcome}"
    rows = [("Ground truth", case.label, case.type or "-", truth, "")]
    rows.append(("Symbolic checker", "conflict" if sym.conflict else "clean", sym.conflict_type or "-", sym.explanation, sym.repair))
    if use_llm:
        with st.spinner("Querying the LLM..."):
            for name in ("text", "graph_noaffects" if ablation else "graph"):
                p = make_reasoner(name, _llm()).predict(s, case.rules)
                label = "error: " + p.error if p.error else ("conflict" if p.conflict else "clean")
                rows.append((name, label, p.conflict_type or "-", p.explanation, p.repair))
    st.table({"system": [r[0] for r in rows], "label": [r[1] for r in rows], "type": [r[2] for r in rows],
              "explanation": [r[3] for r in rows], "repair": [r[4] for r in rows]})

    with st.expander("Text-only baseline prompt"):
        st.code(text_only_prompt(s, case.rules), language="text")

# --- 2. whole-home scan (recorded runs) ----------------------------------------------------
with tab_scan:
    st.markdown("The reasoner gets **all rules of the home** and must list every conflicting rule set. "
                "Recorded run, scored against the adjudicated ground truth.")
    rows = _jsonl(str(SPLITS[split][1] / "scan_predictions.jsonl"))
    c1, c2 = st.columns(2)
    cond = c1.selectbox("Condition", SCAN_CONDITIONS, index=2)
    runs = sorted({r["run"] for r in rows if r["scenario_id"] == sid and r["condition"] == cond}) or [0]
    run = c2.selectbox("Run", runs)
    rec = next((r for r in rows if r["scenario_id"] == sid and r["condition"] == cond and r["run"] == run), None)

    with st.expander(f"All {len(s.rules)} rules of the home", expanded=False):
        for r in s.rules:
            st.markdown(f"**{r.id}** - {r.text}")

    gold = scan_gold(s)
    if rec is None:
        st.info("No recorded scan for this home and condition.")
    else:
        sc = score_home(s, rec["conflicts"])
        m1, m2, m3 = st.columns(3)
        m1.metric("Ground-truth conflicts", sc["n_gold"])
        m2.metric("Found", f"{sc['tp']} / {sc['n_gold']}")
        m3.metric("False alarms", len(sc["false_positives"]))
        gold_sets = {g for g, _ in gold}
        missed = {frozenset(m) for m in sc["missed"]}
        st.subheader("Reported conflicts")
        for c in rec["conflicts"]:
            ok = any(frozenset(c["rules"]) <= g for g in gold_sets)
            st.markdown(f"{'✅' if ok else '⚠️ not in ground truth'} **{_rules(c['rules'])}** ({c['conflict_type']})")
            if c.get("situation"):
                st.caption(f"Situation: {c['situation']}  \nOutcome: {c.get('undesired_outcome', '')}")
        if missed:
            st.subheader("Missed")
            for g, t in gold:
                if g in missed:
                    st.markdown(f"❌ **{_rules(g)}** ({t})")

# --- 3. repair-verify (recorded plan-mode runs) ---------------------------------------------
with tab_repair:
    st.markdown("For a confirmed conflict the LLM proposes one or two structured edits. The edit is applied to a "
                "**copy** of the home and simulated: hazard gone, each rule's purpose kept, no new conflict, robust "
                "to event timing and firing order. Recorded plan-mode run (`results/repair_plan`).")
    reps = [r for r in _jsonl(str(REPAIR_RESULTS)) if r["scenario_id"] == sid]
    if not reps:
        st.info("No repair case for this home. Repair cases are dev homes, e.g. s01, s05, s13, s14, s19.")
    else:
        c1, c2, c3 = st.columns(3)
        rcase = c1.selectbox("Conflict", sorted({r["case_id"] for r in reps}))
        rcond = c2.selectbox("Context", ["graph", "text_deps", "text"])
        rrun = c3.selectbox("Run ", sorted({r["run"] for r in reps if r["case_id"] == rcase}))
        rec = next((r for r in reps if r["case_id"] == rcase and r["condition"] == rcond and r["run"] == rrun), None)
        if rec:
            st.markdown(f"**Result:** {'✅ verified' if rec['success'] else '❌ not verified'} after "
                        f"{rec['n_attempts']} attempt(s)")
            for a in rec["attempts"]:
                with st.expander(f"Attempt {a['attempt'] + 1}: {'passed' if a.get('success') else 'rejected'}",
                                 expanded=a is rec["attempts"][-1]):
                    st.markdown(f"*Rationale:* {a['proposal'].get('rationale', '')}")
                    if a.get("diff"):
                        st.code(a["diff"], language="diff")
                    path = a["proposal"].get("graph_path") or []
                    if path:
                        st.markdown(f"*Cited graph path* ({'exists' if a.get('path_valid') else 'not in the graph'}): "
                                    + " → ".join(f"`{p}`" for p in path))
                    checks = {k: a.get(k) for k in ("applicable", "resolved", "intent", "no_new", "robust")}
                    st.table({"check": list(checks), "passed": ["✅" if v else ("–" if v is None else "❌") for v in checks.values()]})
                    if a.get("messages"):
                        st.markdown("*Verifier feedback sent back to the LLM:*")
                        for msg in a["messages"]:
                            st.caption(msg)
