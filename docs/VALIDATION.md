# Local validation — 2026-12-01

Python 3.13, Linux, standard library unittest. GitHub DNS unavailable in the test container. The following files were reproduced locally and verified against the Git blob hashes in the PR tree:

| File | Git blob |
|---|---|
| tools/studio_tasks.py | c395e52c4432bfab0a555638f9d32c9ebbb33302 |
| tests/test_studio_tasks.py | 2d57f49a5436ea4f5eb334041ac2a9f070fc3d5d |
| tests/test_studio_scheduler.py | 799883081257bb996a7ceeeb49684bf99f2ae2e1 |
| tools/studio_checkpoint.py | 9ccf5037154fb02131749abc912fd2e1564b86a8 |
| tests/test_studio_checkpoint.py | a3e6fe0c6ff9f163797f31f33922628774c63e9e |
| tools/studio_context.py | 8b57d0bd441904fd8047f7d085e3e3911c3b8676 |
| tests/test_studio_context.py | d7281706a790054c5993aa1ca2dc1eee8f8e30d6 |
| tools/studio_pack.py | 1eb2258765cd97060665bc15d8f64aa59553daea |
| tests/test_studio_pack.py | 0e551605ec3e05e87ffec48f50aa25abb12f3ccb |
| tools/benchmark_context.py | 14b9fd64a16da910681854c46ee6254253904df5 |

Results: task lifecycle 7/7, scheduler 8/8, checkpoint 7/7, context search 4/4, context pack 8/8. Total: **34/34** local tests passed on blob-matched Python sources. The full repository checkout, director tests, real catalog against every shipped skill, native client integration, Windows/macOS and actual token benchmarks remain unverified.

Synthetic benchmark: 114795 baseline context characters, 8835 selected context characters, 92.30% reduction and 5/5 preselected markers present. This is a controlled manually curated fixture, not a real-world model or cost evaluation.

Reproduce with `python -m unittest discover -s tests -v` and `python -m tools.benchmark_context` from a complete checkout.
