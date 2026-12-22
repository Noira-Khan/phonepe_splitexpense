"""Turn tagged.jsonl into findings.html: counts, complaint-bias split, group-type cuts, opportunity ranking.

  python analyze.py          (needs tagged.jsonl and items.jsonl)
"""
import html
import json
from collections import Counter, defaultdict

# Each barrier is mapped to the step of the metric decomposition it blocks, and how far the product can move it.
# The weights are assumptions, stated on the report. Change them if the research says otherwise.
STEP = {
    "social_awkwardness": ("Friction to ask or pay cleared", 0.6),
    "doubt_balance_accuracy": ("Balance believed", 1.0),
    "waiting_for_lump_sum": ("Intent to pay now", 0.6),
    "forgot": ("Aware and reminded", 0.3),
    "small_amount": ("Intent to pay now", 0.3),
    "large_amount": ("Intent to pay now", 0.3),
    "split_disagreement": ("Balance believed", 0.6),
    "no_one_leads": ("Friction to ask or pay cleared", 0.6),
    "tool_friction": ("Payment made", 0.3),
    "member_not_on_app": ("Everyone sees the request", 1.0),
    "request_not_noticed": ("Everyone sees the request", 0.6),
    "paid_outside_not_recorded": ("Payment recorded", 1.0),
    "other": ("Other", 0.0),
}


def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def bars(counter, total, color="#1f5fbf"):
    rows = []
    for k, v in counter.most_common():
        pct = 100 * v / total if total else 0
        rows.append(f"<tr><td>{html.escape(str(k))}</td><td style='width:55%'><div style='background:{color};height:14px;width:{pct:.0f}%'></div></td><td>{v} ({pct:.0f}%)</td></tr>")
    return "<table>" + "".join(rows) + "</table>"


def main():
    tagged = [t for t in load("tagged.jsonl") if not t.get("needs_hand_review")]
    texts = {i["id"]: i for i in load("items.jsonl")}
    n = len(tagged)
    non = [t for t in tagged if not t["is_complaint"]]
    cmp_ = [t for t in tagged if t["is_complaint"]]
    out = ["<!doctype html><meta charset=utf-8><title>Discovery engine findings</title>",
           "<style>body{font:16px/1.5 system-ui;max-width:1000px;margin:2rem auto;padding:0 1rem}table{border-collapse:collapse;width:100%;margin:.5rem 0 1.5rem}td,th{border:1px solid #bbb;padding:5px 8px;vertical-align:top;text-align:left}h2{margin-top:2rem}.note{background:#fff6d6;padding:.6rem 1rem;border-left:4px solid #b88a00}</style>",
           "<h1>Discovery engine findings</h1>"]
    out.append(f"<p>{n} items tagged. Complaints: {len(cmp_)} ({100 * len(cmp_) / max(1, n):.0f}%). Non-complaints: {len(non)}.</p>")
    out.append("<h2>Sources</h2>" + bars(Counter(t["source_type"] for t in tagged), n))
    lowc = sum(t["low_confidence"] for t in tagged)
    out.append(f"<p>Low-confidence tags: {lowc} ({100 * lowc / max(1, n):.0f}%).</p>")

    out.append("<h2>Group types</h2>" + bars(Counter(t["group_type"] for t in tagged), n))
    out.append("<h2>How people settle</h2>" + bars(Counter(t["settle_channel"] for t in tagged), n, "#2a7f4f"))
    out.append("<h2>Who speaks</h2>" + bars(Counter(t["role"] for t in tagged), n, "#7a3fa0"))
    out.append("<h2>Trust in balances</h2>" + bars(Counter(t["trust_signal"] for t in tagged), n, "#a05a00"))

    out.append("<h2>Why money stays open: all items vs non-complaints</h2><div class=note>A barrier that shrinks a lot without the complaints is partly a complaint-bias effect.</div>")
    ball, bnon = Counter(), Counter()
    for t in tagged:
        for b in set(t["barriers"]):
            ball[b] += 1
    for t in non:
        for b in set(t["barriers"]):
            bnon[b] += 1
    out.append("<table><tr><th>Barrier</th><th>All items</th><th>Non-complaints</th></tr>")
    for b, v in ball.most_common():
        out.append(f"<tr><td>{b}</td><td>{v} ({100 * v / max(1, n):.0f}%)</td><td>{bnon[b]} ({100 * bnon[b] / max(1, len(non)):.0f}%)</td></tr>")
    out.append("</table>")

    out.append("<h2>Barriers by group type (counts)</h2>")
    gt = sorted({t["group_type"] for t in tagged})
    cross = defaultdict(Counter)
    for t in tagged:
        for b in set(t["barriers"]):
            cross[b][t["group_type"]] += 1
    out.append("<table><tr><th>Barrier</th>" + "".join(f"<th>{g}</th>" for g in gt) + "</tr>")
    for b, _ in ball.most_common():
        out.append(f"<tr><td>{b}</td>" + "".join(f"<td>{cross[b][g]}</td>" for g in gt) + "</tr>")
    out.append("</table>")

    out.append("<h2>Opportunity ranking</h2><div class=note>Score = share of non-complaint items with the barrier x how far the product can move it (assumed weights). Reminders, nudges, incentives and payment changes are out of bounds, so barriers that only those can fix are weighted low.</div>")
    scored = []
    for b, v in ball.items():
        step, w = STEP.get(b, ("Other", 0))
        share = bnon[b] / max(1, len(non))
        scored.append((share * w, b, step, w, share, v))
    scored.sort(reverse=True)
    out.append("<table><tr><th>Rank</th><th>Barrier</th><th>Metric step blocked</th><th>Product influence (assumed)</th><th>Share of non-complaints</th><th>Score</th></tr>")
    for i, (s, b, step, w, share, v) in enumerate(scored, 1):
        out.append(f"<tr><td>{i}</td><td>{b}</td><td>{step}</td><td>{w}</td><td>{100 * share:.0f}%</td><td>{s:.3f}</td></tr>")
    out.append("</table>")

    out.append("<h2>What people say outside the app</h2><ul>")
    for t in [t for t in tagged if t["off_app_talk"]][:25]:
        out.append(f"<li>{html.escape(t['evidence'])} <i>({t['source_type']}, {t['group_type']})</i></li>")
    out.append("</ul><h2>Unmet needs stated</h2><ul>")
    needs = Counter(t["unmet_need"].strip().lower() for t in tagged if t["unmet_need"].strip())
    for k, v in needs.most_common(40):
        out.append(f"<li>{html.escape(k)} ({v})</li>")
    out.append("</ul><h2>Evidence by top barrier</h2>")
    for _, b, *_ in scored[:5]:
        out.append(f"<h3>{b}</h3><ul>")
        ex = [t for t in tagged if b in t["barriers"] and not t["low_confidence"]][:4]
        for t in ex:
            out.append(f"<li>{html.escape(t['evidence'])} <i>({t['id']})</i></li>")
        out.append("</ul>")
    open("findings.html", "w", encoding="utf-8").write("\n".join(out))
    print("wrote findings.html")


if __name__ == "__main__":
    main()
