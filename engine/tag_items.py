"""Tag public items with the codebook using Claude and a forced JSON schema.

Usage:
    pip install anthropic jsonschema
    export ANTHROPIC_API_KEY=...
    python tag_items.py items.jsonl tagged.jsonl

items.jsonl: one JSON object per line with keys id, source_type, text.
Do not include author names or any personal identifiers in items.jsonl.
"""
import json
import sys
import anthropic
from jsonschema import validate, ValidationError

MODEL = "claude-sonnet-5-5"
BATCH = 10
PROMPT_VERSION = "v2"

SYSTEM = """You tag public posts about splitting shared expenses with friends, flatmates, colleagues, couples and family in India. The product under study is PhonePe and its Split Expense feature, which people use inside PhonePe groups or with contacts, after or before a UPI payment. Posts may also mention other apps, cash or plain UPI; tag what the text says.
For every item, fill each field of the schema using only what the text states.
Rules:
- If the text is silent on a field, use unclear, unknown, none or an empty list. Never guess.
- group_type comes only from a stated relationship or setting, never from tone.
- barriers lists only reasons the text gives for money staying unsettled.
- speed_signal is within_7_days only when the text states a time of 7 days or less.
- is_complaint is true when the item mainly expresses frustration with the app or with people.
- off_app_talk is true when the item reports what people say to each other outside the app.
- settle_channel: in_app means paid or marked through PhonePe's split flow; direct_upi means a UPI payment made outside any split flow; cash means cash.
- member_not_on_app means someone in the group is not on PhonePe and so cannot see or pay the split. request_not_noticed means the person did not see the request or notification.
- paid_outside_not_recorded means money was paid another way and the split was not marked as received.
- evidence is one paraphrase of up to 20 words, not a quote.
- low_confidence is true for sarcasm, mixed groups, or text that is too short to tag.
- Text may be English, Hindi or Hinglish. Tag it as written.
Return one result per item, with the same id."""

client = anthropic.Anthropic()
schema = json.load(open("schema.json"))
tool = {"name": "record_tags", "description": "Record the tags for each item.", "input_schema": schema}


def tag_batch(batch):
    payload = [{"id": b["id"], "source_type": b["source_type"], "text": b["text"]} for b in batch]
    for attempt in range(2):
        resp = client.messages.create(
            model=MODEL,
            max_tokens=4000,
            temperature=0,
            system=SYSTEM,
            tools=[tool],
            tool_choice={"type": "tool", "name": "record_tags"},
            messages=[{"role": "user", "content": json.dumps(payload, ensure_ascii=False)}],
        )
        out = next(b.input for b in resp.content if b.type == "tool_use")
        try:
            validate(out, schema)
            ids = {r["id"] for r in out["results"]}
            if ids == {b["id"] for b in batch}:
                return out["results"]
        except ValidationError:
            pass
    return [{"id": b["id"], "needs_hand_review": True} for b in batch]


def main(src, dst):
    items = [json.loads(line) for line in open(src, encoding="utf-8") if line.strip()]
    with open(dst, "w", encoding="utf-8") as f:
        for i in range(0, len(items), BATCH):
            for r in tag_batch(items[i:i + BATCH]):
                r["prompt_version"] = PROMPT_VERSION
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(f"tagged {min(i + BATCH, len(items))}/{len(items)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
