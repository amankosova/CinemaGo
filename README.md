
# CinemaGo — Movie Ticket Booking System

## Project Information

- **Lecture:** Tuesday, 17:00–20:00
- **Group:** 2 — Ticket Booking System
- **Team number:** 4
- **Project name:** CinemaGo

## Team Members and Contributions

| Student ID | GitHub username | My contribution |
|---|---|---|
| 24B031930 | auylyua | Database management, cinema and showtime integration, localization, trailers and mobile interface. |
| 25B031280 | zhumabayymagzhan | Automated testing, system integration, security validation and deployment. |
| 25B031148 | nazerke18 | Movie catalogue, booking, demo payment, QR tickets, cancellation, profile editing and password management. |
| 24B031643 | amankosova | Functional requirements, business rules, acceptance criteria, diagrams, database documentation, profile design, 2GIS integration, multi-entity search and frontend testing. |
| 24B031842 | kenzy-b | System architecture, authentication, authorization, administrator permissions and security testing. |

## Project Overview

CinemaGo is a web-based movie ticket booking system. It allows users to browse movies, search for films, select cinemas and showtimes, choose seats, and book tickets online.

The system also provides user account management, demo payments, QR tickets, booking cancellation, and an administration panel.
## Aim & Objectives

### Aim
Develop a responsive cinema booking system with search across two entity types, a 10-minute seat hold, demo payment and QR tickets, three interface languages (EN/RU/KZ), and protected CRUD for five catalogue entities.

### Objectives
1. **Accounts:** Enable users to register, log in, reset passwords, and manage or delete their profiles.
2. **Search:** Provide accurate search across movies and cinemas with genre/cinema filtering and sorting.
3. **Booking:** Allow users to select seats interactively, hold reservations for 10 minutes, complete demo payments, and receive verifiable QR tickets.
4. **Localization:** Support seamless switching between English (EN), Russian (RU), and Kazakh (KK) across desktop and mobile layouts.
5. **Administration:** Deliver a role-protected management panel (`/panel/`) with full CRUD operations for five catalogue entities (Movies, Genres, Cinemas, Halls, Showtimes).

## Competitive Analysis

Comparison of **CinemaGo** with three real cinema ticketing services operating in Kazakhstan (accessed 7 Dec 2026):

| Criteria | CinemaGo | Ticketon (`ticketon.kz`) | Kinopark (`kinopark.kz`) | Kino.kz (`kino.kz`) |
|---|---|---|---|---|
| **Cinema coverage** | Multiple cinemas | Multiple cinemas | Own chain only | Multiple cinemas |
| **Film catalogue** | Yes | Yes | Yes | Yes |
| **Showtime data** | Demo / seed data | Real | Real | Real |
| **Ticketing** | Simulated payment + 10-min seat hold + QR | Commercial | Commercial | Commercial |
| **Languages** | EN / RU / KK | RU / KK / EN | RU / KK / EN | RU / KK |
| **Project source** | Public GitHub (transparent educational project) | Proprietary | Proprietary | Proprietary |

**Positioning:** A transparent, ad-free, educational booking system with a custom role-protected admin interface.

## SWOT Analysis

| Strengths | Weaknesses |
|---|---|
| • Full 3-language support (EN / RU / KK)<br>• Dual-entity search (movies & cinemas)<br>• 10-minute seat hold & QR ticket verification<br>• Clean responsive UI & custom `/panel/` admin<br>• Concurrency-safe seat reservation validated by automated tests | • Simulated demo payments instead of live bank acquiring<br>• Static demo showtime schedules<br>• Limited initial movie catalogue (15 seeded films) |

| Opportunities | Threats |
|---|---|
| • Partnerships with local cinemas for live schedule APIs<br>• Integration with real payment gateways (e.g., Kaspi/Stripe)<br>• Native mobile app or Telegram mini-app wrapper | • High competition from established aggregators<br>• Brute-force or unauthorized admin access attempts |

**Strategic Decision:** Prioritize reliable seat reservations (database uniqueness + expiration checks), strict role-based access control, environment-based secret configuration, and consistent 3-language localization before adding commercial payment integrations.

## Live Demo

https://cinemago.pythonanywhere.com/

## Technologies

- Python
- Django
- SQLite
- HTML
- CSS
- JavaScript
- Git and GitHub

## Main Functions

1. User registration, login and logout.
2. Movie catalogue and movie details.
3. Movie search and filtering.
4. Cinema and showtime selection.
5. Interactive seat selection.
6. Ticket booking and confirmation.
7. Demo payment and payment timer.
8. QR ticket generation.
9. Booking history and ticket cancellation.
10. Ticket refund.
11. Profile editing.
12. Account deletion and confirmation.
13. Password change.
14. Password recovery.

## End-term Demo Components

| Component | Status | Description |
|---|---|---|
| 5+ functions | Implemented | Authentication, booking, payment, QR tickets, profile management and cancellation. |
| Multi-language | Implemented with minor limitations | English, Russian and Kazakh. Consistent UI translation across English (EN), Russian (RU), and Kazakh (KK), including checkout, payment messages, reservation countdown, ticket statuses, and error notifications. |
| Search | Implemented | Search by movie title and cinema name, genre and cinema filtering, and sorting. |
| Admin panel | Implemented | Create, read, update and delete movies, cinemas, halls, genres and showtimes. |

### Guest

- Browse movies.
- Search and filter movies.
- View movie details and showtimes.
- Register or log in.

### Registered User

- Select seats and book tickets.
- Complete demo payments.
- View QR tickets and booking history.
- Cancel bookings.
- Edit profile information.
- Change or reset password.
- Delete account.

### Administrator

- Manage movies.
- Manage cinemas and halls.
- Manage genres.
- Manage showtimes.
- Access the protected administration panel.

## How to Run the Project

### 1. Clone the repository

```powershell
git clone https://github.com/amankosova/CinemaGo.git
cd CinemaGo
```

### 2. Create a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3.1. Configure environment variables

Copy `.env.example` to `.env` (or rely on the automatic in-memory fallback key for local development):

```powershell
copy .env.example .env
```


### 4. Apply database migrations

```powershell
python manage.py migrate
```

### 5. Load demo data locally

The seed command populates the local SQLite database and copies source posters from `posters/` to `media/posters/`.

```powershell
python manage.py seed_cinemago
```

### 6. Create an administrator account

```powershell
python manage.py createsuperuser
```

### 7. Check and run the application

```powershell
python manage.py check
python manage.py runserver
```

Open the application:

- Movie catalogue: http://127.0.0.1:8000/movies/
- Registration: http://127.0.0.1:8000/accounts/register/
- Management panel: http://127.0.0.1:8000/panel/

## Project Structure

- `accounts/` — authentication and profile management.
- `cinema/` — movies, showtimes, bookings, payments and tickets.
- `panel/` — administration and catalogue management.
- `config/` — Django project configuration.
- `templates/` — HTML templates.
- `static/` — CSS and JavaScript files.
- `locale/` — language translations.
- `posters/` — movie poster assets.
- `docs/` — project documentation.
- `tests/` — automated tests.
- `.env.example` — environment variables template.
- `AI_USAGE.md` — disclosure of AI tools and human verification workflow.
- `requirements.txt` — Python dependencies.
- `manage.py` — Django management commands.

## Project Documentation

- [Requirements and Acceptance Criteria](docs/requirements_and_acceptance_criteria.md)
- [Use-Case Diagram](docs/CinemaGo_Use_Case.png)
- [ER Diagram](docs/er_diagram.png)
- [Database Schema](docs/database_schema.md)
- [Database Evidence](docs/database_evidence.txt)
- [Film Details in Russian, English and Kazakh](docs/FILM_DETAILS_RU_EN_KZ.md)
- [Permission Matrix](docs/permission_matrix.md)
- [Acceptance Checklist](docs/acceptance_checklist.md)
- [Exploratory Testing](docs/exploratory_testing.md)
- [Regression Results](docs/regression_results.md)

## Security

- Django password hashing.
- Role-based access control.
- Login-attempt throttling.
- Protected administration panel.
- CSRF protection.
- Account deletion confirmation.
- Password recovery through Django authentication.

Passwords, API keys and private credentials must not be committed to the repository.

## Testing

Run Django automated tests:

```powershell
python manage.py test
```

Run account-related tests:

```powershell
python manage.py test accounts
```

Run frontend tests:

```powershell
python -m pip install pytest playwright
python -m playwright install chromium
python -m pytest tests -q
```

### Recorded Test Results

| Test | Passed | Failed | Execution time |
|---|---|---|---|
| Django automated tests | 57 | 0 | 57.488 seconds |
| Account-related tests | 18 | 0 | 13.742 seconds |
| Playwright frontend tests | 15 | 0 | 19.24 seconds |

Account-related tests are reported separately and are not added to the total Django test count.

### Bug Fix

During frontend testing, the movie preview overlay blocked poster clicks. The CSS was corrected using `pointer-events: none`.

After the fix, all 15 frontend tests passed.

[Bug fix commit](https://github.com/amankosova/CinemaGo/commit/085830f)

## Demo Data and Limitations

The application uses sample movie catalogue data for educational purposes. Demo data can be generated using the `seed_cinemago` command.

Payments and refunds are simulated. The system does not process real financial transactions.

Password recovery email delivery depends on the configured email backend.

The application is designed for classroom demonstration and is not intended for production deployment without additional security and reliability checks.

## AI Usage

AI tools were used to assist with software development, system analysis, documentation, debugging and automated testing.

The team reviewed AI-generated suggestions, adapted them to the project requirements, corrected errors and verified functionality through manual and automated testing.

## Repository

https://github.com/amankosova/CinemaGo
