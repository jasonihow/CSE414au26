from model.Vaccine import Vaccine
from model.Caregiver import Caregiver
from model.Patient import Patient
from util.Util import Util
from db.ConnectionManager import ConnectionManager
import sqlite3
import datetime


'''
objects to keep track of the currently logged-in user
Note: it is always true that at most one of currentCaregiver and currentPatient is not null
        since only one user can be logged-in at a time
'''
current_patient = None

current_caregiver = None

def create_caregiver(tokens):
    # create_caregiver <username> <password>
    # check 1: the length for tokens need to be exactly 3 to include all information (with the operation name)
    if len(tokens) != 3:
        print("Failed to create user.")
        return

    username = tokens[1]
    password = tokens[2]
    # check 2: check if the username has been taken already
    if username_exists_caregiver(username):
        print("Username taken, try again")
        return

    if not is_strong_password(password):
        print_weak_password_error("caregiver")
        return

    salt = Util.generate_salt()
    hash = Util.generate_hash(password, salt)

    # create the caregiver
    caregiver = Caregiver(username, salt=salt, hash=hash)

    # save to caregiver information to our database
    try:
        caregiver.save_to_db()
    except sqlite3.Error as e:
        print("Failed to create user.")
        return
    except Exception as e:
        print("Failed to create user.")
        return
    print("Created user", username)


def create_patient(tokens):
    # create_patient <username> <password>
    # check 1: the length for tokens need to be exactly 3 to include all information (with the operation name)
    if len(tokens) != 3:
        print("Create patient failed")
        return

    username = tokens[1]
    password = tokens[2]
    # check 2: check if the username has been taken already
    if username_exists_patient(username):
        print("Username taken, try again")
        return

    if not is_strong_password(password):
        print_weak_password_error("patient")
        return

    salt = Util.generate_salt()
    hash = Util.generate_hash(password, salt)

    # create the patient
    patient = Patient(username, salt=salt, hash=hash)

    # save to patient information to our database
    try:
        patient.save_to_db()
    except sqlite3.Error as e:
        print("Create patient failed")
        return
    except Exception as e:
        print("Create patient failed")
        return
    print("Created user", username)


def username_exists_patient(username):
    cm = ConnectionManager()
    conn = cm.create_connection()

    select_username = "SELECT * FROM Patients WHERE Username = ?"
    try:
        cursor = conn.cursor()
        cursor.execute(select_username, (username,))
        #  returns false if the cursor is not before the first record or if there are no rows in the ResultSet.
        for row in cursor:
            cm.close_connection()
            return row['Username'] is not None
    except sqlite3.Error as e:
        print("Error occurred when checking username")
        cm.close_connection()
        return True
    except Exception as e:
        print("Error occurred when checking username")
        cm.close_connection()
        return True
    cm.close_connection()
    return False


def username_exists_caregiver(username):
    cm = ConnectionManager()
    conn = cm.create_connection()

    select_username = "SELECT * FROM Caregivers WHERE Username = ?"
    try:
        cursor = conn.cursor()
        cursor.execute(select_username, (username,))
        #  returns false if the cursor is not before the first record or if there are no rows in the ResultSet.
        for row in cursor:
            cm.close_connection()
            return row['Username'] is not None
    except sqlite3.Error as e:
        print("Error occurred when checking username")
        cm.close_connection()
        return True
    except Exception as e:
        print("Error occurred when checking username")
        cm.close_connection()
        return True
    cm.close_connection()
    return False


def login_patient(tokens):
    # login_patient <username> <password>
    # check 1: if someone's already logged-in, they need to log out first
    global current_patient
    if current_caregiver is not None or current_patient is not None:
        print("User already logged in, try again")
        return

    # check 2: the length for tokens need to be exactly 3 to include all information (with the operation name)
    if len(tokens) != 3:
        print("Login patient failed")
        return

    username = tokens[1]
    password = tokens[2]

    patient = None
    try:
        patient = Patient(username, password=password).get()
    except sqlite3.Error as e:
        print("Login patient failed")
        return
    except Exception as e:
        print("Login patient failed")
        return

    # check if the login was successful
    if patient is None:
        print("Login patient failed")
    else:
        print("Logged in as " + username)
        current_patient = patient


def login_caregiver(tokens):
    # login_caregiver <username> <password>
    # check 1: if someone's already logged-in, they need to log out first
    global current_caregiver
    if current_caregiver is not None or current_patient is not None:
        print("User already logged in.")
        return

    # check 2: the length for tokens need to be exactly 3 to include all information (with the operation name)
    if len(tokens) != 3:
        print("Login failed.")
        return

    username = tokens[1]
    password = tokens[2]

    caregiver = None
    try:
        caregiver = Caregiver(username, password=password).get()
    except sqlite3.Error as e:
        print("Login failed.")
        return
    except Exception as e:
        print("Login failed.")
        return

    # check if the login was successful
    if caregiver is None:
        print("Login failed.")
    else:
        print("Logged in as: " + username)
        current_caregiver = caregiver


def search_caregiver_schedule(tokens):
    if current_patient is None and current_caregiver is None:
        print("Please login first")
        return

    if len(tokens) != 2:
        print("Please try again")
        return
    try:
        year, month, day = tokens[1].split("-")
        date = datetime.date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        print("Please try again")
        return
    
    cm = ConnectionManager()
    conn = None
    try:
        conn = cm.create_connection()
        if conn is None:
            print("Please try again")
            return
        cursor = conn.cursor()

        cursor.execute(
        """
        SELECT Username
        FROM Availabilities
        WHERE DATE(Time) = ?
        ORDER BY Username
        """,
        (date,)
        )
        caregivers = cursor.fetchall()

        cursor.execute("SELECT Name, Doses FROM Vaccines ORDER BY Name")
        vaccines = cursor.fetchall()

        print("Caregivers:")
        if not caregivers:
            print("No caregivers available")
        for caregiver in caregivers:
            print(caregiver["Username"])

        print("Vaccines:")
        if not vaccines:
            print("No vaccines available")
        for vaccine in vaccines:
            print(vaccine["Name"], vaccine["Doses"])
    
    except (sqlite3.Error, TypeError):
        print("Please try again")
        return
    finally:
        if conn is not None:
            cm.close_connection()

def reserve(tokens):
    if current_patient is None and current_caregiver is None:
        print("Please login first")
        return

    if current_patient is None:
        print("Please login as a patient")
        return

    if len(tokens) != 3:
        print("Please try again")
        return

    try:
        year, month, day = tokens[1].split("-")
        date = datetime.date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        print("Please try again")
        return

    vaccine_name = tokens[2]

    cm = ConnectionManager()
    conn = None
    try:
        conn = cm.create_connection()
        if conn is None:
            print("Please try again")
            return

        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE")
        cursor.execute(
        """
        SELECT Username
        FROM Availabilities
        WHERE DATE(Time) = ?
        ORDER BY Username
        """,
        (date,)
        )
        caregivers = cursor.fetchone()
        if caregivers is None:
            print("No caregiver is available")
            return
        caregiver = caregivers["Username"] 

        cursor.execute("SELECT Doses FROM Vaccines WHERE Name = ?", (vaccine_name,))
        doses = cursor.fetchone()
        if doses is None or doses["Doses"] <= 0:
            print("Not enough available doses")
            return
            
        cursor.execute(
            """
            INSERT INTO Appointments
                (PatientUsername, CaregiverUsername, Time, VaccineName)
            VALUES (?, ?, ?, ?)
            """,
            (current_patient.get_username(), caregiver, date, vaccine_name),
        )
        appointment_id = cursor.lastrowid

        cursor.execute(
            "UPDATE Vaccines SET Doses = Doses - 1 WHERE Name = ?",
            (vaccine_name,),
        )

        cursor.execute(
            "DELETE FROM Availabilities WHERE Username = ? AND DATE(Time) = ?",
            (caregiver, date),
        )

        conn.commit()
        print(f"Appointment ID {appointment_id}, Caregiver username {caregiver}")
        
    except (sqlite3.Error, TypeError):
        print("Please try again")
    finally:
        if conn is not None:
            if conn.in_transaction:
                conn.rollback()
            cm.close_connection()


def upload_availability(tokens):
    #  upload_availability <date>
    #  check 1: check if the current logged-in user is a caregiver
    global current_caregiver
    if current_caregiver is None:
        print("Please login as a caregiver first!")
        return

    # check 2: the length for tokens need to be exactly 2 to include all information (with the operation name)
    if len(tokens) != 2:
        print("Please try again!")
        return

    date = tokens[1]
    # assume input is hyphenated in the format yyyy-mm-dd
    date_tokens = date.split("-")
    year = int(date_tokens[0])
    month = int(date_tokens[1])
    day = int(date_tokens[2])
    try:
        d = datetime.datetime(year, month, day)
        current_caregiver.upload_availability(d)
    except sqlite3.Error as e:
        print("Upload Availability Failed")
        return
    except ValueError:
        print("Please enter a valid date!")
        return
    except Exception as e:
        print("Error occurred when uploading availability")
        return
    print("Availability uploaded!")


def cancel(tokens):
    if current_patient is None and current_caregiver is None:
        print("Please login first")
        return

    if len(tokens) != 2 or not tokens[1]:
        print("Please try again")
        return

    appointment_id = tokens[1]

    cm = ConnectionManager()
    conn = None

    try:
        conn = cm.create_connection()
        if conn is None:
            print("Please try again")
            return

        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute(
            """
            SELECT AppointmentID, CaregiverUsername, DATE(Time) AS AppointmentDate,
                   VaccineName
            FROM Appointments
            WHERE AppointmentID = ?
            """,
            (appointment_id,),
        )
        appointment = cursor.fetchone()

        if appointment is None:
            print(f"Appointment ID {appointment_id} does not exist")
            return

        cursor.execute(
            "DELETE FROM Appointments WHERE AppointmentID = ?",
            (appointment["AppointmentID"],),
        )

        cursor.execute(
            "UPDATE Vaccines SET Doses = Doses + 1 WHERE Name = ?",
            (appointment["VaccineName"],),
        )

        caregiver = appointment["CaregiverUsername"]
        date = appointment["AppointmentDate"]
        cursor.execute(
            """
            INSERT INTO Availabilities (Time, Username)
            SELECT ?, ?
            WHERE NOT EXISTS (
                SELECT 1
                FROM Availabilities
                WHERE Username = ? AND DATE(Time) = ?
            )
            """,
            (date, caregiver, caregiver, date),
        )

        conn.commit()
        print(f"Appointment ID {appointment['AppointmentID']} has been successfully canceled")

    except (sqlite3.Error, TypeError):
        print("Please try again")
    finally:
        if conn is not None:
            if conn.in_transaction:
                conn.rollback()
            cm.close_connection()
    


def add_doses(tokens):
    #  add_doses <vaccine> <number>
    #  check 1: check if the current logged-in user is a caregiver
    global current_caregiver
    if current_caregiver is None:
        print("Please login as a caregiver first!")
        return

    #  check 2: the length for tokens need to be exactly 3 to include all information (with the operation name)
    if len(tokens) != 3:
        print("Please try again!")
        return

    vaccine_name = tokens[1]
    doses = int(tokens[2])
    vaccine = None
    try:
        vaccine = Vaccine(vaccine_name, doses).get()
    except sqlite3.Error as e:
        print("Error occurred when adding doses")
        return
    except Exception as e:
        print("Error occurred when adding doses")
        return

    # if the vaccine is not found in the database, add a new (vaccine, doses) entry.
    # else, update the existing entry by adding the new doses
    if vaccine is None:
        vaccine = Vaccine(vaccine_name, doses)
        try:
            vaccine.save_to_db()
        except sqlite3.Error as e:
            print("Error occurred when adding doses")
            return
        except Exception as e:
            print("Error occurred when adding doses")
            return
    else:
        # if the vaccine is not null, meaning that the vaccine already exists in our table
        try:
            vaccine.increase_available_doses(doses)
        except sqlite3.Error as e:
            print("Error occurred when adding doses")
            return
        except Exception as e:
            print("Error occurred when adding doses")
            return
    print("Doses updated!")


def show_appointments(tokens):
    if current_patient is None and current_caregiver is None:
        print("Please login first")
        return

    if len(tokens) != 1:
        print("Please try again")
        return

    cm = ConnectionManager()
    conn = None
    
    try:
        conn = cm.create_connection()
        if conn is None:
            print("Please try again")
            return

        cursor = conn.cursor()
        if current_patient:
            
            cursor.execute(
                """
                SELECT AppointmentID, VaccineName, DATE(Time), CaregiverUsername 
                FROM Appointments
                WHERE PatientUsername = ?
                ORDER BY AppointmentID
                """,
                (current_patient.get_username(),)
            )
        elif current_caregiver:
            cursor.execute(
                """
                SELECT AppointmentID, VaccineName, DATE(Time), PatientUsername
                FROM Appointments
                WHERE CaregiverUsername = ?
                ORDER BY AppointmentID
                """,
                (current_caregiver.get_username(),)
            )

        appointments = cursor.fetchall()
        if not appointments:
            print("No appointments scheduled")

        for appointment in appointments:
            print(appointment[0], appointment[1], appointment[2], appointment[3])
    except (sqlite3.Error, TypeError):
        print("Please try again")
    finally:
        if conn is not None:
            cm.close_connection()

def logout(tokens):
    global current_patient, current_caregiver

    if current_patient is None and current_caregiver is None:
        print("Please login first")
        return

    if len(tokens) != 1:
        print("Please try again")
        return
        
    current_patient = None
    current_caregiver = None
    print("Successfully logged out")

def is_strong_password(password):
    return (
        len(password) >= 8
        and any(char.isupper() for char in password)
        and any(char.islower() for char in password)
        and any(char.isdigit() for char in password)
        and any(char in "!@#?" for char in password)
    )


def print_weak_password_error(role):
    print(
        f"Create {role} failed, please use a strong password "
        '(8+ char, at least one upper and one lower, at least one letter and one number, '
        'and at least one special character, from "!", "@", "#", "?")'
    )

def start():
    stop = False
    print("*** Please enter one of the following commands ***")
    print("> create_patient <username> <password>")  # //TODO: implement create_patient (Part 1)
    print("> create_caregiver <username> <password>")
    print("> login_patient <username> <password>")  # // TODO: implement login_patient (Part 1)
    print("> login_caregiver <username> <password>")
    print("> search_caregiver_schedule <date>")  # // TODO: implement search_caregiver_schedule (Part 2)
    print("> reserve <date> <vaccine>")  # // TODO: implement reserve (Part 2)
    print("> upload_availability <date>")
    print("> cancel <appointment_id>")  # // TODO: implement cancel (extra credit)
    print("> add_doses <vaccine> <number>")
    print("> show_appointments")  # // TODO: implement show_appointments (Part 2)
    print("> logout")  # // TODO: implement logout (Part 2)
    print("> quit")
    print()
    while not stop:
        response = ""
        print("> ", end='')

        try:
            response = str(input())
        except ValueError:
            print("Please try again!")
            break

        tokens = response.split(" ")
        operation = tokens[0].lower()
        
        if operation in (
            "create_patient",
            "create_caregiver",
            "login_patient",
            "login_caregiver",
        ):
            if len(tokens) >= 2:
                tokens[1] = tokens[1].lower()
        else:
            tokens = response.lower().split(" ")

        if len(tokens) == 0:
            ValueError("Please try again!")
            continue
        if operation == "create_patient":
            create_patient(tokens)
        elif operation == "create_caregiver":
            create_caregiver(tokens)
        elif operation == "login_patient":
            login_patient(tokens)
        elif operation == "login_caregiver":
            login_caregiver(tokens)
        elif operation == "search_caregiver_schedule":
            search_caregiver_schedule(tokens)
        elif operation == "reserve":
            reserve(tokens)
        elif operation == "upload_availability":
            upload_availability(tokens)
        elif operation == "cancel":
            cancel(tokens)
        elif operation == "add_doses":
            add_doses(tokens)
        elif operation == "show_appointments":
            show_appointments(tokens)
        elif operation == "logout":
            logout(tokens)
        elif operation == "quit":
            print("Bye!")
            stop = True
        else:
            print("Invalid operation name!")


if __name__ == "__main__":
    # start command line
    print()
    print("Welcome to the COVID-19 Vaccine Reservation Scheduling Application!")

    start()
