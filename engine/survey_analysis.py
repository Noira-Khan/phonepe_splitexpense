"""Analyse the Google Form survey export.

  python survey_analysis.py responses.csv   -> survey_report.html

Name the form questions so each starts with its number: "Q1 ...", "Q2 ...", up to "Q12 ...".
Export: Google Forms > Responses > Link to Sheets > File > Download > CSV.
The report shows the 7-day settlement rate (the north-star metric) by group type, size, amount, payer role and channel,
and the stated reasons for open balances. This is a quick-read of self-reported data, not a statistical study.
"""
import html
import re
import sys
from collections import Counter

import pandas as pd


def col(df, n):
    for c in df.columns:
        if re.match(rf"^\s*Q{n}[ab]?\b", str(c), re.I):
            return c
    return None


def cols(df, n):
    return [c for c in df.columns if re.match(rf"^\s*Q{n}[ab]?\b", str(c), re.I)]


def multi(series):
    cnt = Counter()
    for v in series.dropna():
        for part in str(v).split(","):
            cnt[part.strip()] += 1
    return cnt


def table(df, by, label):
    rows = []
    for g, d in df.groupby(by):
        rows.append((g, len(d), d["fast"].mean() * 100, d["open"].mean() * 100))
    s = f"<h3>{label}</h3><table><tr><th>{label}</th><th>n</th><th>Settled within 7 days</th><th>Still not fully settled</th></tr>"
    for g, n, f, o in sorted(rows, key=lambda r: -r[1]):
        s += f"<tr><td>{html.escape(str(g))}</td><td>{n}</td><td>{f:.0f}%</td><td>{o:.0f}%</td></tr>"
    return s + "</table>"


def main(path):
    df = pd.read_csv(path)
    c = {n: col(df, n) for n in range(1, 13)}
    df = df[df[c[1]].astype(str).str.lower().str.startswith("y")].copy()
    status = df[c[6]].astype(str).str.lower()
    took = df[c[7]].astype(str).str.lower()
    df["settled"] = status.str.contains("fully")
    df["open"] = ~df["settled"]
    df["fast"] = df["settled"] & (took.str.contains("same day") | took.str.contains("within 7"))
    out = ["<!doctype html><meta charset=utf-8><title>Survey report</title><style>body{font:16px/1.5 system-ui;max-width:980px;margin:2rem auto;padding:0 1rem}table{border-collapse:collapse;width:100%;margin:.5rem 0 1.5rem}td,th{border:1px solid #bbb;padding:5px 8px;text-align:left}</style>"]
    out.append(f"<h1>Survey report</h1><p>{len(df)} eligible respondents (shared an expense in the last 3 months).</p>")
    out.append(f"<h2>North-star proxy</h2><p>Settled within 7 days: <b>{df['fast'].mean() * 100:.0f}%</b>. Fully settled at any time: {df['settled'].mean() * 100:.0f}%. Not fully settled today: {df['open'].mean() * 100:.0f}%.</p>")
    out.append("<p>Self-reported, one recent expense per person. Treat gaps under about 10 points with few respondents as noise.</p>")
    for n, label in [(2, "Group type"), (3, "Group size and amount"), (4, "Who paid"), (5, "Where recorded")]:
        for cc in cols(df, n):
            out.append(table(df, cc, label + (" (" + str(cc)[:40] + ")" if n == 3 else "")))
    if c[8]:
        out.append("<h2>How the money moved (all that apply)</h2><table>" + "".join(f"<tr><td>{html.escape(k)}</td><td>{v}</td></tr>" for k, v in multi(df[c[8]]).most_common()) + "</table>")
    if c[9]:
        out.append("<h2>Main reason a balance stayed open</h2><table>" + "".join(f"<tr><td>{html.escape(k)}</td><td>{v}</td></tr>" for k, v in Counter(df[c[9]].dropna()).most_common()) + "</table>")
    t10 = cols(df, 10)
    if t10:
        out.append("<h2>Trust in the balance (1 to 5)</h2><table>" + "".join(f"<tr><td>{html.escape(str(k))}</td><td>{v}</td></tr>" for k, v in sorted(Counter(df[t10[0]].dropna()).items(), key=lambda kv: str(kv[0]))) + "</table>")
        if len(t10) > 1:
            out.append("<h2>What people check (all that apply)</h2><table>" + "".join(f"<tr><td>{html.escape(k)}</td><td>{v}</td></tr>" for k, v in multi(df[t10[1]]).most_common()) + "</table>")
    if c[11]:
        out.append("<h2>What people said to the group</h2><table>" + "".join(f"<tr><td>{html.escape(k)}</td><td>{v}</td></tr>" for k, v in multi(df[c[11]]).most_common()) + "</table>")
    if c[12]:
        out.append("<h2>What would make settling happen sooner (free text)</h2><ul>" + "".join(f"<li>{html.escape(str(v))}</li>" for v in df[c[12]].dropna()) + "</ul>")
    open("survey_report.html", "w", encoding="utf-8").write("\n".join(out))
    print("wrote survey_report.html")


if __name__ == "__main__":
    main(sys.argv[1])
