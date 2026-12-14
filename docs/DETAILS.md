# Details

## API cost assumptions

The default run makes no API calls and costs nothing. Only `--claude` calls a paid API.

I have no access to anyone's billing account, so these are assumptions, not measurements:

- **Measured from this repo:** the system prompt is 719 characters. With one form submission added, prompts average 1,089 characters (largest 1,159) across the 48 rows. At an assumed 4 characters per token, that is about 270 input tokens per row. Replies are a few tokens of JSON, capped at `max_tokens=50`.
- **Claude price:** Anthropic's pricing page ([platform.claude.com/docs/en/about-claude/pricing](https://platform.claude.com/docs/en/about-claude/pricing), checked 14 Dec 2026) lists Claude Haiku 4.5 at $1 per million input tokens and $5 per million output tokens, and $0.50 / $2.50 with the Batch API.
- **One `--claude` run (48 rows, dev plus held-out), Haiku 4.5:** about 48 x 270 = 13,000 input tokens ($0.013) and at most 48 x 50 = 2,400 output tokens ($0.012). About 2 to 3 US cents.
- **A real gold set of 500 rows, rerun on every prompt change, 20 changes:** about 10,000 calls, roughly 2.7 million input tokens ($2.70) and at most 500,000 output tokens ($2.50). Cheap, but the calls add up with every rerun, and every rerun on held-out spends its honesty.
- Prices and tokenizers change. Count tokens with your provider's tools and check the pricing page before relying on this.

## Stack-swap table

| This lesson uses | Swap for | What changes |
|---|---|---|
| `simulated_v1` (rule program) | Claude via `--claude`, or any model wrapped as `predict(row) -> route` | A real classifier; the harness, lock and gate stay the same |
| CSV gold sets | A Google Sheet or Airtable base exported to CSV, a warehouse table | Easier labelling by several people; keep the export versioned and hashed |
| `score()` in plain Python | promptfoo, OpenAI Evals, LangSmith or Langfuse datasets, Braintrust | Dashboards and history; check they report per-route recall and cost, not only one average |
| `regression_check()` | A CI job (GitHub Actions) that runs the eval on every pull request | The gate runs before every merge instead of when you remember |
| Example cost weights | Weights agreed with sales and marketing leadership | The ranking of methods can change (exercise 2) |
| `bootstrap_interval()` | A stats library, or simply more labelled rows | Tighter ranges come mostly from more rows |

## Customise for your stack

- **Your routes:** edit `LABELS`, the guide in `data/LABELLING_GUIDE.md` and `GUIDE_FOR_MODEL` together.
- **Your fields:** `INPUT_FIELDS` is the list of what exists at decision time. Put nothing there that a person fills in later. `LEAKY_FIELDS` documents the ones you excluded.
- **Your competitors and personal domains:** `COMPETITOR_DOMAINS`, `PERSONAL_DOMAINS`.
- **Your costs:** the four `COST_` constants.
- **Your gold set:** see SETUP.md section 4.

## How this runs today (and what production would add)

**Today:** 48 synthetic rows I wrote and labelled twice, a locked held-out file, four rule programs, a greedy tuner to show overfitting, scoring with per-route precision, recall and cost, a bootstrap range, a row-by-row regression gate, and an optional Claude path tested only with a fake client. It runs in under a second.

**What production would add:**

- **Real labels from real people.** Sample a few hundred recent submissions, have two people from sales and marketing label them by a written guide without seeing any model output, and adjudicate disagreements.
- **A held-out set that stays held out.** Keep a log of every time it is scored and why. Refresh it (as `_v2` with a new hash) when the inbound mix changes, for example a new market or a new form.
- **Production parity.** Build the eval input with the same code that builds the production input, so the eval scores what production will see.
- **Must-never-break rows.** A small fixed list of rows (founders on personal email, non-English buyers, injection text) that every change must pass.
- **Monitoring after launch.** Sample live predictions every week, label them, and compare with the held-out score. A drop usually means the inbound changed.
- **Human approval for routing changes.** Lesson 7 covers how a person signs off before a change goes live.
