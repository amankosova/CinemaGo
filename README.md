
# CinemaGo — Movie Ticket Booking System

## Project Information

- **Lecture:** Tuesday, 17:00–20:00
- **Group:** 2 — Ticket Booking System
- **Team number:** 4
- **Project name:** CinemaGo

## Team Members and Contributions

| Student ID | GitHub username | My contribution |
|---|---|---|
| 24B031930 | auylyua | Data & Database |
| 25B031280 | zhumabayymagzhan | Testing, Analytics & Integration |
| 25B031148 | nazerke18 | Application & Development |
| 24B031643 | amankosova | Systems Analysis & Requirements |
| 24B031842 | kenzy-b | Architecture & Security |

## Project Overview

CinemaGo is a web-based movie ticket booking system. It allows users to browse movies, search for films, select cinemas and showtimes, choose seats, and book tickets online.

The system also provides user account management, demo payments, QR tickets, booking cancellation, and an administration panel.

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
| 5+ functions | Implemented | Authentication, booking, payment, QR tickets, profile management and cancellation |
| Multi-language | Implemented | English, Russian and Kazakh |
| Search | Implemented | Movie search and catalogue filtering |
| Admin panel | Implemented | Management of movies, cinemas, halls, genres and showtimes |

## User Roles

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

### 4. Apply database migrations

```powershell
python manage.py migrate
```

### 5. Load demo data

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
- `requirements.txt` — Python dependencies.
- `manage.py` — Django management commands.

## Project Documentation

- [Requirements and Acceptance Criteria](requirements_and_acceptance_criteria.md)
- [Use-Case Diagram](CinemaGo_Use_Case.png)
- [ER Diagram](er_diagram.png)
- [Database Schema](docs/database_schema.md)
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

Run all automated tests:

```powershell
python manage.py test
```

Run account-related tests:

```powershell
python manage.py test accounts
```

Latest account test results:

- Total tests: 18
- Passed: 18
- Failed: 0
- Execution time: 13.742 seconds
- System issues: 0

## Demo Data and Limitations

The application uses sample movie catalogue data for educational purposes. Demo data can be generated using the `seed_cinemago` command.

Payments and refunds are simulated. The system does not process real financial transactions.

Password recovery email delivery depends on the configured email backend.

The application is designed for classroom demonstration and is not intended for production deployment without additional security and reliability checks.

## AI Usage

AI tools were used to assist with development, debugging, documentation and testing. Generated suggestions were reviewed and adapted to the project requirements.

## Repository

https://github.com/amankosova/CinemaGo
