# Local validation — 2026-12-01

Python 3.13, Linux, standard library unittest. GitHub network DNS is unavailable in the test container. The following files were reproduced locally from connector-retrieved content and checked against the Git blob hashes before/after publication:

| File | Git blob |
|---|---|
| tools/studio_tasks.py | c395e52c4432bfab0a555638f9d32c9ebbb33302 |
| tests/test_studio_tasks.py | 2d57f49a5436ea4f5eb334041ac2a9f070fc3d5d |
| tests/test_studio_scheduler.py | 799883081257bb996a7ceeeb49684bf99f2ae2e1 |
| tools/studio_checkpoint.py | 9ccf5037154fb02131749abc912fd2e1564b86a8 |
| tests/test_studio_checkpoint.py | a3e6fe0c6ff9f163797f31f33922628774c63e9e |

Results: task lifecycle 7/7, scheduler 8/8, checkpoint 7/7; total 22 tests passed for these verified files. Four local context tests also passed but their source hashes were not reverified in this run, so they are not included in the verified total. The full repository checkout, director tests, native client integration, Windows/macOS and actual token benchmarks remain unverified.

Reproduce with `python -m unittest discover -s tests -v` from a complete checkout.
