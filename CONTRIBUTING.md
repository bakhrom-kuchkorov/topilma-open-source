# Contributing to TOPILMA Matcher

The goal is to build reusable and explainable lost-and-found matching tools.

1. Open a GitHub issue describing the proposed change or reproducible bug.
2. Create a branch and keep changes focused.
3. Use synthetic, non-identifying reports in examples and tests.
4. Add regression tests and run `python -m unittest discover -s tests -v`.
5. Open a pull request explaining the behavior, limitations and any scoring or vocabulary changes.

For vocabulary contributions, include a canonical English label, exact Uzbek (Latin and/or Cyrillic) or Russian variants, and a test that checks normalization without accidentally conflating distinct item categories. Vocabulary entries should avoid personal names and identifying document numbers.

Do not submit private report data, credentials, API keys, or identity documents in issues, commits or pull requests. If a defect involves sensitive data, reproduce it with synthetic inputs instead.

Contributions are made under the repository's Apache-2.0 license.
