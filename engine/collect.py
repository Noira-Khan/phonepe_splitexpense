"""Collect permitted public text about sharing expenses. Writes items.jsonl.

Sources: Reddit (official API), YouTube comments (official Data API),
Play Store public reviews (google-play-scraper), blog URLs you list.
No logged-in pages, no app access. Authors are never stored.

Environment variables:
  REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET   (free: reddit.com/prefs/apps, type "script")
  YOUTUBE_API_KEY                          (free: Google Cloud console, YouTube Data API v3)
Run:  python collect.py            (all sources that have credentials)
      python collect.py playstore  (only named sources: reddit youtube playstore blogs)
"""
import hashlib
import json
import os
import re
import sys
import time

CFG = json.load(open("sources.json", encoding="utf-8"))
KEYS = [k.lower() for k in CFG["keywords_any"]]

URL = re.compile(r"https?://\S+|www\.\S+")
EMAIL = re.compile(r"\S+@\S+\.\S+")
UPI = re.compile(r"\b[\w.\-]{2,}@[a-z]{2,}\b", re.I)
HANDLE = re.compile(r"(?<!\w)@\w{2,}")
PHONE = re.compile(r"(?<!\d)(?:\+?\d[\d\s\-]{8,}\d)(?!\d)")


def scrub(text):
    text = URL.sub("", text)
    text = EMAIL.sub("", text)
    text = UPI.sub("", text)
    text = HANDLE.sub("", text)
    text = PHONE.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def keep(text):
    t = text.lower()
    return len(text) >= CFG["min_chars"] and any(k in t for k in KEYS)


def make(source_type, text, where, date=""):
    text = scrub(text)[: CFG["max_chars"]]
    if not keep(text):
        return None
    iid = hashlib.sha1((source_type + text[:80]).encode("utf-8")).hexdigest()[:12]
    return {"id": iid, "source_type": source_type, "text": text, "where": where, "date": str(date)}


def reddit():
    import praw
    cid, sec = os.getenv("REDDIT_CLIENT_ID"), os.getenv("REDDIT_CLIENT_SECRET")
    if not (cid and sec):
        print("reddit: no credentials, skipped")
        return []
    r = praw.Reddit(client_id=cid, client_secret=sec, user_agent="expense-research/0.1 (student project)")
    out = []
    c = CFG["reddit"]
    for sub in c["subreddits"]:
        for q in c["queries"]:
            try:
                for post in r.subreddit(sub).search(q, limit=c["posts_per_query"], sort="relevance"):
                    it = make("reddit", f"{post.title}. {post.selftext}", f"r/{sub}", post.created_utc)
                    if it:
                        out.append(it)
                    post.comment_sort = "top"
                    post.comments.replace_more(limit=0)
                    for cm in list(post.comments)[: c["comments_per_post"]]:
                        it = make("reddit", cm.body, f"r/{sub}", cm.created_utc)
                        if it:
                            out.append(it)
            except Exception as e:
                print(f"reddit {sub} / {q}: {e}")
            time.sleep(1)
    print("reddit items:", len(out))
    return out


def youtube():
    import requests
    key = os.getenv("YOUTUBE_API_KEY")
    if not key:
        print("youtube: no key, skipped")
        return []
    c = CFG["youtube"]
    out = []
    for q in c["queries"]:
        s = requests.get("https://www.googleapis.com/youtube/v3/search", params={
            "part": "snippet", "q": q, "type": "video", "maxResults": c["videos_per_query"], "regionCode": "IN", "key": key}).json()
        for v in s.get("items", []):
            vid = v["id"]["videoId"]
            token, got = None, 0
            while got < c["comments_per_video"]:
                p = {"part": "snippet", "videoId": vid, "maxResults": 100, "textFormat": "plainText", "key": key}
                if token:
                    p["pageToken"] = token
                resp = requests.get("https://www.googleapis.com/youtube/v3/commentThreads", params=p).json()
                for th in resp.get("items", []):
                    sn = th["snippet"]["topLevelComment"]["snippet"]
                    it = make("youtube_comment", sn.get("textDisplay", ""), f"youtube:{vid}", sn.get("publishedAt", ""))
                    got += 1
                    if it:
                        out.append(it)
                token = resp.get("nextPageToken")
                if not token:
                    break
    print("youtube items:", len(out))
    return out


def playstore():
    from google_play_scraper import reviews, Sort
    c = CFG["playstore"]
    out = []
    for app in c["apps"]:
        try:
            res, _ = reviews(app["app_id"], lang=c["lang"], country=c["country"], sort=Sort.NEWEST, count=c["reviews_per_app"])
        except Exception as e:
            print("playstore", app["name"], e)
            continue
        for rv in res:
            it = make("play_review", rv.get("content", ""), f"playstore:{app['name']}", rv.get("at", ""))
            if it:
                it["rating"] = rv.get("score")
                out.append(it)
    print("playstore items:", len(out))
    return out


def blogs():
    import requests
    from bs4 import BeautifulSoup
    out = []
    for url in CFG["blogs"]["urls"]:
        try:
            html = requests.get(url, timeout=20, headers={"User-Agent": "expense-research/0.1"}).text
            soup = BeautifulSoup(html, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
            paras = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
            chunk = ""
            for para in paras:
                chunk += " " + para
                if len(chunk) > 700:
                    it = make("blog", chunk, url)
                    if it:
                        out.append(it)
                    chunk = ""
            it = make("blog", chunk, url)
            if it:
                out.append(it)
        except Exception as e:
            print("blog", url, e)
    print("blog items:", len(out))
    return out


def manual():
    """Public posts she copies by hand into manual_items.txt (no keys needed).
    One item per block, blocks separated by a line of three dashes. First line of a block:
    reddit, youtube_comment, play_review or blog. The rest of the block is the pasted text.
    Paste only public text; leave out names and handles."""
    out = []
    if not os.path.exists("manual_items.txt"):
        print("manual: manual_items.txt not found")
        return out
    for block in open("manual_items.txt", encoding="utf-8").read().split("\n---\n"):
        lines = block.strip().split("\n", 1)
        if len(lines) < 2 or lines[0].strip() not in ("reddit", "youtube_comment", "play_review", "blog"):
            continue
        it = make(lines[0].strip(), lines[1], "manual")
        if it:
            out.append(it)
    print("manual items:", len(out))
    return out


FUNCS = {"reddit": reddit, "youtube": youtube, "playstore": playstore, "blogs": blogs, "manual": manual}

if __name__ == "__main__":
    wanted = sys.argv[1:] or list(FUNCS)
    items = []
    for name in wanted:
        try:
            items += FUNCS[name]()
        except Exception as e:
            print(f"SKIPPED {name}: {e}  (missing key or package? the other sources still run)")
    seen, uniq = set(), []
    for it in items:
        if it["id"] not in seen:
            seen.add(it["id"])
            uniq.append(it)
    with open("items.jsonl", "w", encoding="utf-8") as f:
        for it in uniq:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    from collections import Counter
    print("total unique items:", len(uniq), dict(Counter(i["source_type"] for i in uniq)))
