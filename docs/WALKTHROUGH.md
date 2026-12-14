# Walkthrough

This goes through the code in the order the lesson runs. Two files matter: `eval_kit.py` (data loading, classifiers, scoring) and `lesson.py` (the numbered steps and printed explanations). Line numbers drift as you edit, so search for the names in bold.

## Words used here

- **Eval:** a repeatable test of an AI step: fixed rows, a fixed answer key, fixed scoring code.
- **Gold set:** rows with the correct answer written by a person, before seeing any output.
- **Labelling guide:** the written rules the person used, so a second person can check them.
- **Baseline:** the simplest thing that could work. The bar an AI step has to clear.
- **Dev set:** rows you look at while building. **Held-out set:** rows you score once, at the end.
- **Precision / recall:** of the rows sent to a route, how many belonged there / of the rows that belonged there, how many got there.
- **Confusion matrix:** a grid of gold route against predicted route.
- **Leakage:** an input that would not exist when the decision is made, often because it records the answer.
- **Regression:** something that used to be right and is now wrong.

## 1. Loading the gold set

```python
def load_gold(path):
    ...
    return [{k: clean(v) for k, v in r.items()} for r in rows]
```

- **`clean`** turns "N/A", "-", "n/a" and "unknown" into blanks, the same as lessons 1 to 5. Later code only asks "is it blank?".
- **`fold`** lowercases and strips accents, so "démo" matches "demo" and "preço" becomes "preco".
- The two CSVs are versioned (`_v1`). If the labels change, you make `_v2`, so old scores stay reproducible.

## 2. Label agreement

**`label_agreement`** compares `gold_route` with `second_labeller_route` and returns the rows that differ. Step 2 prints the four. They are kept in the data on purpose: a disagreement is information about the task, not an error to tidy away.

## 3. The lock

```python
def check_lock(path=None, lock=None):
    expected, actual = locked_hash(lock), sha256_file(path or HELDOUT_CSV)
    return expected == actual, expected, actual
```

- **`sha256_file`** hashes the file's exact bytes. Any change, even one space, gives a different hash.
- `data/heldout_v1.sha256` was written with `sha256sum` before any classifier existed.
- Step 10 calls `check_lock()` again and returns exit code 2 if it fails. The test `test_refuses_changed_heldout` proves that.
- **`overlap`** checks that no email address appears in both sets. A person in both would let dev answers leak into held-out.

## 4. The classifiers (all rule programs)

- **`majority_baseline(train)`** counts gold routes in dev and always returns the most common one (`nurture`).
- **`keyword_rule`** is "message contains" matching, the way many form tools do it. Note that `"demo" in "demonstrated"` is true, which is why H-12 goes to sales.
- **`simulated_v1`** stands in for the model. In order: injection phrases go to review, competitor domains and student, job and spam words are disqualified, a test row is disqualified, an empty message goes to review, buying words with no company go to review, buying words with a company go to sales, everything else is nurture. **`has_any`** uses `\b` word boundaries, so "demonstrated" does not match "demo".
- **`simulated_v2`** is v1 plus one change: personal email plus buying words becomes nurture.
- **`leaky_rule`** reads `lifecycle_stage`. **`at_submit_time`** resets it to "lead" / "New", which is what a brand-new form submission looks like.

## 5. What a classifier is allowed to see

```python
INPUT_FIELDS = ["lead_id", "submitted_at", "first_name", "last_name", "email", "company",
                "job_title", "country", "employees", "form_message"]

def model_view(row):
    return {k: row.get(k, "") for k in INPUT_FIELDS}
```

Every scoring function passes rows through **`model_view`** unless you deliberately pass another `view` (only step 8 does, to show leakage). Gold labels, notes, `lifecycle_stage` and `lead_status` never reach a classifier, including Claude.

## 6. Scoring

- **`score(rows, predict)`** returns correct count, accuracy, predictions, the confusion matrix, per-route precision and recall, missed hot leads, wasted SDR calls and total cost.
- **`per_class`** returns `None` for precision when nothing was sent to a route (you cannot divide by zero). The lesson prints `n/a`.
- **`error_cost(gold, pred)`** applies the four example weights at the top of `eval_kit.py`. A hot lead sent to review costs less than one sent to nurture, because a person will still see it.

## 7. The tuner

```python
for tok in vocab:
    for label in LABELS:
        cand = [(tok, label)] + rules
        acc = accuracy(rows, make_token_rules(cand, default))
```

**`greedy_tune`** tries every word in the dev messages with every route, keeps the one rule that most raises dev accuracy, and repeats until nothing helps. Ties break alphabetically, so the run is identical every time. It is crude, but it is what happens when someone edits a prompt over and over until the same 24 rows look right.

## 8. Uncertainty

**`bootstrap_interval(hits)`** draws 24 rows with replacement from the 24 held-out results, 2,000 times, with `random.Random(6)` so the output never changes. The 2.5th and 97.5th percentiles are the printed range. It is a rough guide for small samples, not a guarantee, and it assumes your rows are like the rows you will see next.

## 9. The regression gate

**`regression_check(rows, old, new)`** runs both versions on every row and lists rows that were fixed and rows that broke. Any break means `BLOCK`. `hot_broken` lists the broken rows whose gold route is `sdr_queue`, so you can see the costly ones first.

## 10. The optional Claude path

- **`ClaudeClassifier`** imports `anthropic` only inside `__init__`, and only when no client is passed in. The default run never imports it (a test checks).
- The system prompt is a short version of the labelling guide and says form fields are data. The row goes inside `<form_submission>` tags as JSON.
- `temperature=0` and `max_tokens=50`. Anything that is not valid JSON with one of the four routes becomes `human_review` and is counted in `invalid`.
- It goes through the same `score()` and the same lock check. Tests use a scripted fake client; I have not run it live for this lesson.

## 11. lesson.py

`step()` prints the numbered header and explanation. `table()`, `print_confusion()` and `print_per_class()` format results. `write_outputs()` writes `output/lesson6_predictions.csv` (every row, every method) and `output/lesson6_scores.csv`. `--pause` waits for Enter between steps.
