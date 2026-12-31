"""Compare saved AI responses against reference answers, entirely offline."""

import argparse
import json
from pathlib import Path


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def invalid_number(token):
    raise ValueError(f"invalid JSON number: {token}")


def load_json(text):
    return json.loads(text, object_pairs_hook=unique_keys, parse_constant=invalid_number)


def canonical(value):
    # Keep true distinct from 1, and ignore object key order.
    return json.dumps(value, sort_keys=True, allow_nan=False)


def matches(answer, expected):
    if isinstance(expected, str):
        return " ".join(answer.split()).casefold() == " ".join(expected.split()).casefold()
    try:
        return canonical(load_json(answer)) == canonical(expected)
    except (ValueError, RecursionError):
        return False  # Invalid model output is a failed check, not a broken dataset.


def evaluate(cases):
    """Give each prompt equal weight, averaging repeat runs within that prompt."""
    if not isinstance(cases, list) or not cases:
        raise ValueError("expected a non-empty list of test cases")
    scores = {}
    for number, case in enumerate(cases, 1):
        where = f"case {number}"
        if not isinstance(case, dict) or set(case) != {"prompt", "expected", "responses"}:
            raise ValueError(f"{where}: provide prompt, expected and responses only")
        prompt, expected, responses = case["prompt"], case["expected"], case["responses"]
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"{where}: prompt must be non-empty text")
        has_text = isinstance(expected, str) and expected.strip()
        if not has_text and not isinstance(expected, (dict, list)):
            raise ValueError(f"{where}: expected must be non-empty text, an object or an array")
        canonical(expected)
        if not isinstance(responses, dict) or not responses or not all(map(str.strip, responses)):
            raise ValueError(f"{where}: provide responses labelled by model name")
        if number == 1:
            scores = {name: [] for name in responses}
        if responses.keys() != scores.keys():
            raise ValueError(f"{where}: include the same models as case 1 (use \"\" for a missed answer)")

        runs = None
        for name, answers in responses.items():
            if isinstance(answers, str):
                answers = [answers]
            if (not isinstance(answers, list) or not answers
                    or not all(isinstance(a, str) for a in answers)):
                raise ValueError(f"{where}, {name!r}: provide a string or a non-empty list of strings")
            if runs is not None and len(answers) != runs:
                raise ValueError(f"{where}: use the same number of runs for every model")
            runs = len(answers)
            passed = sum(matches(answer, expected) for answer in answers)
            scores[name].append({"case": number, "passed": passed, "runs": runs})

    report = []
    for name, checks in scores.items():
        rate = sum(c["passed"] / c["runs"] for c in checks) / len(checks)
        report.append({"model": name, "score": round(100 * rate, 2), "checks": checks})
    return sorted(report, key=lambda row: (-row["score"], row["model"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    example = Path(__file__).with_name("example.json")
    parser.add_argument("file", nargs="?", type=Path, default=example, help="JSON cases file")
    parser.add_argument("--json", action="store_true", help="print a machine-readable report")
    args = parser.parse_args()
    try:
        report = evaluate(load_json(args.file.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))

    if args.json:
        print(json.dumps(report, indent=2))
        return
    print("Score     Model    Cases to review (passed/runs)")
    for row in report:
        misses = [f"#{c['case']} ({c['passed']}/{c['runs']})" for c in row["checks"]
                  if c["passed"] < c["runs"]]
        print(f"{row['score']:6.2f}%   {row['model']}    {', '.join(misses) or '-'}")


if __name__ == "__main__":
    main()
