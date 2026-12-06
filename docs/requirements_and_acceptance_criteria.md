# CinemaGo — System Requirements and Acceptance Criteria

## 1. Purpose

CinemaGo provides an online cinema ticket booking system where users can browse movies, select showtimes, reserve seats, complete demo payments and manage their tickets.

## 2. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | The system shall allow visitors to register an account. |
| FR-02 | The system shall support login and logout. |
| FR-03 | Users shall be able to edit and delete their accounts. |
| FR-04 | The system shall support password change and recovery. |
| FR-05 | Users shall be able to browse the movie catalogue. |
| FR-06 | Users shall be able to search movies and cinemas. |
| FR-07 | Users shall be able to filter and sort movies. |
| FR-08 | The system shall display movie details and trailers. |
| FR-09 | Users shall be able to view cinema locations and showtimes. |
| FR-10 | Users shall be able to select available seats. |
| FR-11 | The system shall create temporary seat reservations that are held for 10 minutes. |
| FR-12 | The system shall support demo card and QR payments. |
| FR-13 | Users shall receive tickets with QR codes after successful payment. |
| FR-14 | Users shall be able to view their own tickets. |
| FR-15 | The system shall support eligible ticket cancellations and demo refunds. |
| FR-16 | The system shall release expired seat reservations. |
| FR-17 | The interface shall support English, Russian and Kazakh. |
| FR-18 | Administrators shall be able to manage movies, genres, cinemas, halls and showtimes; unauthorized users shall be denied access to the management panel. |
| FR-19 | A user shall be able to select at most 6 seats in one booking. |
| FR-20 | The system shall limit repeated failed login attempts. |

## 3. Business Rules

| ID | Business Rule |
|---|---|
| BR-01 | Only authenticated users can complete ticket reservations and payments. |
| BR-02 | Users can only manage their own reservations and tickets. |
| BR-03 | A seat cannot have more than one active ticket for the same showtime. |
| BR-04 | Pending and booked tickets make the associated seat unavailable. |
| BR-05 | Expired reservations must release their pending seats. |
| BR-06 | Cancelled and refunded tickets must not block available seats. |
| BR-07 | Users cannot reserve tickets for past showtimes. |
| BR-08 | The reservation total must equal the sum of associated ticket prices. |
| BR-09 | The custom management panel requires superuser privileges. |
| BR-10 | Payment operations are simulated and do not process real financial transactions. |

## 4. Acceptance Criteria

| ID | Scenario | Expected Result |
|---|---|---|
| AC-01 | Register with valid information | Account is created successfully. |
| AC-02 | Log in with valid credentials | User gains authenticated access. |
| AC-03 | Search by movie title | Matching movies are displayed. |
| AC-04 | Search by cinema name | Matching cinemas are displayed. |
| AC-05 | Apply filters and sorting | Catalogue results match the selected options. |
| AC-06 | Switch interface language | Content is displayed in the selected language where translations are available. |
| AC-07 | Select an available seat | A temporary reservation is created after confirmation; selecting more than 6 seats in one booking is rejected. |
| AC-08 | Select an already reserved seat | Duplicate active booking is prevented. |
| AC-09 | Complete demo payment | Reservation is marked as paid and tickets become booked. |
| AC-10 | Open My Tickets | The user's tickets and QR codes are displayed. |
| AC-11 | Allow a reservation to expire | Pending tickets are cancelled and seats become available. |
| AC-12 | Cancel an eligible ticket | Ticket status is updated and the seat is released. |
| AC-13 | Update profile information | Changes are saved successfully. |
| AC-14 | Request password recovery | The password reset process is initiated. |
| AC-15 | Access the management panel as a regular user | Access is denied. |
| AC-16 | Perform administrative CRUD operations as a superuser | Authorized changes are saved successfully. |

## 5. Final Validation Requirements

The following scenarios require additional validation before the final examination.

| ID | Scenario | Expected Result | Status |
|---|---|---|---|
| FV-01 | Two users attempt to reserve the same seat simultaneously. | Only one active reservation for that seat succeeds. | Pending validation |
| FV-02 | A payment request is submitted more than once. | No duplicate payment completion or active tickets are created. | Pending validation |
| FV-03 | Payment is attempted after reservation expiration. | The expired reservation cannot be completed. | Pending validation |
| FV-04 | Multiple users reserve different available seats simultaneously. | Valid reservations complete without inconsistent booking data. | Pending validation |
| FV-05 | A user attempts to access another user's ticket. | Unauthorized access is denied. | Pending validation |
| FV-06 | Staff and superuser permissions are separated. | Each role can access only its assigned administrative operations. | Planned improvement |

## 6. Traceability

| Feature | Requirements | Acceptance Criteria |
|---|---|---|
| Authentication and profile | FR-01–FR-04, FR-20 | AC-01, AC-02, AC-13, AC-14 |
| Catalogue and search | FR-05–FR-09 | AC-03–AC-05 |
| Booking and payment | FR-10–FR-13, FR-16, FR-19 | AC-07–AC-11 |
| Ticket management | FR-14–FR-15 | AC-10, AC-12 |
| Localization | FR-17 | AC-06 |
| Administration and security | FR-18 | AC-15, AC-16 |

## 7. Conclusion

The requirements define the expected behaviour of CinemaGo and provide measurable acceptance criteria for its main functions.

Additional validation will focus on concurrent bookings, reservation expiration, payment consistency and administrative permissions before the final examination.
