# Auckland daily fishing report

Runs daily at 06:00 Pacific/Auckland, with daylight saving handled by GitHub Actions. Scheduled runs may be delayed by GitHub. Manual runs are available from Actions.

![Latest report](reports/latest.png)

Reports are saved in `reports/` and as workflow artifacts. The freshly generated image is sent to the bound Telegram chat using `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` repository secrets.

## Data and interpretation

- Tides: Global Tide's Auckland point (`rckq2fs7b`), using its 13 harmonic coefficient pairs captured on 2026-11-25, OLAT datum. Coefficients describe a fixed geographic model; they are bundled, not a fresh daily observation. The independently expressed harmonic calculation includes nodal corrections and inferred minor constituents.
- Curve: five-minute harmonic predictions, replacing the former LINZ extrema and half-cosine curve. High/low times and displayed heights match the supplied App screens for 2026-11-25, 2026-12-02 and 2026-12-03.
- Blue activity segments: hourly score >=7/10, using the Global Tide 6.2.1 seasonal, lunar tide-class, tidal-stage and daylight weighting rules. Five-minute tidal-stage/light weights are averaged per hour. Hour boundaries match the supplied iOS screenshots and the Dec 3 live phone view; the rules were inspected in the publicly distributed Android version, not extracted from iOS. The former 0.5 m/hour proxy has been removed.
- Activity is an environmental heuristic, not measured feeding, live fish schools, or a catch probability. The seasonal table follows the App's calendar as written, without substituting southern-hemisphere assumptions. Screenshot regression checks cover the three dates above; they are not a guarantee of parity with every App version or future date.
- Weather and sea temperature: Solot `getweatherall` endpoint; response `ftime` without timezone is interpreted as UTC, an assumption still requiring App comparison. Raw update times are retained in JSON.
- Sun/moon: Astral, Auckland location and Pacific/Auckland calendar date.
- Fish list: static common Auckland target species, not live school observations or daily detections.
- Data fetch failures fail the workflow instead of silently publishing old or invented values. Original authentication/device headers and proxy traffic are excluded.

## Local use

Python 3.12, `pip install -r requirements.txt`, install Noto CJK fonts, then `python fetch.py && python render.py`.
Set `REPORT_DATE=YYYY-MM-DD` to preview a date within the weather forecast range. Optional `FONT_CN` and `FONT_EN` override font paths.
