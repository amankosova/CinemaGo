# AI Usage Disclosure — CinemaGo

## 1. AI Tools Used
During the development, testing, and documentation of **CinemaGo**, team members used large language models (**Google Gemini** and **Claude**) as productivity assistants.

## 2. Areas Where AI Was Applied
- **Multilingual Content & Localization:** Assisting with translating UI strings (`locale/ru`, `locale/kk`) and drafting localized movie metadata (`cinema/data/movies_15_i18n.json`) across English, Russian, and Kazakh.
- **Automated Testing & Debugging:** Structuring edge-case test scenarios for Django `TestCase` (`accounts/tests.py`, `cinema/tests.py`, `panel/tests.py`) and Playwright frontend tests (`tests/test_frontend.py`), as well as diagnosing CSS overlay click-blocking issues.
- **Documentation & Diagrams:** Formatting Markdown documentation in `docs/` (`database_schema.md`, `permission_matrix.md`, `requirements_and_acceptance_criteria.md`).

## 3. Human Verification & Quality Control
All AI-generated suggestions were treated strictly as drafts and verified by the team before merging into `main`:
1. **Code Review:** Every model, view, decorator, and template was manually reviewed to ensure compliance with Django best practices and project security rules (no hard-coded secrets, proper CSRF and role-based access checks).
2. **Automated Test Execution:** Verified via `python manage.py test` (63 Django tests passing) and `pytest tests` (15 Playwright frontend tests passing).
3. **Manual Exploratory & Regression Testing:** Performed across desktop and mobile viewports in all three languages (EN/RU/KZ) and documented in `docs/exploratory_testing.md` and `docs/regression_results.md`.
