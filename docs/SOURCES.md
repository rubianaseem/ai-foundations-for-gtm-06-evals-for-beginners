# Sources and credits

Quotes are copied word for word from the pages below, checked on 14 Dec 2026. No code or text was copied into this repo; the lesson, data and code are my own.

## Documentation and articles

- OpenAI, *Evaluation best practices*: https://platform.openai.com/docs/guides/evaluation-best-practices. Quoted in the README: "Vibe-based evals: Using 'it seems like it's working' as an evaluation strategy". Also lists "Biased design: Creating eval datasets that don't faithfully reproduce production traffic patterns", the idea behind `model_view()` and the leakage step.
- Google for Developers, *Machine Learning Crash Course: Classification: Accuracy, recall, precision, and related metrics* (CC BY 4.0): https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall. Quoted in the README: "would score 99% on accuracy, despite being useless". It also notes that metrics on very few positives are volatile, which step 11 shows with one-row swings.
- Anthropic, *Define success criteria and build evaluations*: https://docs.anthropic.com/en/docs/test-and-evaluate/develop-tests. Recommends criteria measured "on a held-out test set" with an improvement "over the current baseline", and evals that "mirror your real-world task distribution. Don't forget to factor in edge cases!"
- Hamel Husain, *Your AI Product Needs Evals* (29 Mar 2024): https://hamel.dev/blog/posts/evals/. "You are doing it wrong if you aren't looking at lots of data." His advice to start with simple labels and look at real traces shaped steps 1, 2 and 5.
- Anthropic, *Pricing*: https://platform.claude.com/docs/en/about-claude/pricing (Claude Haiku 4.5: $1 / $5 per million input / output tokens; batch $0.50 / $2.50), used in [DETAILS.md](DETAILS.md).

## Public X posts (read through the X API, 14 Dec 2026)

- @r33_vopono, 3 Dec 2026: https://x.com/r33_vopono/status/2128475845350363455. Quoted in the README (eval input differed from production input in an n8n lead-scoring flow).
- @humanitylabsai, 2 Dec 2026: https://x.com/humanitylabsai/status/2128266593863958810. "For GTM agents, the eval set should include disqualified leads, stalled deals, objections, and handoffs." Why the gold set has students, competitors, spam and a test row.
- @Hartdrawss, 20 Nov 2026: https://x.com/Hartdrawss/status/2123812493978145241. Lists "the evals that tell us when a model got worse" among the parts of client agent work that took the time. The idea behind step 12.

## Not covered

- LinkedIn: not covered.
- GitHub search for beginner eval repos turned up general LLM eval courses, none on GTM data; nothing was used from them.
