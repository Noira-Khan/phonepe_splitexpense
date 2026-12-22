# Public hosting: GitHub first, then Streamlit

The public discovery engine and Settle-Up Brief now run from `app.py` on Streamlit, deployed from the GitHub repository.

## A. Streamlit from GitHub (use this)

1. Push this project to a public GitHub repository. Do not upload API keys, survey CSVs or sign-up sheets.
2. Open https://share.streamlit.io and sign in with GitHub.
3. Create a new app from that repository. Main file: `app.py`.
4. In Streamlit secrets add:
   `ANTHROPIC_API_KEY = "your-key"`
5. Deploy. Open the printed URL.
6. Open Discovery engine and confirm the collected items load.
7. Open Settle-Up Brief, click Fill with a made-up example, then Make my settle-up brief.
8. Make a brief from 2 notes of your own. Send the Streamlit URL back.

Limits: Streamlit Cloud needs the Anthropic key for the MVP page. Say in the deck that the hosted MVP uses Claude. Nothing the visitor types is stored. The page never contacts anyone and never moves money.

## B. Older Cloudflare Worker (not used in the current plan)

The `standalone/` Worker files are still in the folder. The numbered steps in `00_START_HERE.md` use GitHub plus Streamlit, not Wrangler.
