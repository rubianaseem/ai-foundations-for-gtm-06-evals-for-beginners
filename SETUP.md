# Setup

## 1. Get the code and make a virtual environment

```bash
git clone https://github.com/rubianaseem/ai-foundations-for-gtm-06-evals-for-beginners.git
cd ai-foundations-for-gtm-06-evals-for-beginners
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Python 3.10 or newer. `requirements.txt` installs nothing; the core lesson uses only the standard library. A virtual environment is a private folder of Python packages so this project does not touch the rest of your machine.

## 2. Run the sample lesson

```bash
python lesson.py            # about 5 minutes to read; add --pause to stop between steps
python -m unittest discover -s tests -t .
```

No API key is needed. Every classifier in steps 1 to 12 is a rule program, and the output says so. The run takes under a second. The only files written are in `output/` on your machine:

- `lesson6_predictions.csv`: every dev and held-out row, its gold route and each method's prediction
- `lesson6_scores.csv`: correct, accuracy, missed hot leads, wasted SDR calls and cost per method and split

## 3. Optional: real Claude through the same harness (step 13)

```bash
pip install -r requirements-optional.txt
export ANTHROPIC_API_KEY=your-key-here     # never commit a key
python lesson.py --claude
```

- Claude sees only the form fields in `INPUT_FIELDS`, never the labels, notes, `lifecycle_stage` or `lead_status`. Results go to `output/lesson6_claude_*`.
- Default model `claude-haiku-4-5`; set `ANTHROPIC_MODEL` after checking Anthropic's current model list.
- Form fields are sent to Anthropic. With real data, check your company's data policy first.
- I tested this path only with a scripted fake client. I have not run it live for this lesson, so I do not know how Claude scores on these rows. Scoring it on held-out is fine because nothing is tuned on the result; if you then change the prompt because of held-out mistakes, held-out has become a dev set.

`.env.example` lists the variables, but the code reads real environment variables only.

## 4. Building your own gold set (read-only exports)

This repo has no HubSpot or Salesforce client on purpose.

**HubSpot.** Export recent form submissions or contacts created by forms to CSV (menu names change, so check HubSpot's knowledge base). Keep only what exists when the form arrives: email, first and last name, company, job title, country, employees and the message. Leave out lifecycle stage, lead status, owner and anything set later. If you build an API connector later, request read scopes only, such as `crm.objects.contacts.read`.

**Salesforce.** Use a Lead report export or Data Loader with a read-only integration user (Read, not Edit, on Lead). Leave out Status, Converted fields, Owner and Rating. Ask your Salesforce admin.

**Labelling.** Write your guide first. Sample a few hundred rows across months and sources. Have two people label independently without seeing any model output, then talk through the disagreements. Split into dev and held-out at random by person (not by row, so duplicates stay on one side), then:

```bash
sha256sum data/gold_heldout_v1.csv > data/heldout_v1.sha256
```

Mask or drop personal data you do not need, and do not commit real customer data to a public repo.

## 5. Extending it with an AI coding tool

Open the folder in Cursor, Claude Code, Codex CLI or Grok and ask in plain words, for example: "Add a must-never-break list of lead ids to regression_check, block if any of them changes, and add a test." Then run the tests yourself. Keep the rules: labels before outputs, the held-out file locked by hash, `model_view()` in front of every classifier, no CRM writes or sends.

## Troubleshooting

- **`python: command not found`**: use `python3`, or activate the virtual environment first.
- **`CHANGED, held-out scoring refused`**: the held-out CSV no longer matches its recorded hash. `git checkout -- data/gold_heldout_v1.csv` restores it. If you meant to change it, save a new version and record a new hash (see EXERCISES 7).
- **Characters look wrong (é, ç)**: the CSVs are UTF-8. Open them in a tool that reads UTF-8; Excel may need Data > From Text.
- **`Cannot run Claude: ANTHROPIC_API_KEY is not set`**: export the key in the same terminal session.
- **`ModuleNotFoundError: anthropic`**: `pip install -r requirements-optional.txt` inside the virtual environment.
- **Tests fail after you edit the data**: the tests check the measured numbers on purpose. Update them only when you meant to change the result.
