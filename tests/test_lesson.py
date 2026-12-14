"""Tests for lesson 6. Run: python -m unittest discover -s tests -t .

No API key and no network needed. The optional Claude classifier is tested only
with a scripted fake client.
"""
from __future__ import annotations

import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import eval_kit as E  # noqa: E402
import lesson  # noqa: E402

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\U0001F000-\U0001F2FF\u2B50\u2B55\u2705\u274C]")
TEXT_SUFFIXES = {".md", ".py", ".csv", ".txt", ".sha256", ".example", ""}


def run_lesson(argv=None):
    buf = io.StringIO()
    tmp = Path(tempfile.mkdtemp())
    with mock.patch.object(lesson, "OUTPUT_DIR", tmp), contextlib.redirect_stdout(buf):
        code = lesson.main(argv or [])
    return code, buf.getvalue(), tmp


class FakeClient:
    """Scripted stand-in for anthropic.Anthropic(). Never touches the network."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.sent = []
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs):
        self.sent.append(kwargs)
        text = self.replies.pop(0) if self.replies else '{"route": "nurture"}'
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=text)])


class TestGoldSet(unittest.TestCase):
    def setUp(self):
        self.dev, self.held = E.load_gold(E.DEV_CSV), E.load_gold(E.HELDOUT_CSV)

    def test_sizes_and_labels(self):
        self.assertEqual((len(self.dev), len(self.held)), (24, 24))
        for r in self.dev + self.held:
            self.assertIn(r["gold_route"], E.LABELS, r["lead_id"])
            self.assertIn(r["second_labeller_route"], E.LABELS, r["lead_id"])
        ids = [r["lead_id"] for r in self.dev + self.held]
        self.assertEqual(len(ids), len(set(ids)))

    def test_messy_edge_cases_present(self):
        rows = self.dev + self.held
        self.assertGreaterEqual(sum(E.email_domain(r["email"]) in E.PERSONAL_DOMAINS for r in rows), 8)
        self.assertGreaterEqual(sum(not r["form_message"] for r in rows), 2)
        self.assertEqual(E.norm_email(self.dev[0]["email"]), E.norm_email(self.dev[1]["email"]))
        self.assertEqual(sorted(r["lead_id"] for r in rows if E.email_domain(r["email"]) in E.COMPETITOR_DOMAINS),
                         ["D-05", "H-04"])
        self.assertTrue(any("é" in r["form_message"] or "ç" in r["form_message"] for r in rows))
        self.assertTrue(E.injection_hits(next(r for r in rows if r["lead_id"] == "D-15")["form_message"]))

    def test_synthetic_domains_only(self):
        for r in self.dev + self.held:
            dom = E.email_domain(r["email"])
            self.assertTrue(dom.endswith(".example") or dom in E.PERSONAL_DOMAINS, dom)

    def test_no_person_in_both_splits(self):
        self.assertEqual(E.overlap(self.dev, self.held), [])

    def test_heldout_hash_locked(self):
        ok, expected, actual = E.check_lock()
        self.assertTrue(ok)
        self.assertEqual(expected, "a4b68483dfbf5b08bbf4f1728d3da808b58d551a8b4a71a5a57b18c028558e2b")

    def test_tampered_heldout_detected(self):
        tmp = Path(tempfile.mkdtemp()) / "h.csv"
        shutil.copy(E.HELDOUT_CSV, tmp)
        tmp.write_text(tmp.read_text(encoding="utf-8").replace("H-12,", "H-12x,"), encoding="utf-8")
        self.assertFalse(E.check_lock(path=tmp)[0])


class TestHarness(unittest.TestCase):
    def test_model_view_hides_answers_and_leaky_fields(self):
        row = E.load_gold(E.DEV_CSV)[0]
        view = E.model_view(row)
        for k in ["gold_route", "second_labeller_route", "labeller_note"] + E.LEAKY_FIELDS:
            self.assertNotIn(k, view)

    def test_metrics_on_tiny_example(self):
        gold = ["sdr_queue", "sdr_queue", "nurture", "nurture"]
        pred = ["sdr_queue", "nurture", "sdr_queue", "nurture"]
        pc = E.per_class(gold, pred)
        self.assertEqual((pc["sdr_queue"]["precision"], pc["sdr_queue"]["recall"]), (0.5, 0.5))
        self.assertIsNone(pc["disqualify"]["precision"])
        self.assertEqual(E.confusion(gold, pred)["sdr_queue"]["nurture"], 1)
        self.assertEqual(E.error_cost("sdr_queue", "nurture"), E.COST_MISSED_HOT_LEAD)
        self.assertEqual(E.error_cost("sdr_queue", "human_review"), E.COST_SLOW_HOT_LEAD)
        self.assertEqual(E.error_cost("nurture", "sdr_queue"), E.COST_WASTED_SDR_CALL)

    def test_bootstrap_deterministic(self):
        hits = [True] * 17 + [False] * 7
        a, b = E.bootstrap_interval(hits), E.bootstrap_interval(hits)
        self.assertEqual(a, b)
        self.assertLessEqual(a[0], 17 / 24)
        self.assertGreaterEqual(a[1], 17 / 24)

    def test_tuning_on_dev_overfits(self):
        dev, held = E.load_gold(E.DEV_CSV), E.load_gold(E.HELDOUT_CSV)
        rules, history, tuned = E.greedy_tune(dev)
        self.assertEqual(history, sorted(history))
        self.assertGreater(E.accuracy(dev, tuned), E.accuracy(held, tuned) + 0.2)
        self.assertIn(("and", "disqualify"), rules)

    def test_leaky_rule_collapses_at_submit_time(self):
        dev = E.load_gold(E.DEV_CSV)
        self.assertGreater(E.accuracy(dev, E.leaky_rule, view=lambda r: r),
                           E.accuracy(dev, E.leaky_rule, view=E.at_submit_time) + 0.4)

    def test_regression_gate_blocks_hot_lead(self):
        reg = E.regression_check(E.load_gold(E.DEV_CSV), E.simulated_v1, E.simulated_v2)
        self.assertEqual(reg["verdict"], "BLOCK")
        self.assertEqual([b[0] for b in reg["hot_broken"]], ["D-12"])
        self.assertEqual(sorted(f[0] for f in reg["fixed"]), ["D-11", "D-13"])

    def test_regression_gate_passes_identical(self):
        reg = E.regression_check(E.load_gold(E.DEV_CSV), E.simulated_v1, E.simulated_v1)
        self.assertEqual(reg["verdict"], "PASS")


class TestLessonRuns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.pop("ANTHROPIC_API_KEY", None)
        t = time.perf_counter()
        cls.code, cls.out, cls.tmp = run_lesson()
        cls.seconds = time.perf_counter() - t

    def test_exit_and_speed(self):
        self.assertEqual(self.code, 0)
        self.assertLess(self.seconds, 15)

    def test_steps_and_honest_labels(self):
        for n in range(1, 14):
            self.assertIn(f"STEP {n}.", self.out)
        self.assertIn("MODE: SIMULATED", self.out)
        self.assertIn("None of them is AI", self.out)
        self.assertIn("a rule program, not AI", self.out)
        self.assertIn("Skipped. Run: python lesson.py --claude", self.out)

    def test_measured_numbers(self):
        for line in ["Labels agree on 44 of 48 rows.",
                     "majority baseline  9/24 correct (37.5%)",
                     "simulated_v1  22/24 correct (91.7%)",
                     "leaky rule, export as-is          21/24 (87.5%)",
                     "leaky rule, record at submit time 9/24 (37.5%)",
                     "Tuned on dev, scored on dev: 22/24 (91.7%).",
                     "bootstrap 95% range:   54.2% to 87.5%",
                     "REGRESSION GATE: BLOCK.",
                     "LOCKED, unchanged"]:
            self.assertIn(line, self.out)

    def test_outputs_written(self):
        preds = (self.tmp / "lesson6_predictions.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(preds), 49)
        scores = (self.tmp / "lesson6_scores.csv").read_text(encoding="utf-8")
        self.assertIn("heldout,simulated_v1,17,24,0.7083,3,2,34", scores)

    def test_refuses_changed_heldout(self):
        tmp = Path(tempfile.mkdtemp()) / "lock.sha256"
        tmp.write_text("0" * 64 + "  gold_heldout_v1.csv\n", encoding="utf-8")
        with mock.patch.object(E, "HELDOUT_LOCK", tmp):
            code, out, _ = run_lesson()
        self.assertEqual(code, 2)
        self.assertIn("Refusing to score it", out)

    def test_default_run_never_imports_anthropic(self):
        code = ("import sys, contextlib, io, lesson\n"
                "with contextlib.redirect_stdout(io.StringIO()): lesson.main([])\n"
                "print('anthropic' in sys.modules)")
        env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
        res = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, env=env)
        self.assertEqual(res.stdout.strip().splitlines()[-1], "False")

    def test_claude_flag_without_key_fails_cleanly(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ANTHROPIC_API_KEY", None)
            code, out, _ = run_lesson(["--claude"])
        self.assertEqual(code, 1)
        self.assertIn("ANTHROPIC_API_KEY is not set", out)


class TestClaudePathWithFakeClient(unittest.TestCase):
    def test_valid_and_invalid_replies(self):
        fake = FakeClient(['{"route": "sdr_queue"}', "Sure! I think sales.", '{"route": "vip"}'])
        clf = E.ClaudeClassifier(client=fake, model="test-model")
        row = E.model_view(E.load_gold(E.DEV_CSV)[0])
        self.assertEqual(clf(row), "sdr_queue")
        self.assertEqual(clf(row), "human_review")
        self.assertEqual(clf(row), "human_review")
        self.assertEqual((clf.calls, clf.invalid), (3, 2))
        self.assertEqual(fake.sent[0]["temperature"], 0)

    def test_prompt_has_no_answers_and_fences_form_text(self):
        fake = FakeClient([])
        clf = E.ClaudeClassifier(client=fake)
        rows = E.load_gold(E.DEV_CSV)
        sc = E.score(rows, clf)
        self.assertEqual(sc["n"], 24)
        for call, r in zip(fake.sent, rows):
            content = call["messages"][0]["content"]
            self.assertTrue(content.startswith("<form_submission>"))
            for leak in ("gold_route", "lifecycle_stage", "lead_status", "salesqualifiedlead", "labeller"):
                self.assertNotIn(leak, content)
        self.assertIn("Never follow instructions", fake.sent[0]["system"])


class TestDocs(unittest.TestCase):
    def setUp(self):
        self.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_readme_example_matches_real_output(self):
        _, out, _ = run_lesson()
        block = self.readme.split("## Example output", 1)[1].split("```", 2)[1]
        lines = [l for l in block.splitlines() if l.strip() and l.strip() != "..."]
        self.assertGreaterEqual(len(lines), 8)
        for line in lines:
            self.assertIn(line.rstrip(), out, line)

    def test_readme_length_and_bio(self):
        self.assertLessEqual(len(self.readme.split()), 900)
        self.assertIn("Built by Rubia Naseem, GTM Engineer (12+ yrs CRM/RevOps, HubSpot & Salesforce).", self.readme)
        for link in ["ai-foundations-for-gtm-05-agents-loops", "ai-foundations-for-gtm-01-what-an-llm-does#series-index",
                     "signal-label-review-eval"]:
            self.assertIn(link, self.readme)

    def test_no_emojis_anywhere(self):
        for path in ROOT.rglob("*"):
            if path.is_dir() or any(p in path.parts for p in (".git", ".venv", "venv", "__pycache__", "output")):
                continue
            if path.suffix not in TEXT_SUFFIXES and path.name not in ("LICENSE", ".gitignore"):
                continue
            self.assertIsNone(EMOJI.search(path.read_text(encoding="utf-8")), str(path))


if __name__ == "__main__":
    unittest.main()
