# Lumley Hospital Management System

## 1. Project Overview

The **Lumley Hospital Management System** is a desktop-based application developed to support the management of hospital activities. The system is designed to make hospital operations more organised, efficient, and easier to manage.

It provides a central application for handling patient information, doctor records, appointments, payments, and other important hospital activities.

This project was developed as part of an academic software development project.

## 2. Project Objectives

The main objectives are to:

- Improve the management of hospital records.
- Store and retrieve patient information efficiently.
- Manage doctor and department information.
- Schedule and monitor patient appointments.
- Record and track patient payments.
- Reduce manual record-keeping.
- Improve the organisation and accessibility of hospital information.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| PyQt6 | Graphical User Interface (GUI) |
| PostgreSQL | Database management |
| psycopg2 | Python-PostgreSQL connection |
| python-dotenv | Environment variable management |
| PyCharm | Development environment |
| Git and GitHub | Version control and collaboration |

## 4. Main System Features

The application includes the following modules:

### Patient Management
- Register new patients.
- Store patient information.
- View and retrieve patient records.

### Doctor Management
- Register doctor information.
- Manage doctor details.
- View registered doctors.

### Department Management
- Store hospital department information.
- Retrieve department records.

### Appointment Management
- Register patient appointments.
- View appointment records.
- Update appointment status.

### Payment Management
- Record patient payments.
- Track payment references and statuses.
- Search payment records.
- Display payment summaries.

## 5. Database Design

The system uses PostgreSQL as its database management system.

The database is named:

`lumleyhospitaldb`

The database uses a schema named:

`hospital`

The core database tables include:

1. users
2. departments
3. patients
4. doctors
5. appointments
6. medical_records
7. medications
8. payments
9. prescriptions
10. prescription_items

The database uses primary keys, foreign keys, constraints, and relationships to organise and maintain data integrity.

## 6. Object-Oriented Programming

The application demonstrates important Object-Oriented Programming concepts, including:

- **Classes:** The `HospitalManagementSystem` class groups the application's interface and functionality.
- **Objects:** An instance of the main class represents the running application.
- **Inheritance:** The main application class inherits from `QMainWindow`.
- **Constructors:** The `__init__()` method initialises the application.
- **Methods:** Methods organise operations such as patient registration, appointment management, and payment processing.
- **Encapsulation:** Related application data and operations are organised within the class.

## 7. Project Structure

```text
PROG211_Patient_Record_System/
│
├── database.py
├── hospital_app.py
├── main.py
├── patient_manager.py
├── test_connection.py
├── test_patients.py
├── screenshot.py
├── README.md
├── .gitignore
│
└── .venv/
```

Note: The `.venv` folder is a local Python virtual environment and should not be uploaded to GitHub.

## 8. Installation and Setup

### Requirements

Before running the application, install:

- Python 3.13 or a compatible version.
- PostgreSQL.
- PyCharm or another Python IDE.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Boyceyjay/PROG211-Patient-Record-System.git
```

### Step 2: Open the Project

Open the cloned project folder in PyCharm.

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install PyQt6 psycopg2-binary python-dotenv
```

### Step 5: Configure PostgreSQL

1. Install and start PostgreSQL.
2. Create the `lumleyhospitaldb` database.
3. Configure the database connection according to the settings expected by `database.py`.
4. Create the required `hospital` schema and tables.
5. Configure your database credentials locally.

**Security:** Keep database passwords and other private credentials in your local `.env` file. Never upload this file to GitHub.

### Step 6: Run the Application

Run:

```bash
python main.py
```

If your project uses a different entry point, use the appropriate application startup file.

## 9. Testing

The project includes test files:

- `test_connection.py`
- `test_patients.py`

These files support testing of database connectivity and patient-related operations.

## 10. Version Control and Collaboration

Git and GitHub are used to manage the project's source code and development history.

GitHub also allows team members to collaborate, review code changes, and contribute to the project.

## 11. Future Improvements

Possible future improvements include:

- User authentication and role-based access control.
- Improved reporting and analytics.
- Automated appointment reminders.
- More advanced patient search and filtering.
- Enhanced data backup and recovery.
- Improved security and audit functionality.

## 12. Conclusion

The Lumley Hospital Management System demonstrates how Python, PyQt6, and PostgreSQL can be combined to develop a desktop-based hospital management application.

The project applies database management principles and Object-Oriented Programming concepts to organise important hospital operations.

---

**Project Name:** Lumley Hospital Management System  
**Programming Language:** Python  
**GUI Framework:** PyQt6  
**Database:** PostgreSQL  
**Development Environment:** PyCharm  
**Version Control:** Git and GitHub
