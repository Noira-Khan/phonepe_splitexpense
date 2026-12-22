"""Print the numbers the Evidence Log and deck need, as text to paste.

  python evidence_numbers.py          (needs items.jsonl, tagged.jsonl; golden_labels.json if the golden set is done)
"""
import json
import os
from collections import Counter

def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

items = load("items.jsonl")
tagged = [t for t in load("tagged.jsonl")]
bad = [t for t in tagged if t.get("needs_hand_review")]
ok = [t for t in tagged if not t.get("needs_hand_review")]
src = Counter(i["source_type"] for i in items)
where = Counter(i.get("where", "?").split(":")[0].split("/")[0] for i in items)
print(f"Items collected after cleaning and de-duplication: {len(items)}")
for k, v in src.most_common():
    print(f"  {k}: {v}")
print(f"Items tagged successfully: {len(ok)}; sent to hand review after a failed schema check: {len(bad)}")
print(f"Complaints: {sum(t['is_complaint'] for t in ok)}; non-complaints: {sum(not t['is_complaint'] for t in ok)}")
print(f"Low-confidence tags: {sum(t['low_confidence'] for t in ok)}")
print("Prompt versions used:", dict(Counter(t.get('prompt_version', '?') for t in tagged)))
if os.path.exists("golden_labels.json"):
    gold = {g["id"]: g for g in json.load(open("golden_labels.json", encoding="utf-8"))}
    tg = {t["id"]: t for t in tagged}
    fields = ["group_type", "journey_stage", "settle_channel", "role", "barriers", "is_complaint"]
    tot = n = 0
    print(f"Golden set: {len(gold)} items labelled by hand")
    for f in fields:
        a = b = 0
        for i, g in gold.items():
            t = tg.get(i)
            if not t or t.get("needs_hand_review"):
                continue
            gv, tv = g.get(f), t.get(f)
            if f == "barriers":
                gv, tv = sorted(gv or []), sorted(tv or [])
            a += gv == tv
            b += 1
        tot += a
        n += b
        print(f"  {f}: {a}/{b} = {100 * a / max(1, b):.0f}%")
    print(f"  overall: {tot}/{n} = {100 * tot / max(1, n):.0f}%")
