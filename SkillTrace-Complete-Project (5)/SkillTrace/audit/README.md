# UI audit scripts (optional, development only)

These two scripts produced the evidence in `docs/ui-audit.md`. They are **not** part of the
application and are not needed to run or deploy it.

They need [Playwright](https://playwright.dev/python/) and a Chromium build, which are deliberately
kept out of `requirements.txt` so the app stays dependency-light:

```bash
pip install playwright
python -m playwright install chromium
```

```bash
# objective audit: 130 page/width combinations
python3 audit/audit.py http://127.0.0.1:5050 /tmp/audit-out --label local

# end-to-end functional walkthrough (creates a throwaway account)
python3 audit/flow_check.py
```

Both expect the app to be running locally (`python3 run.py`) on port 5050; change `BASE` in the
scripts for another port.
