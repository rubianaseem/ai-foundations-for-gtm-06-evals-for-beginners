This project now lives in [ai-foundations-for-gtm](https://github.com/rubianaseem/ai-foundations-for-gtm/tree/main/06-evals-for-beginners). This repository is archived and kept for history.

# AI Foundations for GTM, Lesson 6: Evals for Beginners

**How to test an AI step honestly: a gold set, a baseline, a held-out set, and the ways a score can lie. Taught on messy inbound form submissions. About five minutes, no API key.**

Built by Rubia Naseem, GTM Engineer (12+ yrs CRM/RevOps, HubSpot & Salesforce).

Lesson 6 of 8 in my beginner series *AI foundations for GTM, RevOps and Marketing Ops*. Synthetic data. The "model" is a simulated rule program, not real AI.

## Why I made this

Lesson 2 classified inbound leads. The next question is "how good is it?", and the usual answer is one percentage from rows the builder already looked at.

OpenAI's eval guide lists the anti-pattern by name: "Vibe-based evals: Using 'it seems like it's working' as an evaluation strategy" ([evaluation best practices](https://platform.openai.com/docs/guides/evaluation-best-practices)). Google's crash course explains why one percentage misleads: on imbalanced data, a model that always predicts the common class "would score 99% on accuracy, despite being useless" ([accuracy, precision, recall](https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall)).

GTM builders hit it too. One n8n builder wrote that their lead-scoring "eval set gave the model full lead texts, production only passed id, name and price. Eval said 29 of 30 while prod scored a different input" ([post](https://x.com/r33_vopono/status/2128475845350363455)). This lesson shows the ways a number can flatter a classifier.

## What you'll learn

- What an **eval**, a **gold set** and a **labelling guide** are, and why labels come before outputs
- Why you start with a **baseline** (majority class, keyword rule)
- **Accuracy vs precision and recall**, the **confusion matrix**, and **cost-weighted errors** (a missed hot lead vs a wasted SDR call)
- **Dev vs held-out**, locked with a **SHA-256 hash**, and how **tuning on the rows you score** inflates the number
- **Leakage**, **label noise** and **small-sample** swings
- A **regression check** before a prompt or rule change ships

## Where each step runs

1. **GitHub** stores the code, the labelling guide and two versioned gold sets.
2. **Your terminal** (Mac Terminal or the Cursor terminal) runs `lesson.py`. No API key needed.
3. **Optional Claude** (step 13) classifies the same rows through the same scoring code, only with `--claude` and a key.
4. **Output** is two CSVs in `output/`. In real work, this is the report you check before a routing change goes live in HubSpot, Salesforce or n8n.
5. **No CRM writes, no sends.** There is no HubSpot, Salesforce or email client in this repo.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt   # nothing to install for the core lesson
python lesson.py                  # add --pause to stop between steps
python -m unittest discover -s tests -t .
```

## Example output (real run, simulated classifier, synthetic data)

```
  method                              correct  accuracy  missed hot  wasted calls  cost
  majority baseline                     10/24     41.7%           5             0    59
  keyword rule                          12/24     50.0%           3             5    39
  simulated_v1                          17/24     70.8%           3             2    34
  word rules tuned on dev               14/24     58.3%           3             1    37

  simulated_v1              91.7% ->  70.8%
  word rules tuned on dev   91.7% ->  58.3%
  ...
  bootstrap 95% range:   54.2% to 87.5%
  ...
  broke  D-12  sdr_queue -> nurture (gold sdr_queue)  HOT LEAD
  REGRESSION GATE: BLOCK. A founder on a Yahoo address is now in nurture.
```

Both scored 91.7% on the dev rows I built them on, then 70.8% and 58.3% on 24 locked held-out rows. The tuner's "rules" were words like "and" and "does". The proposed v2 raised dev accuracy to 95.8% while sending a hot lead to nurture, so the gate blocked it. I wrote the rows, labels and rules, so this shows the method, not real-world performance.

## Try it yourself

1. Add `"angebot"` and `"preco"` to `INTENT_WORDS` in `eval_kit.py`. The held-out score rises. Why should you not report it?
2. Set `COST_MISSED_HOT_LEAD = 1`. Which method looks best now?

Exercises: [docs/EXERCISES.md](docs/EXERCISES.md). Answers: [docs/ANSWERS.md](docs/ANSWERS.md).

## Common beginner mistakes

- **Labelling after seeing outputs.** You grade the model on its own answers.
- **No baseline.** 70% sounds good until a keyword rule gets 50% for free.
- **One accuracy number.** Check recall on the route that matters most.
- **Tuning on the test set.** Every look at held-out makes it a dev set.
- **Fields from the future.** Lifecycle stage and lead status are answers, not inputs.
- **Reading 2 points on 24 rows as progress.** One row here is 4.2 points.

More in [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md).

## Where you'll see this for real

- [signal-label-review-eval](https://github.com/rubianaseem/signal-label-review-eval): versioned labels, blind review, model vs rules.
- [forecast-evidence-reader-bench](https://github.com/rubianaseem/forecast-evidence-reader-bench): held-out evaluation with sealed phrasings.
- [call-transcript-evidence-gate](https://github.com/rubianaseem/call-transcript-evidence-gate): model readings count only after a person confirms.
- [consent-coverage-send-gate](https://github.com/rubianaseem/consent-coverage-send-gate): a hash-locked held-out set, scored once and logged.

## Series index

1. [What a language model actually does](https://github.com/rubianaseem/ai-foundations-for-gtm-01-what-an-llm-does)
2. [Prompts and structured output](https://github.com/rubianaseem/ai-foundations-for-gtm-02-prompts-structured-output)
3. [Tools and function calling](https://github.com/rubianaseem/ai-foundations-for-gtm-03-tools-function-calling)
4. [Embeddings and retrieval](https://github.com/rubianaseem/ai-foundations-for-gtm-04-embeddings-retrieval)
5. [Agents and loops](https://github.com/rubianaseem/ai-foundations-for-gtm-05-agents-loops)
6. Evals for beginners (this lesson)
7. [Guardrails and human approval](https://github.com/rubianaseem/ai-foundations-for-gtm-07-guardrails-human-approval)
8. [MCP for GTM](https://github.com/rubianaseem/ai-foundations-for-gtm-08-mcp-for-gtm)

Previous: [lesson 5](https://github.com/rubianaseem/ai-foundations-for-gtm-05-agents-loops). Next: [lesson 7, Guardrails and human approval](https://github.com/rubianaseem/ai-foundations-for-gtm-07-guardrails-human-approval). Series index: [lesson 1 README](https://github.com/rubianaseem/ai-foundations-for-gtm-01-what-an-llm-does#series-index).

## More

- [SETUP.md](SETUP.md): setup, your own gold set, optional Claude, troubleshooting
- [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md): line by line
- [docs/DETAILS.md](docs/DETAILS.md): costs, stack swaps, production gaps
- [docs/SOURCES.md](docs/SOURCES.md): sources and credits
