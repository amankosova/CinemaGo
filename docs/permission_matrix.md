# CinemaGo — Permission Matrix

## 1. Overview

CinemaGo uses Django authentication and role-based access control to protect user accounts and administrative operations.

The system distinguishes three main access categories:

- Guest: An unauthenticated visitor.
- Registered User: An authenticated user without superuser privileges.
- Administrator: An authenticated user with `is_superuser=True`.

## 2. Permission Matrix

| Action | Guest | Registered User | Administrator |
|---|---|---|---|
| Browse movie catalogue | Yes | Yes | Yes |
| Search movies and cinemas | Yes | Yes | Yes |
| View movie details and showtimes | Yes | Yes | Yes |
| Register an account | Yes | — | — |
| Log in | Yes | — | — |
| Manage own profile | No | Yes | Yes |
| Change own password | No | Yes | Yes |
| Reserve seats | No | Yes | Yes |
| Complete demo payment | No | Yes | Yes |
| View own tickets and QR codes | No | Yes | Yes |
| Cancel own tickets | No | Yes | Yes |
| Access management dashboard | No | No | Yes |
| Manage movies | No | No | Yes |
| Manage genres | No | No | Yes |
| Manage cinemas | No | No | Yes |
| Manage halls | No | No | Yes |
| Manage showtimes | No | No | Yes |

## 3. Permission Implementation

The custom management panel uses the `@staff_required` decorator.

The decorator performs two checks:

1. The user must be authenticated through Django's `login_required`.
2. The user must have `is_superuser=True`.

Unauthenticated users are redirected to the login page.

Authenticated users without superuser privileges receive a 403 Forbidden response.

The `is_staff` flag alone does not grant access to the custom management panel.

## 4. Security Requirements

- Administrative CRUD operations must be restricted to authorized administrators.
- Users must only access their own reservations and tickets.
- Passwords must be stored securely using Django password hashing.
- Authentication must be required for booking and payment operations.
- Unauthorized access must be rejected.
- Login throttling must restrict repeated failed authentication attempts.

## 5. Code References

- `panel/decorators.py` — administrative access control.
- `panel/urls.py` — administrative CRUD routes.
- `panel/views.py` — management operations.
- `cinema/views.py` — catalogue and booking operations.
- `accounts/views.py` — authentication and profile management.
- `accounts/models.py` — login attempt tracking.

## 6. Planned Improvement

Additional separation of staff and superuser permissions is planned to provide more granular administrative access control.

## 7. Conclusion

CinemaGo separates public access, authenticated user operations and administrative management. The current custom management panel requires superuser privileges.
