# Auckland daily fishing report

Runs daily at 06:00 Pacific/Auckland, with daylight saving handled by GitHub Actions. Scheduled runs may be delayed by GitHub. Manual runs are available from Actions.

![Latest report](reports/latest.png)

Reports are saved in `reports/` and as workflow artifacts. The freshly generated image is sent to the bound Telegram chat using `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` repository secrets.

## Data and interpretation

- Tides: LINZ Auckland annual CSV, local standard/daylight time and chart datum. This differs from the Global Tide screenshot's coordinate model and OLAT datum.
- Curve: half-cosine interpolation between high/low predictions, not a direct minute-resolution hydrodynamic model.
- Fish activity: no verified Global Tide activity feed is connected. Blue activity segments are omitted; an empty list means unavailable data, not zero activity. The previous tide-speed proxy was removed because it did not represent fish activity.
- Weather and sea temperature: Solot `getweatherall` endpoint; response `ftime` without timezone is interpreted as UTC, an assumption still requiring App comparison. Raw update times are retained in JSON.
- Sun/moon: Astral, Auckland location and Pacific/Auckland calendar date.
- Fish list: static common Auckland target species, not live school observations or daily detections.
- Data fetch failures fail the workflow instead of silently publishing old or invented values. Original authentication/device headers and proxy traffic are excluded.

## Local use

Python 3.12, `pip install -r requirements.txt`, install Noto CJK fonts, then `python fetch.py && python render.py`.
Set `REPORT_DATE=YYYY-MM-DD` to preview a date within the weather forecast range. Optional `FONT_CN` and `FONT_EN` override font paths.
