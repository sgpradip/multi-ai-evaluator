# Multi-AI Evaluator

Compare answers you saved from different AI models against the same answer key.
See which prompts failed and how often each model got them right across repeated runs.

Runs offline with Python 3.10 or newer. No packages, network calls or API keys required.

## Run the demo

Download and extract the repository, then open a terminal in the extracted folder.

```sh
python evaluator.py
```

On Windows you can use `py` instead of `python`. On macOS or Linux try `python3`.

```text
Score     Model    Cases to review (passed/runs)
100.00%   Demo A    -
 66.67%   Demo B    #1 (0/1)
 50.00%   Demo C    #2 (0/1), #3 (1/2)
```

All demo responses are fictional. In case 2, Demo C returned the string `"3"`
where the answer key required the number `3`. In case 3, it answered correctly
once in two attempts.

## Compare your own answers

Copy [example.json](example.json) to a local file named `answers.json`.
Use the same prompts and conditions for each model. Decide the expected answers
before collecting responses. For example, a complete one-question file looks like this.

```json
[
  {
    "prompt": "What is 7 times 8? Return digits only.",
    "expected": "56",
    "responses": {
      "Model A": ["56", "56"],
      "Model B": ["56", "54"]
    }
  }
]
```

```sh
python evaluator.py answers.json
python evaluator.py answers.json --json > report.json
```

The first command prints scores of 100% and 50%. The second saves the per-case
counts as JSON. Case numbers start at 1 and follow the order in the input file.
Keep private prompts and model outputs out of public commits.

## Scoring rules

- **Text** — Use a string for the expected answer, including short numbers like
  `"56"`. The comparison ignores case and repeated whitespace. Punctuation and
  extra words count.
- **Structured output** — Use an object or array as the expected answer. Enter
  the model's raw JSON output as a string. Key order and formatting are ignored.
  Array order, letter case and value types matter. Invalid JSON or duplicate
  keys in an answer fail that run. Use strings for high-precision decimals.
- **Repeated runs** — Enter one string or a list of strings per model. Use the
  same model names in every case and equal run counts within each case.
  Record a missing answer as `""` so it counts as a failure.
- **Score** — Average the pass rates of all prompts, then multiply by 100.
  Each prompt has equal weight. A prompt repeated ten times carries the same
  weight as a prompt asked once.

Scores measure agreement with your references. They cannot establish whether
a reference is true, judge open-ended reasoning, or measure model speed.
Use different prompts to test different skills.

## Run the tests

```sh
python -m unittest -v
```

## License

[MIT](LICENSE)
