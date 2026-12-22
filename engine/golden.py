"""Golden set: hand-label 20 items, then compare with the engine.

  python golden.py sample    -> golden_labeller.html  (open in a browser, label all 20, click Download)
  python golden.py compare   -> golden_report.html    (needs golden_labels.json and tagged.jsonl)

Label BEFORE looking at the engine output. The labeller never shows the engine's tags.
"""
import html
import json
import random
import sys
from collections import defaultdict

SCHEMA = json.load(open("schema.json"))["properties"]["results"]["items"]["properties"]
# Six fields are hand-labelled to keep the job under an hour; the engine tags all 12.
SINGLE = ["group_type", "journey_stage", "settle_channel", "role"]
BOOLS = ["is_complaint"]
FIELDS = SINGLE + ["barriers"] + BOOLS


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def sample():
    items = load("items.jsonl")
    random.seed(7)
    by = defaultdict(list)
    for it in items:
        by[it["source_type"]].append(it)
    pick = []
    per = max(1, 20 // max(1, len(by)))
    for src, lst in by.items():
        random.shuffle(lst)
        pick += lst[:per]
    rest = [i for i in items if i not in pick]
    random.shuffle(rest)
    pick += rest[: 20 - len(pick)]
    pick = pick[:20]
    random.shuffle(pick)
    json.dump([{"id": p["id"], "source_type": p["source_type"], "text": p["text"]} for p in pick],
              open("golden_items.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    options = {f: SCHEMA[f]["enum"] for f in SINGLE}
    options["barriers"] = SCHEMA["barriers"]["items"]["enum"]
    page = LABELLER.replace("__ITEMS__", json.dumps(pick, ensure_ascii=False)).replace("__OPTIONS__", json.dumps(options))
    open("golden_labeller.html", "w", encoding="utf-8").write(page)
    print("wrote golden_labeller.html with", len(pick), "items. Open it in a browser.")


def compare():
    gold = {g["id"]: g for g in json.load(open("golden_labels.json", encoding="utf-8"))}
    tagged = {t["id"]: t for t in load("tagged.jsonl")}
    texts = {g["id"]: g.get("text", "") for g in gold.values()}
    agree = defaultdict(lambda: [0, 0])
    rows = []
    for iid, g in gold.items():
        t = tagged.get(iid)
        if not t or t.get("needs_hand_review"):
            rows.append((iid, "NOT TAGGED", "", "", texts.get(iid, "")))
            continue
        for f in FIELDS:
            gv, tv = g.get(f), t.get(f)
            if f == "barriers":
                gv, tv = sorted(gv or []), sorted(tv or [])
            ok = gv == tv
            agree[f][0] += ok
            agree[f][1] += 1
            if not ok:
                rows.append((iid, f, gv, tv, texts.get(iid, "")))
    out = ["<meta charset=utf-8><style>body{font:16px/1.5 system-ui;max-width:980px;margin:2rem auto;padding:0 1rem}td,th{border:1px solid #bbb;padding:6px;vertical-align:top}table{border-collapse:collapse;width:100%}</style>",
           "<h1>Golden set: engine vs hand labels</h1><table><tr><th>Field</th><th>Agreement</th><th>Items</th></tr>"]
    tot_ok = tot_n = 0
    for f in FIELDS:
        ok, n = agree[f]
        tot_ok += ok
        tot_n += n
        out.append(f"<tr><td>{f}</td><td>{(100 * ok / n if n else 0):.0f}%</td><td>{ok}/{n}</td></tr>")
    out.append(f"<tr><th>Overall</th><th>{(100 * tot_ok / tot_n if tot_n else 0):.0f}%</th><th>{tot_ok}/{tot_n}</th></tr></table>")
    out.append("<h2>Where the engine disagreed</h2><table><tr><th>Item</th><th>Field</th><th>You</th><th>Engine</th><th>Text</th></tr>")
    for iid, f, gv, tv, tx in rows:
        out.append(f"<tr><td>{iid}</td><td>{f}</td><td>{html.escape(str(gv))}</td><td>{html.escape(str(tv))}</td><td>{html.escape(tx[:300])}</td></tr>")
    out.append("</table>")
    open("golden_report.html", "w", encoding="utf-8").write("\n".join(out))
    print(f"overall agreement {100 * tot_ok / max(1, tot_n):.0f}%  -> golden_report.html")


LABELLER = r"""<!doctype html><meta charset=utf-8><title>Golden set labeller</title>
<style>body{font:16px/1.5 system-ui;max-width:860px;margin:1.5rem auto;padding:0 1rem}
.card{border:1px solid #999;border-radius:8px;padding:1rem;margin:1rem 0}
.txt{background:#f3f3f3;padding:.7rem;border-radius:6px;white-space:pre-wrap}
label{display:inline-block;margin:.2rem .8rem .2rem 0}select{font-size:16px}
button{font-size:16px;padding:.5rem 1rem}#bar{position:sticky;top:0;background:#fff;padding:.5rem 0;border-bottom:1px solid #ccc}</style>
<div id=bar><b id=prog></b> <button onclick=dl()>Download golden_labels.json</button></div>
<div id=root></div>
<script>
const ITEMS=__ITEMS__, OPT=__OPTIONS__, SINGLE=["group_type","journey_stage","settle_channel","role"];
let L=JSON.parse(localStorage.getItem("golden")||"{}");
function save(){localStorage.setItem("golden",JSON.stringify(L));prog()}
function prog(){const d=ITEMS.filter(i=>L[i.id]&&L[i.id].done).length;document.getElementById("prog").textContent=d+" / "+ITEMS.length+" labelled"}
function esc(s){return s.replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]))}
function set(id,f,v){L[id]=L[id]||{};L[id][f]=v;save()}
function bar(id,b,on){L[id]=L[id]||{barriers:[]};const a=L[id].barriers||[];L[id].barriers=on?[...new Set([...a,b])]:a.filter(x=>x!=b);save()}
function dn(id,c){L[id]=L[id]||{};L[id].done=c;save()}
const root=document.getElementById("root");
ITEMS.forEach((it,n)=>{
  const l=L[it.id]||{};
  let h=`<div class=card><b>${n+1}. ${it.source_type}</b><div class=txt>${esc(it.text)}</div>`;
  SINGLE.forEach(f=>{h+=`<label>${f}: <select onchange="set('${it.id}','${f}',this.value)">`+OPT[f].map(o=>`<option ${(l[f]||(f=='group_type'||f=='role'||f=='settle_channel'?'unclear':f=='speed_signal'?'unknown':f=='trust_signal'||f=='journey_stage'?'none':''))==o?'selected':''}>${o}</option>`).join("")+`</select></label>`});
  h+=`<div><b>barriers:</b> `+OPT.barriers.map(b=>`<label><input type=checkbox ${(l.barriers||[]).includes(b)?'checked':''} onchange="bar('${it.id}','${b}',this.checked)"> ${b}</label>`).join("")+`</div>`;
  ["is_complaint"].forEach(f=>{h+=`<label><input type=checkbox ${l[f]?'checked':''} onchange="set('${it.id}','${f}',this.checked)"> ${f}</label>`});
  h+=`<div><label><input type=checkbox ${l.done?'checked':''} onchange="dn('${it.id}',this.checked)"> <b>Done with this item</b></label></div></div>`;
  root.insertAdjacentHTML("beforeend",h);
});
function dl(){
  const out=ITEMS.map(it=>{const l=L[it.id]||{};const o={id:it.id,text:it.text,barriers:l.barriers||[],is_complaint:!!l.is_complaint};
    SINGLE.forEach(f=>{o[f]=l[f]||(f=='group_type'||f=='role'||f=='settle_channel'?'unclear':f=='speed_signal'?'unknown':'none')});
    if(!l.journey_stage)o.journey_stage='none';return o});
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:"application/json"}));a.download="golden_labels.json";a.click()}
prog();
</script>"""

if __name__ == "__main__":
    {"sample": sample, "compare": compare}[sys.argv[1]]()
