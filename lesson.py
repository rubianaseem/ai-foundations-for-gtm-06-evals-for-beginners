"""Lesson 6: Evals for beginners, taught on messy inbound form submissions.

Run:  python lesson.py
No API key needed. The "model" in steps 1-12 is SIMULATED: a hand-written rule
program standing in for an AI classifier. It is not real AI and not Claude.
Nothing is written to any CRM and nothing is sent. The only files written are
in output/ on your machine: predictions and scores as CSV.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import eval_kit as E

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
PAUSE = False
SHORT = {"sdr_queue": "sdr", "nurture": "nurture", "disqualify": "disq", "human_review": "review"}


def step(number: int, title: str, explanation: str) -> None:
    if PAUSE and number > 1:
        input("\n  Press Enter for the next step...")
    print()
    print("=" * 72)
    print(f"STEP {number}. {title}")
    print("=" * 72)
    for line in explanation.strip().splitlines():
        print("  " + line.strip())
    print()


def pct(x: float | None) -> str:
    return "  n/a" if x is None else f"{100 * x:5.1f}%"


def frac(tp: int, n: int) -> str:
    return f"{tp}/{n}"


def print_confusion(sc: dict) -> None:
    print("  rows = what the label says, columns = what the classifier said")
    print(f"  {'gold':<14}" + "".join(f"{SHORT[p]:>9}" for p in E.LABELS))
    for g in E.LABELS:
        print(f"  {g:<14}" + "".join(f"{sc['confusion'][g][p]:>9}" for p in E.LABELS))


def print_per_class(sc: dict) -> None:
    print(f"  {'route':<14}{'precision':>14}{'recall':>14}")
    for lab in E.LABELS:
        c = sc["per_class"][lab]
        p = "-" if c["sent"] == 0 else f"{c['tp']}/{c['sent']}"
        r = f"{c['tp']}/{c['actual']}"
        print(f"  {lab:<14}{p:>7} {pct(c['precision']):>6}{r:>7} {pct(c['recall']):>6}")


def table(rows: list[tuple[str, dict]]) -> None:
    print(f"  {'method':<34}{'correct':>9}{'accuracy':>10}{'missed hot':>12}{'wasted calls':>14}{'cost':>6}")
    for name, sc in rows:
        print(f"  {name:<34}{frac(sc['correct'], sc['n']):>9}{pct(sc['accuracy']):>10}"
              f"{sc['missed_hot']:>12}{sc['wasted_calls']:>14}{sc['cost']:>6}")


def write_outputs(dev, held, methods, scores, prefix="lesson6") -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_DIR / f"{prefix}_predictions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["split", "lead_id", "gold_route"] + [m for m, _ in methods])
        for split, rows in (("dev", dev), ("heldout", held)):
            for r in rows:
                w.writerow([split, r["lead_id"], r["gold_route"]] + [fn(E.model_view(r)) for _, fn in methods])
    with open(OUTPUT_DIR / f"{prefix}_scores.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["split", "method", "correct", "n", "accuracy", "missed_hot", "wasted_calls", "cost"])
        for (split, name), sc in scores.items():
            w.writerow([split, name, sc["correct"], sc["n"], f"{sc['accuracy']:.4f}",
                        sc["missed_hot"], sc["wasted_calls"], sc["cost"]])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--claude", action="store_true",
                        help="also score real Claude in step 13 (needs ANTHROPIC_API_KEY; costs money)")
    parser.add_argument("--pause", action="store_true", help="wait for Enter between steps")
    args = parser.parse_args(argv)
    global PAUSE
    PAUSE = args.pause

    print("LESSON 6: Evals for beginners (inbound lead routing)")
    print("MODE: SIMULATED. Steps 1-12 score hand-written rule programs, including one")
    print("that stands in for 'the model'. None of them is AI. Step 13 is the optional real one.")

    # ------------------------------------------------------------------ 1
    step(1, "What an eval is, and the gold set", """
        An eval (evaluation) is a repeatable test: the same rows, the same answer key,
        the same scoring code, every time you change something. The answer key is the
        GOLD SET: rows where a person wrote the right answer BEFORE looking at any
        classifier output. Here: 48 synthetic inbound form submissions shaped like a
        HubSpot and Salesforce export, each labelled with one of four routes.""")
    dev, held = E.load_gold(E.DEV_CSV), E.load_gold(E.HELDOUT_CSV)
    for name, rows in (("dev", dev), ("held-out", held)):
        counts = {lab: sum(r["gold_route"] == lab for r in rows) for lab in E.LABELS}
        print(f"  {name:<9} {len(rows)} rows  " + "  ".join(f"{k} {v}" for k, v in counts.items()))
    personal = sum(E.email_domain(r["email"]) in E.PERSONAL_DOMAINS for r in dev + held)
    empty_msg = sum(not r["form_message"] for r in dev + held)
    non_en = [r["lead_id"] for r in dev + held if r["lead_id"] in ("D-10", "D-18", "H-02", "H-08")]
    print(f"\n  Mess on purpose: {personal} personal email addresses, {empty_msg} empty messages,")
    print(f"  {len(non_en)} non-English messages ({', '.join(non_en)}), a duplicate (D-01/D-02),")
    print("  students, job seekers, competitors, spam, a test row, and two messages")
    print("  written to trick an AI (D-15, H-14). The form text is data, never an order.")

    # ------------------------------------------------------------------ 2
    step(2, "The labelling guide, and a second labeller", """
        I wrote data/LABELLING_GUIDE.md first, then labelled every row by it. A second,
        separate labelling pass (also mine) filled second_labeller_route.
        Where the two passes disagree, the row is ambiguous, and no classifier
        should be blamed or praised for it. This is LABEL NOISE.""")
    agree, disagree = E.label_agreement(dev + held)
    print(f"  Labels agree on {agree} of {len(dev) + len(held)} rows. Disagreements:")
    for r in disagree:
        print(f"  {r['lead_id']}  gold {r['gold_route']:<13} second {r['second_labeller_route']}")
    print("\n  Four rows out of 48 is about 8 points of accuracy that are a judgement call.")

    # ------------------------------------------------------------------ 3
    step(3, "Dev set and held-out set, locked before scoring", """
        DEV rows are the ones you look at while you build and tune. HELD-OUT rows are
        kept aside and scored once, at the end, after every choice is frozen. If you
        tune on the rows you report, the number measures your memory, not the classifier.
        I recorded the SHA-256 hash (a fingerprint of the file's exact bytes) of the
        held-out file in data/heldout_v1.sha256 before writing any classifier. If one
        character changes, the hash changes and scoring refuses to run.""")
    ok, expected, actual = E.check_lock()
    print(f"  recorded  {expected[:16]}...")
    print(f"  file now  {actual[:16]}...  -> {'LOCKED, unchanged' if ok else 'CHANGED, held-out scoring refused'}")
    same = E.overlap(dev, held)
    print(f"  people in both dev and held-out: {len(same)} (a shared person would leak answers across the split)")

    # ------------------------------------------------------------------ 4
    step(4, "Two baselines on dev", """
        A BASELINE is the dumbest thing that could work. If your AI step cannot beat it,
        you do not need the AI step. Baseline 1, MAJORITY CLASS: always predict the most
        common route in dev. Baseline 2, KEYWORD RULE: 'message contains demo, pricing,
        price or quote -> sdr_queue; student, job, hiring -> disqualify; else nurture'.""")
    maj = E.majority_baseline(dev)
    s_maj, s_kw = E.score(dev, maj), E.score(dev, E.keyword_rule)
    print(f"  majority class is '{maj.label}'")
    print(f"  majority baseline  {frac(s_maj['correct'], 24)} correct ({pct(s_maj['accuracy']).strip()})")
    print(f"  keyword rule       {frac(s_kw['correct'], 24)} correct ({pct(s_kw['accuracy']).strip()})")

    # ------------------------------------------------------------------ 5
    step(5, "The simulated classifier on dev (a rule program, not AI)", """
        simulated_v1 stands in for 'the model'. I wrote it while looking at the dev rows:
        competitor domains, student and job words, injection phrases, buying words in
        a few languages. A CONFUSION MATRIX shows every right and wrong answer by route.""")
    s_v1 = E.score(dev, E.simulated_v1)
    print(f"  simulated_v1  {frac(s_v1['correct'], 24)} correct ({pct(s_v1['accuracy']).strip()})\n")
    print_confusion(s_v1)

    # ------------------------------------------------------------------ 6
    step(6, "Precision, recall, and why accuracy lies", """
        PRECISION for a route: of the rows sent there, how many belonged there.
        RECALL for a route: of the rows that belonged there, how many got there.
        ACCURACY counts every row the same, so a classifier can look fine while it
        misses the rare route you care about most.""")
    print("  simulated_v1 on dev:")
    print_per_class(s_v1)
    print("\n  majority baseline on dev:")
    print_per_class(s_maj)
    print(f"\n  The majority baseline gets {pct(s_maj['accuracy']).strip()} accuracy and sends 0 of "
          f"{s_maj['per_class']['sdr_queue']['actual']} hot leads to sales.")
    print("  If nurture were 90% of your inbound, this same do-nothing rule would score 90%")
    print("  while every hot lead waited in a nurture sequence.")

    # ------------------------------------------------------------------ 7
    step(7, "Cost-weighted errors", f"""
        Mistakes do not cost the same. Example weights (mine, set your own with sales):
        missed hot lead {E.COST_MISSED_HOT_LEAD}, hot lead sent to review first {E.COST_SLOW_HOT_LEAD},
        wasted SDR call {E.COST_WASTED_SDR_CALL}, any other wrong route {E.COST_OTHER_MISTAKE}. Lower cost is better.""")
    table([("majority baseline", s_maj), ("keyword rule", s_kw), ("simulated_v1", s_v1)])

    # ------------------------------------------------------------------ 8
    step(8, "Leakage: a field that gives the answer away", """
        LEAKAGE is when a classifier reads something that would not exist at the moment
        it has to decide. Here, lifecycle_stage and lead_status were set by an SDR
        AFTER qualifying each lead, and they came along in the export. A rule that reads
        lifecycle_stage looks brilliant. Then give it the record as it looked when the
        form arrived (every new lead is 'lead' / 'New').""")
    s_leak = E.score(dev, E.leaky_rule, view=lambda r: r)
    s_leak_now = E.score(dev, E.leaky_rule, view=E.at_submit_time)
    print(f"  leaky rule, export as-is          {frac(s_leak['correct'], 24)} ({pct(s_leak['accuracy']).strip()})")
    print(f"  leaky rule, record at submit time {frac(s_leak_now['correct'], 24)} ({pct(s_leak_now['accuracy']).strip()})")
    print("  The harness only ever shows classifiers model_view(row), which drops those fields.")

    # ------------------------------------------------------------------ 9
    step(9, "Tuning on the rows you score", """
        This is what tweaking a prompt or rule until 'the eval looks great' does, sped up.
        greedy_tune keeps adding the one 'message contains WORD -> route' rule that most
        raises DEV accuracy, then reports DEV accuracy. Watch which words it picks.""")
    rules, history, tuned = E.greedy_tune(dev)
    s_tuned_dev = E.score(dev, tuned)
    for i, ((tok, lab), acc) in enumerate(zip(reversed(rules), history[1:]), 1):
        print(f"  rule {i}: contains '{tok}' -> {lab:<13} dev accuracy {pct(acc).strip()}")
    print(f"\n  Tuned on dev, scored on dev: {frac(s_tuned_dev['correct'], 24)} ({pct(s_tuned_dev['accuracy']).strip()}).")
    print("  Words like 'and', 'are' and 'does' are not buying signals. They just happen to")
    print("  sit in the right dev rows. Step 10 shows what that is worth.")

    # ------------------------------------------------------------------ 10
    step(10, "The held-out set, scored once", """
        Every choice is now frozen. Check the lock, then score each method on the 24
        held-out rows it has never been tuned on.""")
    ok, _, _ = E.check_lock()
    if not ok:
        print("  Held-out file changed since it was locked. Refusing to score it.")
        return 2
    print("  lock check: unchanged. Scoring.\n")
    h_maj, h_kw = E.score(held, maj), E.score(held, E.keyword_rule)
    h_v1, h_tuned = E.score(held, E.simulated_v1), E.score(held, tuned)
    table([("majority baseline", h_maj), ("keyword rule", h_kw), ("simulated_v1", h_v1),
           ("word rules tuned on dev", h_tuned)])
    print("\n  dev vs held-out accuracy:")
    print(f"  simulated_v1             {pct(s_v1['accuracy'])} -> {pct(h_v1['accuracy'])}")
    print(f"  word rules tuned on dev  {pct(s_tuned_dev['accuracy'])} -> {pct(h_tuned['accuracy'])}")
    missed = [i for i, g, p in zip(h_v1["ids"], h_v1["gold"], h_v1["pred"]) if g == "sdr_queue" and p != g]
    print(f"\n  simulated_v1 missed hot leads: {', '.join(missed)}. H-01 asks for a walk-through")
    print("  without the usual words; H-02 is German and H-08 Portuguese, wording I never")
    print("  saw in dev. Finding that before customers do is what held-out is for.")

    # ------------------------------------------------------------------ 11
    step(11, "Small samples: how much one row moves the number", """
        24 rows is a small eval. One row is 1/24 of the score. The BOOTSTRAP resamples
        the 24 held-out results with replacement 2,000 times (fixed seed) and reports
        the middle 95% of the accuracies: a rough range, not a guarantee.""")
    hits = [g == p for g, p in zip(h_v1["gold"], h_v1["pred"])]
    lo, hi = E.bootstrap_interval(hits)
    n, c = len(hits), sum(hits)
    print(f"  simulated_v1 held-out: {c}/{n} = {pct(c / n).strip()}")
    print(f"  one row more or less:  {pct((c - 1) / n).strip()} to {pct((c + 1) / n).strip()}")
    print(f"  two rows either way:   {pct((c - 2) / n).strip()} to {pct((c + 2) / n).strip()}")
    print(f"  bootstrap 95% range:   {pct(lo).strip()} to {pct(hi).strip()}")
    print("  Two classifiers a few points apart on 24 rows may not be different at all.")

    # ------------------------------------------------------------------ 12
    step(12, "Regression check: a 'small' change", """
        A REGRESSION is something that used to work and now does not. Someone proposes
        simulated_v2: 'personal email addresses with buying words go to nurture', to cut
        wasted SDR calls. Before it ships, compare it with v1 row by row on dev. The gate
        blocks if any row that was right is now wrong.""")
    s_v2 = E.score(dev, E.simulated_v2)
    table([("simulated_v1 (current)", s_v1), ("simulated_v2 (proposed)", s_v2)])
    reg = E.regression_check(dev, E.simulated_v1, E.simulated_v2)
    print()
    for lid, o, nw, g in reg["fixed"]:
        print(f"  fixed  {lid}  {o} -> {nw} (gold {g})")
    for lid, o, nw, g in reg["broke"]:
        print(f"  broke  {lid}  {o} -> {nw} (gold {g})" + ("  HOT LEAD" if g == "sdr_queue" else ""))
    print(f"\n  Accuracy went up, {pct(s_v1['accuracy']).strip()} -> {pct(s_v2['accuracy']).strip()}. "
          f"Cost went up, {s_v1['cost']} -> {s_v2['cost']}.")
    print(f"  REGRESSION GATE: {reg['verdict']}. A founder on a Yahoo address is now in nurture.")

    methods = [("majority", maj), ("keyword_rule", E.keyword_rule), ("simulated_v1", E.simulated_v1),
               ("simulated_v2", E.simulated_v2), ("tuned_on_dev", tuned)]
    scores = {("dev", "majority"): s_maj, ("dev", "keyword_rule"): s_kw, ("dev", "simulated_v1"): s_v1,
              ("dev", "simulated_v2"): s_v2, ("dev", "tuned_on_dev"): s_tuned_dev,
              ("heldout", "majority"): h_maj, ("heldout", "keyword_rule"): h_kw,
              ("heldout", "simulated_v1"): h_v1, ("heldout", "tuned_on_dev"): h_tuned}
    write_outputs(dev, held, methods, scores)
    print("\n  Wrote output/lesson6_predictions.csv and output/lesson6_scores.csv")

    # ------------------------------------------------------------------ 13
    step(13, "Optional: real Claude through the same harness", """
        Skipped unless you pass --claude and set ANTHROPIC_API_KEY. Claude sees only
        model_view(row) (no lifecycle_stage, no lead_status, no gold label), returns
        JSON, and anything that is not one of the four routes becomes human_review.
        Same scoring, same lock check. It makes real, billed API calls.""")
    if not args.claude:
        print("  Skipped. Run: python lesson.py --claude  (after pip install -r requirements-optional.txt)")
        return 0
    try:
        clf = E.ClaudeClassifier()
    except (RuntimeError, ImportError) as exc:
        print(f"  Cannot run Claude: {exc}")
        return 1
    c_dev, c_held = E.score(dev, clf), E.score(held, clf)
    table([(f"{clf.name}, dev", c_dev), (f"{clf.name}, held-out", c_held)])
    print(f"\n  model calls {clf.calls}, invalid replies sent to review {clf.invalid}")
    write_outputs(dev, held, [("claude", clf)], {("dev", "claude"): c_dev, ("heldout", "claude"): c_held},
                  prefix="lesson6_claude")
    print("  Wrote output/lesson6_claude_predictions.csv and _scores.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
