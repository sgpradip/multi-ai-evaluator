import json
import subprocess
import sys
import unittest
from pathlib import Path

from evaluator import evaluate, load_json, matches


def case(**responses):
    return {"prompt": "What is 2 + 2? Reply with digits only.",
            "expected": "4", "responses": responses}


class EvaluatorTests(unittest.TestCase):
    def test_text_normalization(self):
        self.assertTrue(matches("  NEW\n Delhi ", "New Delhi"))
        self.assertTrue(matches(" কলকাতা ", "কলকাতা"))

    def test_no_partial_credit_for_extra_text(self):
        self.assertFalse(matches("Not Canberra", "Canberra"))
        self.assertFalse(matches("40", "4"))

    def test_object_order(self):
        self.assertTrue(matches('{"b": 2, "a": 1}', {"a": 1, "b": 2}))

    def test_array_order_and_types(self):
        for answer in ('[2,1]', '[true,2]', '["1",2]'):
            self.assertFalse(matches(answer, [1, 2]))

    def test_invalid_generated_json_fails_only_that_answer(self):
        for answer in ('oops', '{"a":1,"a":1}', '{"a":NaN}', '{"a":1e999}'):
            self.assertFalse(matches(answer, {"a": 1}))

    def test_repeated_runs_do_not_overweight_one_case(self):
        report = evaluate([case(A=["4", "5"], B=["4", "4"]), case(A="4", B="")])
        self.assertEqual([(r["model"], r["score"]) for r in report], [("A", 75), ("B", 50)])
        self.assertEqual(report[0]["checks"][0], {"case": 1, "passed": 1, "runs": 2})

    def test_ties_sorted_by_name(self):
        self.assertEqual([r["model"] for r in evaluate([case(B="4", A="4")])], ["A", "B"])

    def test_missing_model_detected(self):
        with self.assertRaisesRegex(ValueError, "case 2"):
            evaluate([case(A="4", B="4"), case(A="4")])

    def test_unbalanced_run_counts(self):
        with self.assertRaisesRegex(ValueError, "same number"):
            evaluate([case(A=["4", "4"], B="4")])

    def test_invalid_data(self):
        for data in ([], [{}], [case()], [case(A=4)], [case(A=[])],
                     [dict(case(A=""), expected=" ")], [case(**{" ": "4"})]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                evaluate(data)

    def test_duplicate_model_name(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            load_json('{"A":"yes","A":"no"}')

    def test_cli_example(self):
        script = Path(__file__).with_name("evaluator.py")
        output = subprocess.check_output([sys.executable, str(script), "--json"])
        self.assertEqual([r["score"] for r in json.loads(output)], [100, 66.67, 50])


if __name__ == "__main__":
    unittest.main()
