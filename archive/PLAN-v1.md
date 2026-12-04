# P6: Τελικό portfolio project (pipeline ελληνικών δεδομένων)

Εδώ τα ενώνω όλα. Η διαφορά είναι ότι **έχω ήδη φτιάξει κάθε κομμάτι χωριστά**.

| Κομμάτι | Από ποιο project το ξέρω ήδη |
|---|---|
| Ingestion από API με Python | P2 |
| Docker / docker-compose | P3 |
| Storage σε cloud | P5 |
| Μετασχηματισμοί σε star schema | P1, εδώ με **dbt** (νέο) |
| Dashboard | P4 |
| Orchestration (Airflow/Dagster) | Νέο, προαιρετικό |

## Θέμα (διαλέγω κάτι που με ενδιαφέρει, γιατί θα μιλάω γι' αυτό στις συνεντεύξεις)
- [ ] Ενέργεια στην Ελλάδα: παραγωγή ΑΠΕ (ΑΔΜΗΕ/ΔΑΠΕΕΠ) σε συνδυασμό με καιρό
- [ ] Συγκοινωνίες (ΟΑΣΑ)
- [ ] Τιμές ακινήτων και ενοικίων
- [ ] Άλλο: ______

## Βήματα
- [ ] Ingestion με Python → storage σε Data Lake
- [ ] Μετασχηματισμοί με dbt: staging → intermediate → marts (star schema), με tests
- [ ] Τεκμηρίωση και lineage graph με το dbt
- [ ] Όλο το pipeline σε Docker
- [ ] (Προαιρετικά) Airflow/Dagster: καθημερινή εκτέλεση με retries
- [ ] Dashboard στο Power BI
- [ ] README: διάγραμμα αρχιτεκτονικής, οδηγίες εκτέλεσης, «What I'd improve»
- [ ] Μπορώ να το παρουσιάσω σε 5 λεπτά από την αρχή ως το τέλος

## Η πρόταση για τη συνέντευξη
> *«Έφτιαξα ένα pipeline που τραβάει δεδομένα από API με Python, τα αποθηκεύει σε data lake στο Azure, τα μετασχηματίζει με dbt σε star schema με tests ποιότητας, τρέχει αυτόματα κάθε μέρα σε Docker και καταλήγει σε dashboard στο Power BI.»*
