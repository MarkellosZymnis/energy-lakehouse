# P6: Energy & Weather Lakehouse (solo project) · Πλάνο v2

> Έκδοση v2, 25/11/2026. Η v1 (dbt + Docker + Power BI) είναι στο [archive/PLAN-v1.md](archive/PLAN-v1.md).
> Κατάσταση: **Sprint 0 σε εξέλιξη** (04/12/2026). Πρόοδος: [PROGRESS.md](PROGRESS.md) · κανόνες: [CLAUDE.md](CLAUDE.md).

## Η ιδέα σε μία παράγραφο

Ένα lakehouse που κάθε μέρα τραβάει δεδομένα για την ηλεκτρική ενέργεια στην Ελλάδα (φορτίο, παραγωγή ανά καύσιμο/ΑΠΕ, τιμές) και καιρό, τα περνάει από bronze → silver → gold σε Delta Lake με PySpark/SQL στο Databricks, ελέγχει την ποιότητά τους και καταλήγει σε star schema και dashboard. **Το φτιάχνω μόνος μου**, για να αποδείξω ότι μπορώ να στήσω pipeline από την αρχή ως το τέλος.

**Η πρόταση για τη συνέντευξη:**
> *«Έφτιαξα ένα lakehouse στο Databricks/Azure που κάθε μέρα φορτώνει incremental δεδομένα από το ENTSO-E, τον ΑΔΜΗΕ και το Open-Meteo, τα μετασχηματίζει με PySpark σε star schema σε Delta Lake, με data quality checks, orchestration και CI/CD, και κοστίζει 0 €.»*

## Σταθερά και περιορισμοί

| | |
|---|---|
| Stack | Python, SQL, PySpark, Databricks, Azure (dbt προαιρετικό) |
| Κόστος | **Δωρεάν**. Azure μέσω Azure for Students |
| Κώδικας | Τον γράφω εγώ. Το AI για εξηγήσεις, review, υποδείξεις |
| Χρόνος | Χωρίς πίεση. Η δομή μετράει περισσότερο |

## Πηγές δεδομένων (όλες δωρεάν)

| Πηγή | Τι δίνει | Πρόσβαση | Σημείωση |
|---|---|---|---|
| **ENTSO-E Transparency** | Φορτίο, παραγωγή ανά τύπο, day-ahead τιμές, ροές (15λεπτα/ωριαία) | REST, XML, δωρεάν token | ⏳ **Ζητάω το token από τώρα** (~3 εργάσιμες) |
| **ΑΔΜΗΕ (IPTO) File API** | Αρχεία λειτουργίας αγοράς/συστήματος (π.χ. SCADA φορτίο) | `getOperationMarketFilewRange`, κυρίως Excel | Μοτίβο «ingestion αρχείων» |
| **Open-Meteo** | Ωριαίος καιρός, ιστορικό από το 1940 | REST, JSON, χωρίς key | CC BY 4.0, free tier μόνο για μη εμπορική χρήση |

Πλήρης κατάλογος πηγών: [02-Resources/greek-open-data-sources.md](../../02-Resources/greek-open-data-sources.md)

## Αρχιτεκτονική (medallion lakehouse)

```
ENTSO-E · ΑΔΜΗΕ · Open-Meteo
   │  Python ingestion (incremental, watermark, retries)  ← GitHub Actions / Azure Function
   ▼
BRONZE  raw αρχεία όπως ήρθαν (append-only)
   │  PySpark / Auto Loader
   ▼
SILVER  καθαρά, typed, χωρίς διπλότυπα, Delta, data-quality checks, quarantine
   │  Spark SQL (ή dbt)
   ▼
GOLD    star schema: fact_load, fact_generation, fact_price, fact_weather
        dim_date, dim_time, dim_fuel_type, dim_region
   │
   ▼
Databricks SQL dashboard / Power BI Desktop
Orchestration: Databricks Jobs · Governance: Unity Catalog · Secrets: Key Vault
CI/CD: GitHub Actions + Databricks Asset Bundles · IaC (stretch): Terraform/Bicep
```

### Tiers κόστους
| Tier | Τι | Κόστος |
|---|---|---|
| 0 (βάση) | GitHub Actions ingestion → Databricks **Free Edition** | 0 € |
| 1 (Azure) | ADLS Gen2 + Key Vault + Azure Function | 0 € με Azure for Students |
| 2 (demo) | Ίδιος κώδικας σε Azure Databricks, βίντεο demo, μετά σβήνω τα πάντα | Μόνο με credit |

⚠️ Το Free Edition έχει περιορισμένη έξοδο στο internet, άρα το ingestion τρέχει **εκτός** Databricks. Θέλει τεστ: διαβάζει από εξωτερικό ADLS;

## Υπο-projects: συμβόλαια

Λεπτομέρειες ανά SP (βήματα, τι μαθαίνω): [docs/subprojects.html](docs/subprojects.html). Εδώ γράφεται μόνο το **συμβόλαιο** κάθε SP: τι παίρνει από τα προηγούμενα, τι παραδίδει στο σύστημα και ποιον **έλεγχο συστήματος** προσθέτει στην πύλη. Οι έλεγχοι μόνο προστίθενται· αν χρειαστεί να αλλάξει ένας, γράφεται ADR.

**Δύο πύλες εκτέλεσης:**
- `make check` (τοπικά, και από το SP14 σε κάθε PR): lint, types, unit tests και **e2e σε fixtures με τοπικό PySpark + Delta**. Δεν χρειάζεται internet ή Databricks.
- `make check-remote` (από το SP03): μία πραγματική εκτέλεση στο Databricks Free Edition με ξαναχτίσιμο από το bronze.

| SP | Παίρνει | Παραδίδει | Νέος έλεγχος συστήματος | Πύλη |
|---|---|---|---|---|
| S0 | — | repo, περιβάλλον, αρχεία εργασίας, README stub, πρώτα ADRs | clone → `uv sync` → ruff → pytest (trivial test) πράσινα | local |
| SP00 | S0 | Databricks workspace, catalog `energy` με schemas bronze/silver/gold, σημείωση συνδεσιμότητας | το Databricks CLI συνδέεται και βλέπει τα 3 schemas | remote |
| SP01 | SP00 | `docs/data_notes.md`, `tests/fixtures/` με πραγματικά αρχεία (2021, 2026, 2 μέρες DST, αναδημοσιευμένο) | test ακεραιότητας fixtures: υπάρχουν, ανοίγουν, checksum ίδιο με το manifest | local |
| SP02 | SP01 | `python -m energy_lakehouse.ingestion.ipto`, `landing/` + manifest | idempotency: 2 εκτελέσεις με mocked HTTP, η 2η κατεβάζει 0 αρχεία | local |
| SP03 ★M1 | SP02 | bronze → silver → gold (μόνο συνολικό φορτίο) + 1 γράφημα | **πρώτο e2e:** fixtures → gold ημερήσιο φορτίο = αναμενόμενη τιμή · `make check-remote`: drop + rebuild από bronze | local + remote |
| SP04 | SP03 | star schema, `docs/data_dictionary.md`, ADRs | schema contracts ως κώδικας (`schemas.py`)· test ότι οι πίνακες του skeleton τα τηρούν | local |
| SP05 | SP04 | `silver.unit_generation_hourly` | το 2021 και το 2026 fixture παράγουν γραμμές· άθροισμα μονάδων ≈ σύνολο του ίδιου του αρχείου (ανοχή) | local |
| SP06 | SP05 | `hour_utc` σε όλο το silver | μέρα DST άνοιξη = 23, φθινόπωρο = 25 ώρες· μοναδικότητα (unit, hour_utc) | local |
| SP07 | SP06 | incremental MERGE, backfill | pipeline 2 φορές → ίδιοι αριθμοί γραμμών· αναδημοσιευμένο fixture ενημερώνει τις σωστές γραμμές | local + remote |
| SP08 | SP07 | `silver.weather_hourly`, κοινός κώδικας ingestion | το e2e καλύπτει και τις 2 πηγές· επανεκτέλεση 10 ημερών καιρού χωρίς διπλότυπα | local |
| SP09 | SP04, SP08 | gold star schema | «golden query» (μερίδιο ΑΠΕ ανά μήνα στα fixtures) = αναμενόμενο· κανένα ορφανό foreign key | local |
| SP10 | SP09 | `gold.dim_unit` (SCD2) | ≤1 τρέχουσα γραμμή ανά μονάδα, χωρίς επικαλυπτόμενα διαστήματα ισχύος | local |
| SP11 ★M2 | SP10 | κανόνες DQ ως κώδικας, πίνακας αποτελεσμάτων, quarantine, αναφορά κενών | χαλασμένο fixture → πάει σε quarantine με αιτία, το pipeline δεν αποτυγχάνει σιωπηλά | local + remote |
| SP12 | SP08 | `.github/workflows/ingest.yml` ημερήσια | freshness: νεότερο αρχείο στο landing ≤ 36 ώρες | remote |
| SP13 | SP11, SP12 | Databricks Job με ιστορικό | ημερήσιο run πράσινο χωρίς χειροκίνητο βήμα· τεστ ότι μια αποτυχία στέλνει email | remote |
| SP14 | SP13 | CI workflow + Asset Bundle | `make check` τρέχει σε κάθε PR ως required check· `bundle validate` | CI |
| SP15 | SP13 | Databricks SQL dashboard | τα queries του dashboard τρέχουν σε test πάνω στο gold των fixtures | local |
| SP16 ★M3 | SP14, SP15 | portfolio-ready repo | clean-room: φρέσκο clone, οι ≤5 εντολές του README δουλεύουν | CI |
| SP17 | SP16 | ADLS Gen2, Key Vault, οδηγός κόστους | δημιουργία/διαγραφή όλων με ένα script· budget alert ενεργό | remote |
| SP18 | SP17 | Azure Function ingestion | αρχεία στο ADLS καθημερινά· σάρωση για μυστικά στον κώδικα = 0 | remote |
| SP19 | SP18 | demo σε Azure Databricks, teardown | μετά το teardown δεν μένει κανένας πόρος που χρεώνει | remote |
| SP20–23 | SP11 (SP21: token) | προαιρετικά (forecasts, ENTSO-E, backfill, dbt) | το καθένα προσθέτει τον έλεγχο του `done` του στο subprojects.html | — |

### Πώς μεγαλώνει η πύλη
| Μέχρι | Η πύλη ελέγχει |
|---|---|
| Sprint 0 | clone → env → install → lint → tests πράσινα |
| SP00–SP02 | συν: Databricks προσβάσιμο, fixtures ακέραια, downloader idempotent |
| SP03 → | e2e από τα αρχεία ως το gold σε fixtures, και μία πραγματική εκτέλεση στο Databricks |
| SP14 → | η πύλη τρέχει αυτόματα σε κάθε PR |

## Ρίσκα

| # | Ρίσκο | Πιθ. | Ζημιά | Αντιμετώπιση | Σήμα |
|---|---|---|---|---|---|
| R1 | Το Free Edition δεν βγαίνει στο internet ή δεν δέχεται upload σε Volume | μεσαία | υψηλή | ingestion εκτός Databricks (τοπικά → GitHub Actions)· upload με CLI· τεστ στο SP00 | αποτυγχάνει η σημείωση συνδεσιμότητας του SP00 |
| R2 | Το Free Edition αλλάζει όρια/όρους ή χάνεται ο workspace | χαμηλή | μεσαία | όλα ως κώδικας (bundle από το SP14)· rebuild από bronze· το τοπικό e2e δεν εξαρτάται από Databricks | ανακοινώσεις Databricks, αποτυχία `check-remote` |
| R3 | Ο ΑΔΜΗΕ αλλάζει format ή το API πέφτει | μεσαία | μεσαία | parsing με labels (SP05), fixtures από πολλές χρονιές, quarantine (SP11) | αποτυγχάνει ο έλεγχος αθροισμάτων ή το freshness |
| R4 | Δεν έρχεται το ENTSO-E token | μεσαία | χαμηλή | είναι προαιρετικό (SP21)· ο πυρήνας δεν το χρειάζεται | καμία απάντηση 2 εβδ. μετά την αίτηση |
| R5 | Δεν εγκρίνεται το Azure for Students ή τελειώνει το credit | μεσαία | μεσαία | Azure μόνο μετά τον πυρήνα· budget alerts· teardown στο SP19 | απόρριψη αίτησης, credit < 20% |
| R6 | Το scope ξεφεύγει (κυρίως SP05) | υψηλή | μεσαία | κανόνας +50% → σταματάμε και ξανασχεδιάζουμε· το SP05 σπάει στα 2 | ticket > 1,5× εκτίμηση |
| R7 | Καμπύλη εκμάθησης Spark (1/5) | υψηλή | μεσαία | εισαγωγή στο Spark πριν το SP05· τοπικό PySpark· tickets επιπέδου A στο Spark | 🟡/❌ στις ερωτήσεις Spark |
| R8 | Πέφτει ο χρόνος ή το κίνητρο σε ~20 εβδ. | μεσαία | υψηλή | M1 (εβδ. ~5) ήδη παρουσιάσιμο· M2 πρώτο σημείο για συνεντεύξεις | 2 εβδομάδες χωρίς commit |
| R9 | Άλλη έκδοση Python/Spark τοπικά και στο Databricks | μεσαία | χαμηλή | pin εκδόσεων στο S0-3 ίδιες με το serverless environment (επαληθεύεται τότε) | test πράσινο τοπικά, κόκκινο στο Databricks |
| R10 | Διαρροή token στο δημόσιο repo | χαμηλή | υψηλή | `.env` στο `.gitignore`· secret scan (gitleaks) στο pre-commit/CI· αν συμβεί: ανάκληση token πρώτα | ειδοποίηση GitHub secret scanning |
| R11 | Άδεια Open-Meteo (CC BY 4.0, μη εμπορικό free tier) | χαμηλή | χαμηλή | μη εμπορικό portfolio· attribution στο README | — |

## Έννοιες που καλύπτει

ETL vs ELT · lake / warehouse / lakehouse · medallion · Parquet/Delta, partitioning, small files · Delta `MERGE`, time travel, schema evolution · incremental loads, watermark, idempotency, backfill · Kimball: grain, facts/dims, surrogate keys · data quality (completeness, validity, uniqueness, freshness) · Spark: lazy evaluation, partitions, shuffles, joins · orchestration · Unity Catalog, secrets, RBAC · tests, CI/CD · κόστος και observability.

## Μετά τον πυρήνα (προαιρετικά)
- **Data Analysis:** ΑΠΕ vs καιρός, τιμές vs φορτίο, εποχικότητα
- **AI:** forecasting φορτίου/τιμής · «chat with your data» (text-to-SQL στο gold)
- **Streaming:** module κινητικότητας (NAP αισθητήρες + OASA GTFS) στην ίδια πλατφόρμα

## Πίνακας αποφάσεων

| Ημ/νία | Απόφαση | Γιατί |
|---|---|---|
| 25/11/2026 | Το P6 αλλάζει stack: Databricks/Spark/Azure αντί για dbt/Docker/Power BI | Ζητούνται στις αγγελίες, ειδικά στο consulting. Το dbt γίνεται προαιρετικό |
| 25/11/2026 | Θέμα: Ενέργεια + καιρός | Επίσημες δωρεάν πηγές, χαμηλό ρίσκο, ημερήσιες ενημερώσεις, καλή ιστορία |
| 25/11/2026 | Μόνο δωρεάν: Free Edition + Azure for Students | Περιορισμός budget |
| 25/11/2026 | Πρώτα τα pipelines, μετά analysis/AI | Προτεραιότητα η εύρεση δουλειάς ως Data Engineer |
| 25/11/2026 | Έλεγχος εφικτότητας: ✅. Ξεκινάμε με ΑΔΜΗΕ + Open-Meteo (χωρίς key), το ENTSO-E μπαίνει όταν έρθει το token | [docs/feasibility.md](docs/feasibility.md) |
| 25/11/2026 | Κύρια πηγή «actuals»: `SystemRealizationSCADA` (παραγωγή ανά μονάδα, πλήρες ιστορικό). Grain: ωριαίο, UTC | Τα SCADA load/RES έχουν κενά σε 2018/2020 |
| 25/11/2026 | Πρώτα 2021→σήμερα, μετά backfill 2012–2020 ως ξεχωριστό υπο-project | Αλλαγή αγοράς Νοέμ. 2020, διαφορετικά formats |
| 26/11/2026 | Διάσπαση σε 24 υπο-projects (SP00–SP23): πυρήνας SP00–SP16 (~20 εβδ.), Azure SP17–SP19 μετά τον πυρήνα, προαιρετικά SP20–SP23 | Μικρά κομμάτια, μία νέα έννοια το καθένα. [docs/subprojects.html](docs/subprojects.html) · [docs/project-map.html](docs/project-map.html) |
| 26/11/2026 | SP05 ενιαίο (σπάει αν ξεπεράσει τις 2 εβδ.) · μοντέλο δεδομένων μετά το skeleton · ENTSO-E προαιρετικό (μπαίνει στον πυρήνα αν έρθει το token πριν το SP11) · dashboard σε Databricks SQL | Συστάσεις που εγκρίθηκαν |
| 26/11/2026 | Πρώτη παρουσίαση σε συνεντεύξεις στο M2 (μετά το SP11, ~εβδ. 14,5) | Ο πυρήνας είναι ~20 εβδ., όχι 4 |
| 03/12/2026 | Τρόπος δουλειάς «Senior + Junior»: το Claude αναθέτει tickets (GitHub Issues), γράφουμε μαζί, PR review, ερωτήσεις κατανόησης, ADRs. Επίπεδα ticket A (βήμα-βήμα) → B → C | Να καταλαβαίνω κάθε γραμμή και να υπερασπίζομαι κάθε απόφαση σε συνέντευξη |
| 03/12/2026 | Κρατάμε έρευνα/αποφάσεις, η υλοποίηση ξεκινά από Sprint 0 (onboarding, επανάληψη Python/SQL/Git, README, ADRs). Spark εισάγεται πριν το SP05 | Python/SQL σκουριασμένα, Spark 1/5 |
| 03/12/2026 | Χρόνος 20–24 ώρες/εβδ. · VS Code · venv ανά project | Διαθεσιμότητα και εργαλεία |
| 04/12/2026 | **Πύλη συστήματος:** ένα SP κλείνει μόνο όταν όλο το σύστημα, μέχρι εκεί που έχουμε φτάσει, τρέχει από την αρχή ως το τέλος και περνά όλους τους ελέγχους. Κάθε SP προσθέτει ελέγχους σε επίπεδο συστήματος και δεν αφαιρεί ποτέ κανέναν | Σε άλλο project ελέγχαμε μόνο το SP που μόλις είχαμε κάνει, και τα κομμάτια δεν δένονταν σε ένα σύστημα |
| 04/12/2026 | Σύστημα εργασίας μέσω του skill `engineering-project`: διπλή πύλη ανά SP (σύστημα + συνέντευξη: κάρτα SP, STAR, πρόβα ερωτήσεων, `docs/skills.md`). Στήνεται στο Sprint 0 | Κάθε SP να αφήνει και υλικό συνέντευξης, όχι μόνο κώδικα |
| 04/12/2026 | Συμβόλαια ανά SP (παίρνει / παραδίδει / νέος έλεγχος συστήματος), πίνακας ρίσκων, δύο πύλες: `make check` (τοπικό e2e σε fixtures με PySpark + Delta) και `make check-remote` (Databricks) | Η πύλη πρέπει να τρέχει χωρίς internet και γρήγορα, αλλά να αποδεικνύει και ότι το πραγματικό σύστημα δουλεύει |

## Ανοιχτά / επόμενα βήματα
- [ ] **Εγώ:** αίτηση για ENTSO-E token
- [ ] **Εγώ:** αίτηση Azure for Students
- [x] Έλεγχος εφικτότητας ΑΔΜΗΕ + Open-Meteo ([docs/feasibility.md](docs/feasibility.md))
- [ ] Μέτρηση ENTSO-E (τιμές A44, φορτίο A65, παραγωγή A75) όταν έρθει το token
- [ ] Τεστ: Databricks Free Edition ↔ εξωτερικά APIs / ADLS
- [x] Διάσπαση σε υπο-projects ([docs/subprojects.html](docs/subprojects.html), χάρτης: [docs/project-map.html](docs/project-map.html))
- [ ] Σύστημα εργασίας (Sprint 0): repo (S0-1), αρχεία εργασίας + συμβόλαια + ρίσκα (S0-2), περιβάλλον + πύλη v0 (S0-3)
