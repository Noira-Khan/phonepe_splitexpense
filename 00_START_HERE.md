# PhonePe Growth PM project: what you do, in order (about 4 hours in total)

Deadline Jan 10, 3:59 PM IST. Plan: finish early and submit Fri Jan 1 by 8:00 PM.
Product: PhonePe (Split Expense). Metric: share of shared expenses fully settled within 7 days.
The brief allows a survey and/or 5 to 6 interviews, so the plan uses the survey plus your 3 MVP test sessions. Analysis, tagging, coding and slide-filling are done for you from what you send back.

Hosting path: put this project on GitHub first, then host it on Streamlit. The public discovery-engine link and the public MVP link both come from that Streamlit app.

Rules you must keep
- Never collect UPI IDs, phone numbers, bank details, payment screenshots or names of people in a respondent's group. Never scrape logged-in pages or the apps.
- Never invent survey answers, test results or labels. The Evidence Log and mentors check this.
- No reminders, no money rewards or gamification, no change to payments or UPI.
- Never commit API keys, survey CSVs, sign-up sheets, or any private contact details to GitHub.

The plan, the deck and the Evidence Log are kept by the person helping you. You will be sent the finished deck and Evidence Log as files on Jan 1 morning; nothing you need depends on opening any online link before then.

In this folder: create_forms.gs (makes both Google Forms), setup_and_collect.bat / .sh, messages.txt, test_session_guide.docx, app.py (Streamlit host), engine/ (discovery engine), standalone/ (older Cloudflare files, not used in this plan).

Survey answers are not stored in this folder. After step 1 they go into the Google Sheet named Survey responses (PhonePe project). Sign-ups go into Chat sign-ups (private, PhonePe project). On step 7 you download the survey sheet as CSV for later analysis. engine/items.jsonl is public Play Store and blog text, not survey answers. Do not upload either Google Sheet or CSV to GitHub.

## Schedule (IST)

### Step 1. Create both Google Forms
Mon Dec 21, tonight, 20 min
1. Open script.google.com and click New project.
2. Delete the sample code, paste all of create_forms.gs, click Save.
3. Choose the function createForms in the toolbar and click Run. Approve Forms, Drive and Sheets.
4. Open View > Logs, or the Execution log. It prints 4 links: survey share link, survey edit link, sign-up share link, sign-up edit link.
5. Confirm two Google Sheets now exist: Survey responses (PhonePe project) and Chat sign-ups (private, PhonePe project).
6. Send all 4 links to the person helping you. Keep the two edit links private.
7. These sheets stay in Google Drive. They are not part of the GitHub repo.

### Step 2. Share both links
Mon Dec 21, tonight, 10 min
1. Open messages.txt and copy the SURVEY MESSAGE.
2. Replace [survey link] and [sign-up link] with the two share links from step 1.
3. Post that message in 8 to 10 WhatsApp, college and office groups, and on Instagram stories.
4. Target about 40 survey responses by Dec 27 and 6 or more sign-ups. The survey window is 21 Dec to 27 Dec, so share the same night the forms go live.
5. Do not collect UPI IDs, phone numbers, bank details, screenshots, or names of people in anyone's group.

### Step 3. Collect public items
Tue Dec 22, 7 PM, 20 min
1. On Windows, double-click setup_and_collect.bat. On Mac, run sh setup_and_collect.sh from this folder.
2. The script installs the needed packages and runs engine/collect.py for Play Store reviews, blogs and manual items.
3. It writes engine/items.jsonl. This folder already has 191 public items from an earlier collect; send whatever file is there after you run it.
4. Send engine/items.jsonl, and manual_items.txt if you made one, to the person helping you tonight.
5. This step collects public text only. It does not collect survey answers.
6. items.jsonl is public text and may go to GitHub in step 4. Survey answers still stay in the Google Sheet.

### Step 4. Deploy the project to GitHub
Tue Dec 22, after step 3, 20 min
1. Create a free GitHub account if you do not have one, and sign in.
2. Create a new public repository for this project. Do not add a README on GitHub if this folder already has README.md.
3. Upload or push this folder. Include app.py, requirements.txt, README.md, engine/, and engine/items.jsonl.
4. Do not upload .streamlit/secrets.toml, any API key, responses.csv, the survey sheet, the sign-up sheet, or golden_labels.json.
5. Open the repository in a private window and confirm the files are visible without signing in.
6. Send the GitHub repository URL to the person helping you. Streamlit hosting in step 9 will use this same repository.

### Step 5. Hand-label 20 items, blind
Wed Dec 23, 7 PM, 30 min
1. Wait until you receive golden_labeller.html, or use the Golden set labeller page after Streamlit is live. On this date Streamlit is not hosted yet, so use the HTML file.
2. Open golden_labeller.html in your browser.
3. Label all 20 items by hand. Each item has 6 fields: group_type, journey_stage, settle_channel, role, barriers, is_complaint. About 90 seconds per item.
4. Tick Done with this item after each one.
5. Click Download and send golden_labels.json back.
6. Do not look at any AI tags first. The golden set is a blind check.
7. Do not commit golden_labels.json to the public GitHub repo.

### Step 6. Check 3 draft corrections
Thu Dec 24, 7 PM, 10 min
1. You get golden_report.html and 3 draft corrections taken from the disagreements between your labels and the engine.
2. Open each correction next to the original item text.
3. Fix the wording so it matches what the item actually says.
4. Reply OK only after all 3 are true to the items.

### Step 7. Close the survey and download CSV
Sun Dec 27, 11 PM, 5 min
1. Close the survey form so no new answers come in.
2. Open the Google Sheet Survey responses (PhonePe project).
3. File > Download > CSV.
4. Send that CSV back the same night. This file is the survey record used for later analysis.
5. Also send the sign-up sheet, or a copy of the sign-up rows, so 3 testers can be booked in step 9. Do not send UPI IDs, bank details or screenshots.
6. Keep the CSV off GitHub. Survey analysis stays with the helper, not in the public repo.

### Step 8. Agree the segment
Mon Dec 28, 10 AM, 10 min
1. Read the survey report and the proposed segment.
2. Check that the segment matches people who shared an expense with a group in the last 3 months.
3. Agree the segment, or change it and say why.
4. Reply with the segment you will use for the 3 MVP tests.

### Step 9. Host on Streamlit and book 3 tests
Tue Dec 29, 11 AM, 25 min
1. Confirm the GitHub repo from step 4 is public and contains app.py and requirements.txt.
2. Open https://share.streamlit.io and sign in with the same GitHub account.
3. Create a new app from that repository. Branch: main. Main file: app.py.
4. In Streamlit secrets add ANTHROPIC_API_KEY. Do not put the key in GitHub.
5. Deploy. Open the printed Streamlit URL.
6. Open Discovery engine and confirm the collected items load. This URL is the discovery-engine test link.
7. Open Settle-Up Brief, click Fill with a made-up example, then Make my settle-up brief.
8. Make a brief from 2 notes of your own. If a read fails, try again with clearer amounts and first names.
9. Send the Streamlit URL back.
10. Pick 3 sign-ups from the chosen segment. Book them with the TEST SLOT MESSAGE in messages.txt for Wed 30 Dec, Thu 31 Dec and Fri 1 Jan. Use 7 PM for T1 and T2. Use 10 AM on 1 Jan for T3 so the deck check can happen the same day.

### Step 10. MVP test T1
Wed Dec 30, 7 PM, 20 min
1. Open the Streamlit URL from step 9, then open test_session_guide.docx.
2. Read the consent line first. Wait for a yes.
3. Ask them to paste notes about one real recent shared expense into Settle-Up Brief and make the brief. Use first names only.
4. Say nothing while they use it. Note where they hesitate or get stuck.
5. Ask the 3 questions in the guide.
6. Fill the T1 observation row straight after, with no names, and send it the same night.

### Step 11. MVP test T2
Thu Dec 31, 7 PM, 20 min
1. Repeat step 10 with a second person from the chosen segment, on the same Streamlit URL.
2. Use a different real recent expense.
3. Send the T2 observation row straight away.

### Step 12. MVP test T3
Fri Jan 1, 10 AM, 20 min
1. Repeat step 10 with a third person from the chosen segment, on the same Streamlit URL.
2. Send the T3 observation row straight away.
3. After these three tests, nothing more is needed from the sessions. The next iteration and the slide are written from these rows.

### Step 13. Check the deck is true
Fri Jan 1, 2 PM, 15 min
1. You receive the finished deck and Evidence Log as files.
2. Skim both for anything that is not true to what you did: survey, labels, corrections, segment, GitHub URL, Streamlit URL, and the 3 tests.
3. Reply with any line that must be corrected before export.

### Step 14. Export the PDF
Fri Jan 1, 4 PM, 15 min
1. Export the deck as PDF named NL_PhonePe.
2. 10 slides max. Text at least 14pt. No name on any slide. File under 40 MB.
3. Slide titles should state the key message of the slide.
4. The deck must link the GitHub repository, the Streamlit discovery engine, the Streamlit MVP, the survey, and the Evidence Log.

### Step 15. Open every evidence link privately
Fri Jan 1, 4 PM, 10 min
1. Set the Evidence Log and every linked doc to anyone with the link can view.
2. Open each link in a private window and confirm it loads without asking you to request access.
3. Check the GitHub repo is public.
4. Check the Streamlit app opens, Discovery engine loads, and Settle-Up Brief can make a brief from the made-up example.
5. Linked artefacts include the survey, the GitHub repo, the Streamlit discovery engine, the Streamlit MVP, and the Evidence Log.

### Step 16. Submit
Fri Jan 1, by 8 PM, 5 min
1. Submit the PDF and the required links: discovery engine, MVP, Evidence Log.
2. Official deadline remains Jan 10, 3:59 PM IST. This plan submits 9 days early.

## Only you can do
Sharing the survey, putting the project on GitHub, labelling the 20 items, spotting the AI corrections, agreeing the segment, hosting on Streamlit, the 3 tests, and the final link check.
