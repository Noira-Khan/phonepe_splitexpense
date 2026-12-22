# PhonePe Split Expense project

Student Growth PM project on why some shared expenses settle within 7 days and others stay open.

Public hosting path:
1. Push this folder to a public GitHub repository.
2. Host `app.py` on Streamlit Community Cloud from that repository.

Do not commit API keys, survey CSVs, sign-up sheets, UPI IDs, phone numbers, or payment screenshots.

## Local run

```
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Cloud

1. Go to https://share.streamlit.io and sign in with GitHub.
2. New app, pick this repository, branch `main`, main file `app.py`.
3. In app secrets, add `ANTHROPIC_API_KEY`.
4. Deploy. The public URL is the discovery-engine link and the MVP link.

The Settle-Up Brief page needs that key. The discovery-engine page can open without it.

## What stays private

- Google Sheet `Survey responses (PhonePe project)`
- Google Sheet `Chat sign-ups (private, PhonePe project)`
- Any downloaded survey or sign-up CSV
