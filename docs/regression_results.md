# Regression test results — 2026-12-01

Environment: macOS arm64, Python 3.12.16, Django 5.2.19, pytest 9.2.0, Playwright 1.65.2, Chromium 159.0.8154.6 (build 1255). Commands used the existing `.venv`; no dependencies were installed.

| Suite and command | Total | Passed | Failed | Skipped | Errors | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Django, previous regression run: `.venv/bin/python manage.py test --verbosity 2` | 53 | 53 | 0 | 0 | 0 | Exit 0; `OK` (5.539s) |
| Playwright, current full run: `.venv/bin/python -m pytest -v tests` | 20 | 19 | 1 | 0 | 0 | Exit 1 (19.92s) |

The current Playwright failure is in [the original frontend tests](../tests/test_frontend.py):

| Test | Observed failure cause |
| --- | --- |
| `test_tc09_movie_details_page` | The Qudiret poster click times out because the `.movie-preview` overlay intercepts pointer events. |

**Outdated assertions corrected:** TC04 and TC07 now locate the search input by its current `Search` label. TC08 uses the same label and checks both zero movie cards and the current `No results found. Try another search.` message. TC12 still verifies the registered username and email, using the current `.my-profile-info` section. All four pass in the full run. TC09 and application code were not changed.

**Fixture conflict resolved in an earlier change:** the previous combined run had 10 passed, 5 failed, and 5 setup errors. Playwright reported `It looks like you are using Playwright Sync API inside the asyncio loop` when [test_user_flows.py](../tests/test_user_flows.py) initialized a second session browser fixture. The new file shares the original suite's browser during combined collection. The current combined run has no setup errors; all five new tests pass.

Before the fixture fix, the files were run separately to distinguish the original test failures from the combined-run setup errors:

| Playwright file and command | Total | Passed | Failed | Skipped | Errors | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `.venv/bin/python -m pytest -v tests/test_frontend.py` | 15 | 10 | 5 | 0 | 0 | Exit 1 (50.50s); same five failures |
| `.venv/bin/python -m pytest -v tests/test_user_flows.py` | 5 | 5 | 0 | 0 | 0 | Exit 0 (4.46s) |

**Comparison with stated Django baseline:** the previous run had 37 tests and 28 failures; this run has 53 tests and 0 failures, a change of +16 discovered tests and −28 failures. The previous per-test output was not provided, so individual baseline failures cannot be matched to current tests. The supplied defence-note screenshot documents a separate earlier run of the five new Playwright tests, all passing.

For the current assertion update, only TC04, TC07, TC08, and TC12 in [test_frontend.py](../tests/test_frontend.py) and this report were modified. Application source and dependencies were not changed.
