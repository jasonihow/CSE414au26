# Vaccine Scheduler

A command-line vaccine appointment scheduler built with Python and SQLite for the University of Washington's CSE 414 database course.

## Features

- Patients can create accounts, search caregiver availability and vaccine inventory, and book appointments.
- Caregivers can create accounts, publish available dates, and add vaccine doses.
- Both roles can view and cancel appointments. Canceling restores the caregiver's time slot and returns one dose to inventory.
- New accounts require strong passwords. Passwords are stored as salted hashes.
- Booking and cancellation use database transactions to keep appointments, availability, and inventory consistent.

## Run locally

You need Python 3 and the `sqlite3` command-line tool. From the repository root, initialize a database for a first-time run:

```bash
export DBPATH="$PWD/scheduler.db"
sqlite3 -bail "$DBPATH" < src/main/resources/sqlite/create.sql
```

Start the application:

```bash
python3 src/main/scheduler/Scheduler.py
```

To reuse the same database later, set `DBPATH` to the same file and run the application again.

## Example session

Enter these commands at the application prompt. The caregiver publishes a date and adds one vaccine dose, then the patient books, views, and cancels the appointment.

```text
create_caregiver c1 Caregiver1!
login_caregiver c1 Caregiver1!
upload_availability 2027-01-15
add_doses flu 1
logout

create_patient p1 Patient1!
login_patient p1 Patient1!
search_caregiver_schedule 2027-01-15
reserve 2027-01-15 flu
show_appointments
cancel 1
quit
```

On a fresh database, the first booking receives appointment ID `1`. To try the example again with an existing database, use the appointment ID printed by `reserve`.

## Project files

| Path | Purpose |
| --- | --- |
| `src/main/scheduler/Scheduler.py` | CLI commands and scheduling logic |
| `src/main/scheduler/model/` | Patient, caregiver, and vaccine models |
| `src/main/resources/sqlite/create.sql` | SQLite schema |
| `src/main/resources/design.pdf` | Entity–relationship diagram |
