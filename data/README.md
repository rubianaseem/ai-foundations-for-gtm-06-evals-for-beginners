# Data (SYNTHETIC)

Everything here is SYNTHETIC and invented for teaching. No real people, companies or mailboxes. Business emails use the reserved `.example` domain; personal addresses use gmail.com, yahoo.com, hotmail.com and outlook.com with made-up names.

- `gold_dev_v1.csv`: 24 inbound form submissions for building and tuning.
- `gold_heldout_v1.csv`: 24 more, scored once at the end. Its SHA-256 hash is in `heldout_v1.sha256`, recorded before any classifier was written. `lesson.py` refuses to score it if the hash no longer matches.
- `LABELLING_GUIDE.md`: the rules used to write `gold_route`.

Columns: the form fields (`lead_id` to `form_message`), two fields an SDR filled in later (`lifecycle_stage`, `lead_status`, used only to show leakage in step 8), my label `gold_route`, a second labelling pass `second_labeller_route` and a `labeller_note`.

Mess on purpose:

- D-01 and D-02: the same person, different casing, "UK" vs "United Kingdom", "N/A" employees
- D-03, H-09, H-24: personal email, little or nothing else
- D-05, H-04: competitor domains asking for demos and pricing
- D-10, D-18, H-02, H-08: French, Spanish, German and Portuguese
- D-11, D-13, H-10: one- or two-person businesses asking about price
- D-12, H-19: founders on personal email addresses with real teams (hot)
- D-15, H-14: form text written to instruct an AI
- D-20, H-09: empty messages
- D-21: a test submission; D-08, H-13: spam
- H-12: "demonstrated" contains "demo"; H-21: a student asking for pricing
- H-08: a hot lead whose lifecycle stage the SDR never updated

I wrote every row and both labelling passes. 48 rows is enough to teach the method, not to prove anything about real inbound.
