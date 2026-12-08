CREATE TABLE Patients (
    Username varchar(255),
    Salt BINARY(16),
    Hash BINARY(16),
    PRIMARY KEY (Username)
);

CREATE TABLE Caregivers (
    Username varchar(255),
    Salt BINARY(16),
    Hash BINARY(16),
    PRIMARY KEY (Username)
);

CREATE TABLE Vaccines (
    Name varchar(255),
    Doses int,
    PRIMARY KEY (Name)
);

CREATE TABLE Availabilities (
    Time date,
    Username varchar(255) REFERENCES Caregivers,
    PRIMARY KEY (Time, Username)
);

CREATE TABLE Appointments (
    AppointmentID INTEGER PRIMARY KEY AUTOINCREMENT,
    PatientUsername varchar(255) NOT NULL REFERENCES Patients,
    CaregiverUsername varchar(255) NOT NULL REFERENCES Caregivers,
    Time date NOT NULL,
    VaccineName varchar(255) NOT NULL REFERENCES Vaccines(Name),
    UNIQUE (CaregiverUsername, Time)
);
