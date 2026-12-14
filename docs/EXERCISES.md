# Try it yourself

Answers are in [ANSWERS.md](ANSWERS.md). Try each one before you look. Undo each change before the next (`git checkout -- .` puts every file back).

1. **The tempting fix.** Step 10 shows simulated_v1 missed H-02 (German "Angebot") and H-08 (Portuguese "preço"). Add `"angebot"` and `"preco"` to `INTENT_WORDS` in `eval_kit.py` and rerun. What is the new held-out score? Why should you not put that number in a slide?
2. **Change what a mistake costs.** Set `COST_MISSED_HOT_LEAD = 1` in `eval_kit.py`. Which method has the lowest cost on dev now? On held-out? What does that tell you about who should choose the weights?
3. **More rows, same accuracy.** Pretend you had four times as many held-out rows with the same hit rate:

   ```bash
   python -c "import eval_kit as E; h=E.load_gold(E.HELDOUT_CSV); s=E.score(h,E.simulated_v1); hits=[g==p for g,p in zip(s['gold'],s['pred'])]; print(E.bootstrap_interval(hits), E.bootstrap_interval(hits*4))"
   ```

   How does the range change? What does that mean for "we improved by 4 points"?
4. **Would held-out have caught v2?** Run the regression check on the held-out rows instead of dev:

   ```bash
   python -c "import eval_kit as E; print(E.regression_check(E.load_gold(E.HELDOUT_CSV), E.simulated_v1, E.simulated_v2))"
   ```

   Which row breaks? Why is it still right to run the gate on dev first?
5. **Whose labels?** Score simulated_v1 against `second_labeller_route` instead of `gold_route`:

   ```bash
   python -c "import eval_kit as E; f=lambda p:[dict(r,gold_route=r['second_labeller_route']) for r in E.load_gold(p)]; print(E.score(f(E.DEV_CSV),E.simulated_v1)['correct'], E.score(f(E.HELDOUT_CSV),E.simulated_v1)['correct'])"
   ```

   The classifier did not change. Why did the score?
6. **Leakage on held-out.** Score `leaky_rule` on held-out with and without `at_submit_time`. Which hot lead does it miss even with the leak, and why?
7. **Break the lock.** Change one character in `data/gold_heldout_v1.csv` (for example a typo in a message) and run `python lesson.py`. What happens at step 10? How would you add a row properly?
8. **Stretch: per-route gate.** Change `regression_check` so it blocks only when a gold `sdr_queue` or `disqualify` row breaks, and passes with a warning for anything else. Add a test. Is that safer or riskier than blocking on any break?
