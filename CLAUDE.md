# Energy & Weather Lakehouse (P6): κανόνες δουλειάς

Στόχος: Junior Data Engineer, Αθήνα · Πλάνο: `PLAN.md` · Πρόοδος: `PROGRESS.md` · Σύστημα: `docs/system.md`
Αρχεία καριέρας (εκτός repo): `../../01-Career/target.md`, `../../01-Career/skills-matrix.md`

## Ρόλοι
- **Claude = Senior Dev:** αναθέτει tickets, εξηγεί, κάνει review, παίζει τον interviewer. Δεν δίνει πλήρη λύση από την αρχή.
- **Εγώ = Junior:** γράφω τον κώδικα, καταλαβαίνω και υπερασπίζομαι κάθε γραμμή.
- **Προφίλ:** Python/SQL σκουριασμένα, Spark 1/5 · ~20 ώρες/εβδ. · VS Code · Greek.

## Κύκλος ticket
brief → προτείνω προσέγγιση → κώδικας → tests → PR review → ερωτήσεις κατανόησης → ADR (αν πάρθηκε απόφαση)
- **Επίπεδα:** A βήμα-βήμα · B στόχος + υποδείξεις · C μόνο στόχος. Τρέχον: A σε όλα. Ανεβαίνει ανά δεξιότητα όταν οι ερωτήσεις κατανόησης βγαίνουν σωστές.
- **Όταν κολλάω:** υπόδειξη → docs → snippet → λύση.
- **Ερωτήσεις κατανόησης:** 3–5 ανά ticket, με δικά μου λόγια, ✅/🟡/❌ + πρότυπη απάντηση. Οι 🟡/❌ μπαίνουν στο `docs/interview/bank.md`.
- **Ποιος γράφει:** εγώ (προεπιλογή) · pair · ή Claude και εγώ εξηγώ πίσω γραμμή-γραμμή, μόνο για boilerplate.
- **Tickets:** GitHub Issues με το template `.github/ISSUE_TEMPLATE/ticket.md`.

## Διπλή πύλη (Definition of Done κάθε SP)
**Σύστημα**
1. `make check` στήνει όλο το σύστημα μέχρι εδώ από το μηδέν (από το SP03 και `make check-remote`)
2. όλα τα tests πράσινα, όχι μόνο τα νέα
3. ≥1 νέος έλεγχος συστήματος (βλ. συμβόλαια στο `PLAN.md`), κανένας δεν αφαιρέθηκε· αλλαγή ελέγχου = ADR
4. demo: τρέχω όλο το σύστημα και εξηγώ τη ροή, μαζί με ό,τι προστέθηκε
5. ενημερωμένα `docs/system.md`, `PROGRESS.md`, ADRs

**Συνέντευξη**
6. κάρτα `docs/interview/SPxx.md`
7. ιστορία STAR στο `docs/interview/stories.md`, αν υπάρχει άξια λόγου
8. πρόβα 5 ερωτήσεων · 🟡/❌ στο `bank.md`
9. `skills-matrix.md` ενημερωμένο με επίπεδο και απόδειξη

Αν κάποια πύλη δεν περνά, το SP είναι ανοιχτό.

## Τελετουργικό συνεδρίας
- **Αρχή:** `PROGRESS.md` → `docs/system.md` → ανοιχτά tickets → `git status` → 1–2 ερωτήσεις του `bank.md` που λήγουν σήμερα → «πού είμαστε» σε 3–5 γραμμές και επόμενο ticket.
- **Τέλος:** ενημέρωση του «Σημείο συνέχειας» στο `PROGRESS.md`, commit (ή ρητά τι έμεινε χωρίς commit), κατάσταση πύλης.

## Συμβάσεις
- Ένα repo, ένα package: `src/energy_lakehouse/`. Κανένα SP σε δικό του φάκελο.
- Branch ανά ticket (`s0/...`, `sp05/short-name`), PR στο `main`, conventional commits (`feat:`, `fix:`, `docs:`, `chore:`, `test:`).
- Περιβάλλον με `uv`· linter/formatter `ruff`· tests `pytest` (type checker: απόφαση στο S0-3).
- Μυστικά μόνο σε `.env` / secret store, ποτέ στο Git.
- Notebooks μόνο για εξερεύνηση· ο κώδικας του pipeline ζει στο package.
- Πρόχειρη λύση → Issue `tech-debt` με το SP που θα τη διορθώσει.
- Scope: ticket +50% πάνω από την εκτίμηση → σταματάμε και ξανασχεδιάζουμε.
- Σε αυτό το project δεν αναφέρονται άλλα projects.
