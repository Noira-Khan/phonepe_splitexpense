"""Public Streamlit host for the PhonePe discovery engine and Settle-Up Brief MVP."""
import json
import os
import random
from collections import Counter, defaultdict

import pandas as pd
import streamlit as st

from settle_brief import EXAMPLE, api_key, compute, draft_messages, inr, parse_notes

ROOT = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(ROOT, "engine")


def load_jsonl(path):
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def golden_sample(items):
    rng = random.Random(7)
    by = defaultdict(list)
    for it in items:
        by[it["source_type"]].append(it)
    pick = []
    per = max(1, 20 // max(1, len(by)))
    for lst in by.values():
        chunk = list(lst)
        rng.shuffle(chunk)
        pick += chunk[:per]
    rest = [i for i in items if i not in pick]
    rng.shuffle(rest)
    pick += rest[: 20 - len(pick)]
    pick = pick[:20]
    rng.shuffle(pick)
    return pick


st.set_page_config(page_title="PhonePe Split Expense project", layout="wide")
page = st.sidebar.radio(
    "Open",
    ["Discovery engine", "Golden set labeller", "Settle-Up Brief"],
)
st.sidebar.caption("Independent student prototype. Not connected to PhonePe. No money moves and no one is contacted.")

if page == "Discovery engine":
    st.title("AI discovery engine")
    st.write(
        "This workflow collects permitted public text about shared expenses, tags it against a fixed codebook, "
        "and compares those tags with a 20-item golden set labelled by hand. Public posts over-represent complaints. "
        "Quiet settlements leave no public trace, so the survey fills that gap."
    )
    st.subheader("How the workflow runs")
    st.markdown(
        """
1. Collect public Play Store reviews, blog text, and optional Reddit, YouTube or hand-pasted public posts.
2. Scrub links, emails, UPI-like handles and phone numbers. Never store author names.
3. Tag each item with the schema in `engine/schema.json`.
4. Hand-label 20 items before looking at AI tags.
5. Compare agreement, then count themes and opportunity areas.
6. After the survey closes, read the CSV for the 7-day settlement rate.
"""
    )
    items = load_jsonl(os.path.join(ENGINE, "items.jsonl"))
    tagged = load_jsonl(os.path.join(ENGINE, "tagged.jsonl"))
    sources = load_json(os.path.join(ENGINE, "sources.json"), {})
    schema = load_json(os.path.join(ENGINE, "schema.json"), {})
    c1, c2, c3 = st.columns(3)
    c1.metric("Public items collected", len(items))
    c2.metric("Items tagged", len([t for t in tagged if not t.get("needs_hand_review")]))
    c3.metric("Sources in this run", len({i.get("source_type") for i in items}) if items else 0)
    if items:
        st.subheader("Items by source")
        st.bar_chart(pd.Series(Counter(i["source_type"] for i in items), name="items"))
        st.subheader("Sample public items")
        st.dataframe(
            pd.DataFrame(
                [{"id": i["id"], "source": i["source_type"], "text": i["text"][:240]} for i in items[:25]]
            ),
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("No items.jsonl yet. Run setup_and_collect, then push the file to GitHub before hosting.")
    st.subheader("Collect settings")
    st.json({
        "keywords_any": sources.get("keywords_any", []),
        "playstore": sources.get("playstore", {}),
        "blogs": sources.get("blogs", {}),
        "min_chars": sources.get("min_chars"),
        "max_chars": sources.get("max_chars"),
    })
    fields = list(((schema.get("properties") or {}).get("results") or {}).get("items", {}).get("properties", {}).keys())
    st.subheader("Tag fields")
    st.write(", ".join(fields) if fields else "schema.json is missing.")
    ok = [t for t in tagged if not t.get("needs_hand_review")]
    if ok:
        st.subheader("Tagged findings so far")
        left, right = st.columns(2)
        left.write("Group type")
        left.bar_chart(pd.Series(Counter(t.get("group_type") for t in ok)))
        right.write("Settle channel")
        right.bar_chart(pd.Series(Counter(t.get("settle_channel") for t in ok)))
        complaints = sum(1 for t in ok if t.get("is_complaint"))
        st.write(f"Complaints: {complaints} of {len(ok)}. Non-complaints: {len(ok) - complaints}.")
        barriers = Counter()
        for t in ok:
            for b in set(t.get("barriers") or []):
                barriers[b] += 1
        if barriers:
            st.write("Barriers named in tagged items")
            st.bar_chart(pd.Series(barriers))
    else:
        st.info("Tagging output is not in this deploy yet. The engine page still shows collection, schema and the labeller.")
    st.caption("Limits: public sources only. No logged-in pages, no app access, no author names.")

elif page == "Golden set labeller":
    st.title("Golden set labeller")
    st.write("Label all 20 items by hand. This page never shows AI tags. Do not look at tagged output first.")
    items = load_jsonl(os.path.join(ENGINE, "items.jsonl"))
    schema = load_json(os.path.join(ENGINE, "schema.json"), {})
    props = (((schema.get("properties") or {}).get("results") or {}).get("items") or {}).get("properties") or {}
    if len(items) < 20:
        st.error("Need at least 20 items in engine/items.jsonl before labelling.")
    else:
        sample = golden_sample(items)
        if "golden" not in st.session_state:
            st.session_state.golden = {}
        for n, it in enumerate(sample, 1):
            with st.expander(f"{n}. {it['source_type']} · {it['id']}", expanded=n == 1):
                st.write(it["text"])
                row = st.session_state.golden.get(it["id"], {})
                group_type = st.selectbox("group_type", props["group_type"]["enum"], key=f"g-{it['id']}", index=props["group_type"]["enum"].index(row.get("group_type", "unclear")))
                journey = st.selectbox("journey_stage", props["journey_stage"]["enum"], key=f"j-{it['id']}", index=props["journey_stage"]["enum"].index(row.get("journey_stage", "none")))
                channel = st.selectbox("settle_channel", props["settle_channel"]["enum"], key=f"c-{it['id']}", index=props["settle_channel"]["enum"].index(row.get("settle_channel", "unclear")))
                role = st.selectbox("role", props["role"]["enum"], key=f"r-{it['id']}", index=props["role"]["enum"].index(row.get("role", "unclear")))
                barriers = st.multiselect("barriers", props["barriers"]["items"]["enum"], default=row.get("barriers", []), key=f"b-{it['id']}")
                complaint = st.checkbox("is_complaint", value=bool(row.get("is_complaint")), key=f"k-{it['id']}")
                done = st.checkbox("Done with this item", value=bool(row.get("done")), key=f"d-{it['id']}")
                st.session_state.golden[it["id"]] = {
                    "id": it["id"],
                    "text": it["text"],
                    "group_type": group_type,
                    "journey_stage": journey,
                    "settle_channel": channel,
                    "role": role,
                    "barriers": barriers,
                    "is_complaint": complaint,
                    "done": done,
                }
        labelled = [st.session_state.golden[i["id"]] for i in sample if st.session_state.golden.get(i["id"], {}).get("done")]
        st.write(f"{len(labelled)} / 20 labelled")
        payload = []
        for it in sample:
            row = dict(st.session_state.golden.get(it["id"], {}))
            row.pop("done", None)
            payload.append(row)
        st.download_button(
            "Download golden_labels.json",
            data=json.dumps(payload, ensure_ascii=False, indent=1),
            file_name="golden_labels.json",
            mime="application/json",
        )

else:
    st.title("Settle-Up Brief")
    st.write(
        "Paste messy notes or chat lines about what your group spent. You get a clean list, who owes whom, "
        "what to double-check, and drafts you copy and send yourself. Nothing is sent to anyone and no money moves."
    )
    if not api_key():
        st.warning("Add ANTHROPIC_API_KEY in Streamlit secrets before mentors or testers use this page.")
    group = st.selectbox("Group type", ["trip", "flatmates", "colleagues", "couple", "family", "other"])
    me = st.text_input("Your first name in this group", placeholder="Meera")
    tone = st.selectbox("Message style", ["Warm, English", "Casual, Hinglish", "Brief and neutral, English"])
    if st.button("Fill with a made-up example"):
        st.session_state.raw_notes = EXAMPLE
        st.session_state.me_name = "Meera"
    raw = st.text_area("Paste notes or chat lines", value=st.session_state.get("raw_notes", ""), height=180)
    st.caption("Use first names only. Do not paste UPI IDs, phone numbers, bank details or screenshots.")
    clar = st.text_area("Your answers to the questions above (optional)", height=80)
    if st.button("Make my settle-up brief", type="primary"):
        if len(raw.strip()) < 15:
            st.error("Paste a few lines about the expenses first.")
        elif not api_key():
            st.error("This page needs ANTHROPIC_API_KEY in Streamlit secrets.")
        else:
            try:
                data = parse_notes(raw.strip(), me or st.session_state.get("me_name", ""), group, clar.strip())
                result = compute(data)
                st.session_state.brief = {"data": data, "result": result, "me": me, "group": group, "tone": tone}
            except Exception:
                st.error("Could not read that text into expenses. Try fewer lines or add the amounts and names more plainly.")
    brief = st.session_state.get("brief")
    if brief:
        data, result = brief["data"], brief["result"]
        blocking = sum(1 for f in data["flags"] if f["blocking"])
        st.subheader("Where things stand")
        st.write(
            f"{len(data['expenses'])} expense(s) and {len(data['payments'])} payment(s) found. "
            f"{len(result['used'])} could be counted; {len(result['skipped'])} need your answer first."
        )
        if blocking:
            st.warning(f"{blocking} question(s) below change the numbers. Treat the amounts as a draft until you answer them.")
        else:
            st.success("Nothing blocking was found. Still skim the expense list before you send anything.")
        st.subheader("Check these before you ask anyone")
        if not data["flags"]:
            st.write("No open questions.")
        for flag in data["flags"]:
            st.markdown(f"**{'Changes the numbers' if flag['blocking'] else 'Worth a look'} · {flag['kind'].replace('_', ' ')}**")
            st.write(flag["message"])
            if flag["question"]:
                st.write("Your answer needed: " + flag["question"])
        st.subheader("Expenses found")
        st.dataframe(
            pd.DataFrame([
                {
                    "What": e["description"],
                    "Amount": "missing" if e["amount"] is None else inr(int(round(e["amount"] * 100))),
                    "Paid by": e["paid_by"] or "unclear",
                    "Shared by": ", ".join(e["participants"]) or "unclear",
                    "Split": e["split"]["type"],
                    "Sure?": "High" if e["confidence"] >= 0.8 else "Medium" if e["confidence"] >= 0.5 else "Low",
                }
                for e in data["expenses"]
            ]),
            width="stretch",
            hide_index=True,
        )
        if data["payments"]:
            st.write("Payments already made")
            st.dataframe(
                pd.DataFrame([
                    {
                        "From": p["from"],
                        "To": p["to"],
                        "Amount": "missing" if p["amount"] is None else inr(int(round(p["amount"] * 100))),
                        "How": p["channel"],
                    }
                    for p in data["payments"]
                ]),
                width="stretch",
                hide_index=True,
            )
        st.subheader("Who owes whom")
        st.dataframe(
            pd.DataFrame([
                {
                    "Person": name,
                    "Net position": (
                        "is owed " + inr(result["bal"][name]) if result["bal"][name] > 0
                        else "owes " + inr(-result["bal"][name]) if result["bal"][name] < 0
                        else "settled " + inr(0)
                    ),
                }
                for name in sorted(result["bal"])
            ]),
            width="stretch",
            hide_index=True,
        )
        st.write("Fewest payments to settle everything counted so far")
        if not result["plan"]:
            st.write("Nothing to settle based on what could be counted.")
        for p in result["plan"]:
            st.write(f"{p['from']} pays {p['to']} {inr(p['amt'])}")
        if result["skipped"]:
            st.warning("Not counted yet: " + "; ".join(e["description"] for e in result["skipped"]))
        st.subheader("Drafts you can copy and send yourself")
        me_name = brief["me"]
        if not me_name:
            st.write("Add your first name above to get drafts for people who owe you.")
        else:
            try:
                drafts = draft_messages(result["plan"], me_name, brief["group"], brief["tone"])
                if not drafts:
                    st.write("Nobody owes you money based on what could be counted, so there is nothing to draft.")
                for msg in drafts:
                    st.markdown(f"**To {msg.get('to', '')}**")
                    st.code(msg["text"])
                st.caption("You send these yourself. This page never contacts anyone.")
            except Exception:
                st.error("Could not draft messages this time. The numbers above are still valid.")
        st.caption(
            "How it works: the AI reads messy text into structured expenses and flags what is unclear. "
            "The sums and the settle-up plan are then worked out by plain code, not by the AI. "
            "This is an independent prototype and is not connected to PhonePe or its app."
        )
