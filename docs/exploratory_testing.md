# Exploratory testing — user-reported results

The following manual results were reported by the user. These scenarios were not rerun for this record; no screenshots, logs, or step-by-step observations were supplied.

| Scenario | Expected behavior | Reported result |
| --- | --- | --- |
| Non-existent movie search | The search shows no matching movies and communicates that no results were found. | Passed, as reported by the user. |
| Booking without seat selection | Booking cannot proceed until at least one seat is selected. | Passed, as reported by the user. |
| Repeated ticket refund | A refunded ticket cannot be refunded again. | Passed, as reported by the user. |
| Unauthorized admin access | A user without admin privileges cannot access admin workflows. | Passed, as reported by the user. |
| Duplicate username registration | Registration with an existing username is rejected with validation feedback. | Passed, as reported by the user. |
| Language switching during booking | Switching language during booking works without preventing the booking flow from continuing. | Passed, as reported by the user. |

The user reported no new defects across these six scenarios.
