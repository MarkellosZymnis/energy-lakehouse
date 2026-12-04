# Feasibility check: Energy & Weather Lakehouse

Date: 2026-11-25. Method: real API calls and sample files (IPTO, Open-Meteo, ENTSO-E without token).
Scripts used (kickoff tooling by Claude, not project code): [../archive/feasibility-scripts/](../archive/feasibility-scripts/)

## Verdict: ✅ feasible, at €0

All three sources work. IPTO alone is enough to start (no key). ENTSO-E is added once the token arrives.

## 1. IPTO (ADMIE) File API ✅

| Check | Result |
|---|---|
| Access | `getFiletypeInfoEN` + `getOperationMarketFilewRange?dateStart&dateEnd&FileCategory` → JSON list of file URLs. **No key, HTTP 200** |
| Catalogue | **74 file categories** (ISP 21, DAM 11, Balancing 8, Maintenance 6, Metering 6, …) |
| Publication | One file per day, published next morning (~06:05) → natural daily batch |
| Format | `.xls` (older + SCADA), `.xlsx` (new forecasts), some `.zip` |
| File versions | File names carry a version suffix (`_01`, `_17`, `_18`…), so files are **republished**. Ingestion must be idempotent and keep the latest version |

### Chosen categories and history (files per year)

| Category | What | 2012 | 2015 | 2018 | 2020 | 2021 | 2023 | 2025 | 2026* |
|---|---|---|---|---|---|---|---|---|---|
| `SystemRealizationSCADA` | **Hourly production per power plant** by fuel + load + imports/exports per country | 366 | 365 | 364 | 490 | 365 | 365 | 365 | 328 |
| `RealTimeSCADASystemLoad` | Hourly system load | 353 | 364 | **34** | **195** | 365 | 365 | 365 | 328 |
| `RealTimeSCADARES` | Hourly RES injections | 353 | 365 | **34** | **195** | 365 | 365 | 365 | 328 |
| `RealTimeSCADAImportsExports` | Net flows per interconnection | 354 | 365 | **34** | **195** | 365 | 365 | 365 | 328 |
| `ISP1DayAheadLoadForecast` | Load forecast, 15-min | – | – | – | 145 | 726 | 728 | 730 | 655 |
| `ISP1DayAheadRESForecast` | RES forecast, 15-min | – | – | – | 144 | 555 | 727 | 702 | 656 |
| `DayAheadLoadForecast` | Old-market forecast (ends 2020) | 1 | 734 | 738 | 615 | 0 | – | – | – |
| `ReservoirFillingRate` | Hydro reservoirs | 1 | 366 | 375 | 336 | 361 | 365 | 365 | 328 |

\* 2026 = 1 Jan – 24 Nov (328 days), so it's complete.

### Findings (what they mean for the design)

| # | Finding | Consequence |
|---|---|---|
| F1 | **Gaps:** the SCADA load/RES/flows files are almost missing in 2018 (34/365) and partly in 2020 (195/366). `SystemRealizationSCADA` is complete for those years | Use SystemRealizationSCADA as the main "actuals" source; data-quality check for **completeness per day**; gap report |
| F2 | **Market reform (Nov 2020):** forecast files change name/format (`DayAheadLoadForecast` → `ISP1…`, xls → xlsx, hourly → 15-min, 2 versions/day) | Two parsers + a mapping table; a "regime" column; forecast version = ISP1/ISP2/ISP3 |
| F3 | **Layout drift 2015 → 2026:** different sheet names, Greek + English labels mixed (`ΑΝΤΛΗΣΗ` → `TOTAL PUMPING`), date as datetime vs string `24-11-2026`, Crete rows appear later (Crete interconnection) | Parse by **labels, not cell positions**; schema-drift tests on old + new samples |
| F4 | **Daylight saving:** every file has 25 hour columns. On the spring day hour 24 = `2` and hour 25 = `0` (placeholders, not data); on the autumn day all 25 are real | Convert local hour slots to **UTC with Europe/Athens rules**; treat placeholders as missing; DQ test on DST days |
| F5 | **Plants change over time:** 2015 list has lignite/oil units since retired (Kardia, Amyntaio, Aliveri 3–4…); 2026 has 165 RES units (PV, wind) and new gas plants (Komotini Power, Ag. Nikolaos 2). The section structure also differs between years | `dim_unit` as **SCD Type 2** (first seen, last seen, fuel); a mapping table for renamed units |
| F6 | Mixed resolutions: actuals hourly, forecasts 15-min | Decide the fact grain (hourly) and aggregate the 15-min data; keep the raw 15-min in silver |
| F7 | Monthly sheets in old files contain stale template values (e.g. a 2010 row inside a 2015 file) | Read only the daily sheet; DQ rule: row date must equal file date |

### Volume (estimate from samples)
- ~330 KB/day for the 6 chosen categories → **~120 MB/year raw**, **≈1–1.5 GB for 2012–2026**.
- `SystemRealizationSCADA` ≈ 250 rows × 24 h ≈ 6k values/day → **~2M rows/year, ~25–30M rows in total** once unpivoted.
- In data-engineering terms that's *small-to-medium*: comfortable for Databricks Free Edition. Spark isn't *needed* at this size; we use it to learn the tool and to make the design scale. Say so honestly in interviews.

## 2. Open-Meteo ✅

| Check | Result |
|---|---|
| Archive API | 4 locations (Athens, Thessaloniki, Kozani, Heraklion) × full year 2025, hourly: **8,760 hours each, 0 nulls**, 1.4 MB, 0.6 s |
| Variables | temperature_2m, wind_speed_100m (wind farms), shortwave_radiation (PV), cloud_cover, precipitation |
| History | 2010 confirmed (archive goes back to 1940) |
| Freshness | Archive filled up to **yesterday 23:00** |
| Forecast API | Works (`past_days` + `forecast_days`) |
| ⚠️ | Recent archive days may later be **revised** (preliminary → final reanalysis): re-load a trailing window (e.g. last 7–10 days) with MERGE. Free tier is for non-commercial use only, < 10k calls/day (we need ~10) |

**Design choice:** weather at a handful of points that represent load and generation (Athens/Attica = load, Kozani/Western Macedonia = lignite + wind, Thessaly/Peloponnese = PV, Crete). `dim_location` with a role column.

## 3. ENTSO-E ⏳

| Check | Result |
|---|---|
| Endpoint | `web-api.tp.entsoe.eu/api` is live. Without a token → **HTTP 401** with an XML acknowledgement (as expected) |
| Greek bidding zone | `10YGR-HTSO-----Y` |
| Next | Request the token. Then measure: day-ahead prices (A44), actual load (A65), generation per type (A75) |
| Role | Adds **prices** (not in IPTO's chosen files) and a **second source for the same facts**, enabling a **reconciliation check** (IPTO load vs ENTSO-E load), which is an excellent data-quality story |

## What this means for the plan

1. **Start with IPTO + Open-Meteo**: both are keyless, so there's no waiting.
2. **Main fact grain:** hourly, UTC, per plant (production) and per system (load, RES, flows).
3. **Silver is where the real work is:** label-based Excel parsing, two forecast regimes, DST, file versions, unit SCD2.
4. **Data-quality suite** comes straight from the findings: completeness per day (F1), date = file date (F7), DST days (F4), sum of plants ≈ total (internal consistency), IPTO vs ENTSO-E (reconciliation).
5. **Backfill strategy:** start with 2021–today (one market regime, complete files), then backfill 2012–2020 as a separate sub-project ("handling the old regime and the gaps").
6. **Ingestion outside Databricks** (Free Edition limits outbound internet): GitHub Actions or an Azure Function writes the raw files to the landing zone.

## Still open
- [ ] ENTSO-E token, then measure prices/load/generation
- [ ] Test whether Databricks Free Edition can call admie.gr / open-meteo.com directly, or read from ADLS
- [ ] IPTO reuse terms (not found on the API page; ask or check the site's terms)
- [ ] Check when `SystemRealizationSCADA` sections changed (2015 vs 2026 parse differs)
