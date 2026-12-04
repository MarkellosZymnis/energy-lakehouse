# P6: Energy & Weather Lakehouse (solo project) · Πλάνο v2

> Έκδοση v2, 25/11/2026. Η v1 (dbt + Docker + Power BI) είναι στο [archive/PLAN-v1.md](archive/PLAN-v1.md).
> Κατάσταση: **kickoff σε εξέλιξη**. Επόμενο βήμα: έλεγχος εφικτότητας με πραγματικά δεδομένα.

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

## Ανοιχτά / επόμενα βήματα
- [ ] **Εγώ:** αίτηση για ENTSO-E token
- [ ] **Εγώ:** αίτηση Azure for Students
- [x] Έλεγχος εφικτότητας ΑΔΜΗΕ + Open-Meteo ([docs/feasibility.md](docs/feasibility.md))
- [ ] Μέτρηση ENTSO-E (τιμές A44, φορτίο A65, παραγωγή A75) όταν έρθει το token
- [ ] Τεστ: Databricks Free Edition ↔ εξωτερικά APIs / ADLS
- [x] Διάσπαση σε υπο-projects ([docs/subprojects.html](docs/subprojects.html), χάρτης: [docs/project-map.html](docs/project-map.html))
- [ ] Σύστημα εργασίας (Sprint 0, skill `engineering-project`): CLAUDE.md, PROGRESS.md, docs/system.md, docs/skills.md, docs/interview/, repo
