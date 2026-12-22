"""Merge Claude chat replies into tagged.jsonl, validated against schema.json.

  python merge_tags.py replies.txt items.jsonl tagged.jsonl
Items missing or invalid are written with needs_hand_review so nothing is silently dropped.
"""
import json, sys
from jsonschema import validate, ValidationError

replies, items_p, out_p = sys.argv[1:4]
schema = json.load(open("schema.json", encoding="utf-8"))
item_schema = schema["properties"]["results"]["items"]
text = open(replies, encoding="utf-8").read()
dec, pos, objs = json.JSONDecoder(), 0, []
while True:
    i = text.find("{", pos)
    if i < 0:
        break
    try:
        o, end = dec.raw_decode(text, i)
        if isinstance(o, dict) and "results" in o:
            objs.append(o)
        pos = end
    except json.JSONDecodeError:
        pos = i + 1
got = {}
for o in objs:
    for r in o["results"]:
        try:
            validate(r, item_schema)
            got[r["id"]] = r
        except (ValidationError, KeyError):
            pass
items = [json.loads(l) for l in open(items_p, encoding="utf-8") if l.strip()]
bad = 0
with open(out_p, "w", encoding="utf-8") as f:
    for it in items:
        r = got.get(it["id"])
        if r is None:
            r = {"id": it["id"], "needs_hand_review": True}
            bad += 1
        r["prompt_version"] = "v2-chat"
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"{len(items) - bad} tagged, {bad} need hand review or a re-paste")
