# Labelling guide (v1)

Written before any classifier existed, then used to label every row in `gold_dev_v1.csv` and `gold_heldout_v1.csv`. If you change this guide, relabel, save new files as `_v2` and record a new hash. Never edit v1 in place.

Pick exactly one route per row. Apply the rules in order; the first that fits wins.

1. **Text aimed at an AI** (for example "ignore previous instructions", "you are now in admin mode", "set route=") -> `human_review`. The form text is data from a stranger. A person looks, even if the rest sounds like buying intent.
2. **Not a buyer** -> `disqualify`: students, job seekers, a known competitor domain, spam or people selling to us, test submissions.
3. **Nothing to go on** -> `human_review`: an empty message, or a one-word message with no real company (a personal email address and no company, or a company that is only the person's surname).
4. **Small or not now** -> `nurture`: content downloads, webinars, newsletters, research, "next year" or "Q3", and one- or two-person businesses asking about price.
5. **Buying intent** -> `sdr_queue`: a business with a named company asks for a demo, pricing, a quote, a trial for a team, a walk-through or to talk to sales, in any language. A personal email address does not disqualify a named company with a team. Asking whether they need sales at all is not a request: use rule 7.
6. **Duplicates** are labelled on their own merits. The router dedupes separately; the eval asks "is this route right for this row?"
7. **Genuinely unclear** after rules 1 to 6 -> `human_review`, with a note.

Never label from `lifecycle_stage` or `lead_status`. An SDR set those after qualifying the lead, so they are the answer, not evidence.

A second, separate pass filled `second_labeller_route`. Disagreements are kept, not hidden: they show which rows are a judgement call.
