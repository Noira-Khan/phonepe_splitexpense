@echo off
REM Windows: double-click this file. Installs what is needed and collects public Play Store reviews and blog text.
cd /d "%~dp0engine"
python -m pip install --quiet --user jsonschema google-play-scraper requests beautifulsoup4 pandas
python collect.py playstore blogs manual
echo Done. Send the file engine\items.jsonl (and manual_items.txt if you made one) to the person helping you.
pause
