# Discovery engine: run order

One-time setup (5 minutes)
1. Install Python 3.10 or newer.
2. `pip install anthropic jsonschema praw google-play-scraper requests beautifulsoup4 pandas`
3. Get three free keys and set them as environment variables:
   - `ANTHROPIC_API_KEY` from console.anthropic.com
   - `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` from reddit.com/prefs/apps (create an app of type "script")
   - `YOUTUBE_API_KEY` from Google Cloud console (enable YouTube Data API v3)
4. Optional: add 10 to 15 blog or article URLs about PhonePe Split Expense or splitting bills with UPI to `sources.json` under `blogs.urls`.

No Anthropic API key? Use the free path
- Collect: `python collect.py playstore blogs manual` needs no key at all. Reddit and YouTube need their own free keys (not Claude); skip them if she prefers and paste 40 to 60 public Reddit or YouTube items into manual_items.txt instead (format in collect.py).
- Tag: `python chat_batches.py items.jsonl`, paste each file in chat_batches/ into a new Claude chat, append each reply to replies.txt, then `python merge_tags.py replies.txt items.jsonl tagged.jsonl`. Everything after that is unchanged. Note this in the Evidence Log: tagging was done in the Claude app, prompt v2.

Run
1. `python collect.py`          writes items.jsonl (public text only, authors never stored, links and numbers scrubbed)
2. `python golden.py sample`    writes golden_labeller.html. Open it, label all 20 items by hand, click Download. Save the file as golden_labels.json in this folder.
3. `python tag_items.py items.jsonl tagged.jsonl`
4. `python golden.py compare`   writes golden_report.html (agreement per field and every disagreement)
5. `python analyze.py`          writes findings.html (counts, complaint split, group-type cuts, opportunity ranking)
6. `python evidence_numbers.py` prints every count and agreement figure for the Evidence Log and deck.
7. After the survey closes: `python survey_analysis.py responses.csv` writes survey_report.html

Do step 2 before step 4 and before looking at tagged.jsonl, so the golden set stays a blind check.
If the golden agreement is low on a field, edit the rule for that field in the SYSTEM prompt in tag_items.py, change PROMPT_VERSION, re-run steps 3 to 5, and note both runs in the Evidence Log.

Limits to state in the deck
- Only public, permitted sources. No logged-in pages, no app access, no author names stored.
- Public posts over-represent complaints. The report shows every theme for all items and for non-complaints only.
- Settlements that went smoothly leave no public trace. The survey fills that gap.
