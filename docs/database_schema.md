# CinemaGo — Database Schema

## 1. Overview

CinemaGo is a web-based cinema ticket booking system developed using Django and SQLite.

The database supports user authentication, multilingual movie information, cinema management, showtimes, seat reservations, demo payments and ticket management.

The system contains 11 core entities and association tables.

## 2. Database Tables

### 2.1 User (auth_user)

Stores user accounts and authentication information.

| Field | Data Type | Description |
|---|---|---|
| id | Primary Key | Unique user identifier |
| username | VARCHAR(150) | Unique username |
| email | VARCHAR(254) | Email address |
| password | VARCHAR(128) | Hashed password |
| first_name | VARCHAR(150) | First name |
| last_name | VARCHAR(150) | Last name |
| is_staff | Boolean | Staff permission flag |
| is_superuser | Boolean | Superuser permission flag |
| is_active | Boolean | Account status |
| date_joined | DateTime | Registration date |
| last_login | DateTime | Last login time |

### 2.2 Genre

Stores movie categories in three languages.

| Field | Data Type | Description |
|---|---|---|
| id | Primary Key | Unique genre identifier |
| name_en | VARCHAR(60) | English genre name |
| name_ru | VARCHAR(60) | Russian genre name |
| name_kk | VARCHAR(60) | Kazakh genre name |

### 2.3 Movie

Stores movie information and multilingual content.

| Field | Data Type | Description |
|---|---|---|
| id | Primary Key | Unique movie identifier |
| title_en | VARCHAR(150) | English title |
| title_ru | VARCHAR(150) | Russian title |
| title_kk | VARCHAR(150) | Kazakh title |
| description_en | TEXT | English description |
| description_ru | TEXT | Russian description |
| description_kk | TEXT | Kazakh description |
| director | VARCHAR(250) | Movie director |
| main_cast | TEXT | Main actors |
| country | VARCHAR(100) | Country of production |
| age_rating | VARCHAR(10) | Age classification |
| genre_id | Foreign Key | Optional primary genre |
| duration | Positive Integer | Duration in minutes |
| year | Positive Integer | Release year |
| poster | ImageField | Movie poster path |
| trailer_url | VARCHAR(500) | Official YouTube trailer URL |

The Movie model also contains a many-to-many relationship with Genre through the genres field.

### 2.4 Movie_Genres

Automatically generated association table for the many-to-many relationship between Movie and Genre.

| Field | Data Type | Description |
|---|---|---|
| id | Primary Key | Unique relationship identifier |
| movie_id | Foreign Key | References Movie |
| genre_id | Foreign Key | References Genre |

### 2.5 Cinema

Stores cinema information and multilingual locations.

| Field | Data Type | Description |
|---|---|---|
| id | Primary Key | Unique cinema identifier |
| name | VARCHAR(100) | Cinema name |
| city_en | VARCHAR(60) | English city name |
| city_ru | VARCHAR(60) | Russian city name |
| city_kk | VARCHAR(60) | Kazakh city name |
| address_en | VARCHAR(200) | English address |
| address_ru | VARCHAR(200) | Russian address |
| address_kk | VARCHAR(200) | Kazakh address |

### 2.6 Hall

Stores cinema halls and their seating configurations.

| Field | Data Type | Description |
|---|---|---|
| id | Primary Key | Unique hall identifier |
| cinema_id | Foreign Key | References Cinema |
| name | VARCHAR(60) | Hall name |
| rows_count | Positive Integer | Number of rows, from 1 to 26 |
| seats_per_row | Positive Integer | Seats per row, from 1 to 30 |

### 2.7 Seat

Stores individual seats inside cinema halls.

| Field | Data Type | Description |
|---|---|---|
| id | Primary Key | Unique seat identifier |
| hall_id | Foreign Key | References Hall |
| row | Positive Integer | Seat row |
| number | Positive Integer | Seat number |

Unique constraint: hall_id, row, number.

This constraint prevents duplicate seat positions within the same hall.

### 2.8 Showtime

Stores scheduled movie screenings.

| Field | Data Type | Description |
|---|---|---|
| id | Primary Key | Unique showtime identifier |
| movie_id | Foreign Key | References Movie |
| hall_id | Foreign Key | References Hall |
| starts_at | DateTime | Screening start time |
| price | Positive Integer | Ticket price in KZT |

The cinema is determined through the associated hall.

### 2.9 Reservation

Stores temporary seat reservations and demo payment information.

| Field | Data Type | Description |
|---|---|---|
| id | UUID Primary Key | Unique reservation identifier |
| user_id | Foreign Key | References User |
| showtime_id | Foreign Key | References Showtime |
| created_at | DateTime | Reservation creation time |
| expires_at | DateTime | Reservation expiration time |
| status | VARCHAR(12) | Pending, paid, expired or cancelled |
| payment_method | VARCHAR(12) | Demo card or demo QR |
| paid_at | DateTime | Payment completion time |

The reservation total is calculated from the prices of its associated tickets.

Payment information is stored in Reservation. A separate Payment table is not required by the current implementation.

### 2.10 Ticket

Stores individual cinema tickets.

| Field | Data Type | Description |
|---|---|---|
| id | Primary Key | Unique ticket identifier |
| user_id | Foreign Key | References User |
| reservation_id | Foreign Key | Optional reference to Reservation |
| showtime_id | Foreign Key | References Showtime |
| seat_id | Foreign Key | References Seat |
| status | VARCHAR(10) | Pending, booked, cancelled or refunded |
| price | Positive Integer | Ticket price in KZT |
| code | VARCHAR(6) | Generated ticket code |
| created_at | DateTime | Ticket creation time |

The conditional unique constraint one_active_ticket_per_seat prevents multiple active tickets for the same seat and showtime.

### 2.11 LoginAttempt

Stores persistent login throttling information.

| Field | Data Type | Description |
|---|---|---|
| key | VARCHAR(64), Primary Key | Login attempt identifier |
| failed_count | Positive Small Integer | Number of failed login attempts |
| locked_until | DateTime | Account access restriction expiration |
| updated_at | DateTime | Last update time |

## 3. Entity Relationships

| Parent Entity | Related Entity | Relationship |
|---|---|---|
| Genre | Movie | One-to-Many (optional primary genre) |
| Movie | Genre | Many-to-Many |
| Cinema | Hall | One-to-Many |
| Hall | Seat | One-to-Many |
| Hall | Showtime | One-to-Many |
| Movie | Showtime | One-to-Many |
| User | Reservation | One-to-Many |
| User | Ticket | One-to-Many |
| Showtime | Reservation | One-to-Many |
| Showtime | Ticket | One-to-Many |
| Reservation | Ticket | One-to-Many |
| Seat | Ticket | One-to-Many |

LoginAttempt is an independent model used for authentication security.

## 4. Database Constraints and Data Integrity

The database uses the following mechanisms to maintain data integrity:

- Primary keys uniquely identify records.
- Foreign keys connect related entities.
- Unique constraints prevent duplicate seat positions and duplicate active tickets.
- Hall field validators restrict the number of rows and seats per row.
- CASCADE and SET_NULL deletion rules maintain relationships between records.
- Django authentication stores hashed passwords rather than plain-text passwords.

## 5. Overbooking Protection

CinemaGo uses a conditional database uniqueness constraint on the Showtime and Seat fields.

Only one ticket with pending or booked status can exist for the same seat and showtime.

Cancelled and refunded tickets do not block new active tickets.

Expired reservations are processed by the expire_reservations function, which cancels associated pending tickets and marks the reservation as expired within a database transaction.

Additional concurrent booking and transaction reliability testing is planned before the final examination.

## 6. Multilingual Data Support

Movie titles, descriptions, genre names, cinema cities and cinema addresses support English, Russian and Kazakh.

When Kazakh content is unavailable, the application uses fallback translations.

## 7. Database Migrations and Verification

Database migrations are managed through Django.

Migration command:

`python manage.py migrate`

Migration status:

`python manage.py showmigrations`

System validation:

`python manage.py check`

Migration consistency check:

`python manage.py makemigrations --check --dry-run`

## 8. Source Files

- cinema/models.py
- accounts/models.py
- cinema/migrations/
- accounts/migrations/
- config/settings.py

## 9. Conclusion

The CinemaGo database supports the main cinema ticket booking workflow, including multilingual catalogue management, seat selection, temporary reservations, demo payments and ticket management.

Database relationships and constraints provide a structured foundation for maintaining data integrity and preventing duplicate active seat bookings.
