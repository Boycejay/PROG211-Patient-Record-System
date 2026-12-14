
import sys
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QStackedWidget,
    QLineEdit,
    QComboBox,
    QDateEdit,
    QDateTimeEdit,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QFormLayout
)

from PyQt6.QtCore import Qt, QDate, QDateTime

from database import get_connection
from patient_manager import (
    add_patient,
    get_all_patients,
    update_patient
)

class HospitalManagementSystem(QMainWindow):

  def __init__(self):
     super().__init__()

     self.setWindowTitle("Lumley Hospital Management System")
     self.setMinimumSize(1100, 700)

     self.create_dashboard()

  def create_dashboard(self):

      main_widget = QWidget()
      self.setCentralWidget(main_widget)

      main_layout = QHBoxLayout(main_widget)
      main_layout.setContentsMargins(0, 0, 0, 0)
      main_layout.setSpacing(0)

      # Sidebar
      sidebar = QFrame()
      sidebar.setFixedWidth(240)
      sidebar.setStyleSheet("background-color: #17365D;")

      sidebar_layout = QVBoxLayout(sidebar)

      hospital_name = QLabel("LUMLEY HOSPITAL")
      hospital_name.setStyleSheet(
          "color: white; font-size: 19px; font-weight: bold;"
      )
      hospital_name.setAlignment(Qt.AlignmentFlag.AlignCenter)

      sidebar_layout.addWidget(hospital_name)
      sidebar_layout.addSpacing(25)

      self.content = QStackedWidget()

      menu_items = [
          "Dashboard",
          "Patients",
          "Doctors",
          "Departments",
          "Appointments",
          "Medical Records",
          "Prescriptions",
          "Payments"
      ]

      for item in menu_items:
          button = QPushButton(item)
          button.setStyleSheet("""
              QPushButton {
                  color: white;
                  background-color: #244A73;
                  border: none;
                  padding: 13px;
                  text-align: left;
                  font-size: 14px;
              }
              QPushButton:hover {
                  background-color: #3478A8;
              }
          """)

          button.clicked.connect(
              lambda checked=False, name=item:
              self.show_page(name)
          )

          sidebar_layout.addWidget(button)

      sidebar_layout.addStretch()

      logout_button = QPushButton("Logout")
      logout_button.setStyleSheet("""
          QPushButton {
              color: white;
              background-color: #A93226;
              padding: 13px;
              border: none;
          }
      """)

      sidebar_layout.addWidget(logout_button)

      # Main content
      self.create_pages()

      main_layout.addWidget(sidebar)
      main_layout.addWidget(self.content)

  def create_pages(self):

        pages = [
            "Dashboard",
            "Patients",
            "Doctors",
            "Departments",
            "Appointments",
            "Medical Records",
            "Prescriptions",
            "Payments"
        ]

        self.page_widgets = {}

        for page_name in pages:

            page = QWidget()
            layout = QVBoxLayout(page)

            title = QLabel(page_name)
            title.setStyleSheet("""
                font-size: 28px;
                font-weight: bold;
                color: #17365D;
                padding: 20px;
            """)

            layout.addWidget(title)

            if page_name == "Dashboard":
                self.create_dashboard_page(layout)
            elif page_name == "Patients":
                self.create_patient_page(layout)
            elif page_name == "Doctors":
                self.create_doctor_page(layout)
            elif page_name == "Departments":
                self.create_department_page(layout)
            elif page_name == "Appointments":
                self.create_appointment_page(layout)
            elif page_name == "Medical Records":
                self.create_medical_records_page(layout)
            elif page_name == "Prescriptions":
                self.create_prescription_page(layout)
            elif page_name == "Payments":
                self.create_payment_page(layout)

            else:
                description = QLabel(
                    f"Welcome to the {page_name} section."
                )
                description.setStyleSheet(
                    "font-size: 16px; padding: 20px;"
                )
                layout.addWidget(description)

            self.page_widgets[page_name] = page
            self.content.addWidget(page)

  def show_page(self, page_name):
            page_index = [
                "Dashboard",
                "Patients",
                "Doctors",
                "Departments",
                "Appointments",
                "Medical Records",
                "Prescriptions",
                "Payments"
            ]

            if page_name in page_index:
                self.content.setCurrentIndex(page_index.index(page_name))


  def create_dashboard_page(self, layout):

        # Professional dashboard heading
        title = QLabel("Hospital Overview")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #17365D;
            padding: 12px 5px 5px 5px;
        """)
        layout.addWidget(title)

        subtitle = QLabel(
            "Welcome to Lumley Hospital Management System"
        )
        subtitle.setStyleSheet("""
            font-size: 14px;
            color: #64748B;
            padding: 0px 5px 18px 5px;
        """)
        layout.addWidget(subtitle)


        conn = None
        cursor = None

        try:
            # Connect to the existing PostgreSQL database
            conn = get_connection()

            if conn is None:
                raise Exception("Could not connect to the database.")

            cursor = conn.cursor()

            # Retrieve dashboard statistics
            cursor.execute(
                "SELECT COUNT(*) FROM hospital.patients"
            )
            patients = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM hospital.doctors"
            )
            doctors = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM hospital.appointments"
            )
            appointments = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM hospital.medical_records"
            )
            records = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM hospital.payments"
            )
            payments = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM hospital.payments
                WHERE payment_status = 'Pending'
            """)
            pending_payments = cursor.fetchone()[0]

            # Retrieve the five most recent appointments
            cursor.execute("""
                SELECT
                    a.appointment_id,
                    p.first_name || ' ' || p.last_name,
                    d.first_name || ' ' || d.last_name,
                    a.appointment_date,
                    a.status
                FROM hospital.appointments a
                JOIN hospital.patients p
                    ON a.patient_id = p.patient_id
                JOIN hospital.doctors d
                    ON a.doctor_id = d.doctor_id
                ORDER BY a.appointment_date DESC
                LIMIT 5
            """)

            recent_appointments = cursor.fetchall()

            # Dashboard summary cards
            def create_stat_card(
                heading, value, description, accent_color
            ):
                card = QFrame()
                card.setFrameShape(QFrame.Shape.StyledPanel)
                card.setStyleSheet("""
                    QFrame {
                        background-color: white;
                        border: 1px solid #E2E8F0;
                        border-radius: 10px;
                    }
                """)

                card_layout = QVBoxLayout(card)
                card_layout.setContentsMargins(18, 15, 18, 15)
                card_layout.setSpacing(7)

                heading_label = QLabel(heading)
                heading_label.setStyleSheet("""
                    font-size: 13px;
                    color: #64748B;
                    border: none;
                """)

                value_label = QLabel(str(value))
                value_label.setStyleSheet(f"""
                    font-size: 28px;
                    font-weight: bold;
                    color: {accent_color};
                    border: none;
                """)

                description_label = QLabel(description)
                description_label.setStyleSheet("""
                    font-size: 11px;
                    color: #94A3B8;
                    border: none;
                """)

                card_layout.addWidget(heading_label)
                card_layout.addWidget(value_label)
                card_layout.addWidget(description_label)

                card.setMinimumHeight(115)
                return card

            # First row of cards
            first_row = QHBoxLayout()
            first_row.setSpacing(15)

            first_row.addWidget(create_stat_card(
                "TOTAL PATIENTS",
                patients,
                "Registered patients",
                "#2563EB"
            ))

            first_row.addWidget(create_stat_card(
                "TOTAL DOCTORS",
                doctors,
                "Hospital doctors",
                "#059669"
            ))

            first_row.addWidget(create_stat_card(
                "APPOINTMENTS",
                appointments,
                "Appointments recorded",
                "#7C3AED"
            ))

            layout.addLayout(first_row)

            layout.addSpacing(12)

            # Second row of cards
            second_row = QHBoxLayout()
            second_row.setSpacing(15)

            second_row.addWidget(create_stat_card(
                "MEDICAL RECORDS",
                records,
                "Records maintained",
                "#0891B2"
            ))

            second_row.addWidget(create_stat_card(
                "TOTAL PAYMENTS",
                payments,
                "Payment records",
                "#D97706"
            ))

            second_row.addWidget(create_stat_card(
                "PENDING PAYMENTS",
                pending_payments,
                "Payments awaiting settlement",
                "#DC2626"
            ))

            layout.addLayout(second_row)

            layout.addSpacing(20)

            # Dashboard charts
            chart_row = QHBoxLayout()
            chart_figure = Figure(figsize=(10, 3))

            chart_canvas = FigureCanvas(chart_figure)

            chart_axis = chart_figure.add_subplot(111)

            categories = [
                "Patients",
                "Doctors",
                "Appointments",
                "Medical Records",
                "Payments"
            ]

            values = [
                patients,
                doctors,
                appointments,
                records,
                payments
            ]

            chart_axis.bar(categories, values)

            chart_axis.set_title("Hospital Statistics Overview")
            chart_axis.set_ylabel("Total Records")
            chart_axis.tick_params(axis="x", rotation=15)

            # Adjust chart layout
            chart_figure.subplots_adjust(
                left=0.12,
                right=0.97,
                top=0.88,
                bottom=0.38
            )

            # Set chart height
            chart_canvas.setFixedHeight(180)

            chart_row.addWidget(chart_canvas)

            layout.addLayout(chart_row)
            layout.addSpacing(35)

            # Recent appointments heading
            recent_title = QLabel("Recent Appointments")
            recent_title.setStyleSheet("""
                font-size: 20px;
                font-weight: bold;
                color: #17365D;
                padding: 8px 2px;
            """)

            layout.addWidget(recent_title)

            # Recent appointments table
            self.recent_appointment_table = QTableWidget()
            self.recent_appointment_table.setColumnCount(5)

            self.recent_appointment_table.setHorizontalHeaderLabels([
                "Appointment ID",
                "Patient Name",
                "Doctor Name",
                "Appointment Date",
                "Status"
            ])

            self.recent_appointment_table.setRowCount(
                len(recent_appointments)
            )

            for row, appointment in enumerate(recent_appointments):
                for column, value in enumerate(appointment):
                    display_value = (
                        value.strftime("%Y-%m-%d %H:%M")
                        if column == 3 and value is not None
                        else str(value) if value is not None else ""
                    )

                    item = QTableWidgetItem(display_value)
                    self.recent_appointment_table.setItem(
                        row, column, item
                    )
            self.recent_appointment_table.setSortingEnabled(True)

            self.recent_appointment_table.horizontalHeader().setSortIndicatorShown(True)
            self.recent_appointment_table.horizontalHeader().setSortIndicator(
                3, Qt.SortOrder.DescendingOrder
            )
            self.recent_appointment_table.sortItems(
                3, Qt.SortOrder.DescendingOrder
            )
            self.recent_appointment_table.setStyleSheet("""
                QTableWidget {
                    background-color: white;
                    alternate-background-color: #F1F5F9;
                    color: #334155;
                    border: 1px solid #E2E8F0;
                    border-radius: 6px;
                    gridline-color: #E2E8F0;
                    font-size: 12px;
                }

                QHeaderView::section {
                    background-color: #17365D;
                    color: white;
                    padding: 10px;
                    border: none;
                    font-weight: bold;
                }
            """)

            self.recent_appointment_table.setColumnWidth(0, 110)
            self.recent_appointment_table.setColumnWidth(1, 180)
            self.recent_appointment_table.setColumnWidth(2, 180)
            self.recent_appointment_table.setColumnWidth(3, 180)
            self.recent_appointment_table.setColumnWidth(4, 110)
            self.recent_appointment_table.horizontalHeader().setSectionsClickable(True)
            self.recent_appointment_table.setSortingEnabled(True)

            self.recent_appointment_table.setMinimumHeight(250)
            self.recent_appointment_table.setMaximumHeight(320)
            self.recent_appointment_table.verticalHeader().setDefaultSectionSize(35)
            self.recent_appointment_table.setAlternatingRowColors(True)
            self.recent_appointment_table.setWordWrap(False)

            layout.addWidget(self.recent_appointment_table)

            layout.addStretch()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Dashboard Error",
                str(error)
            )

        finally:
            if cursor is not None:
                cursor.close()

            if conn is not None:
                conn.close()

  def create_patient_page(self, layout):
        form = QFormLayout()

        self.first_name_input = QLineEdit()
        self.last_name_input = QLineEdit()
        self.dob_input = QDateEdit()
        self.dob_input.setCalendarPopup(True)
        self.dob_input.setDisplayFormat("yyyy-MM-dd")
        self.dob_input.setDate(QDate(2000, 1, 1))

        self.gender_input = QComboBox()
        self.gender_input.addItems([
            "Male",
            "Female",
            "Other",
            "Prefer not to say"
        ])

        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.address_input = QLineEdit()
        self.emergency_contact_input = QLineEdit()
        self.emergency_phone_input = QLineEdit()

        form.addRow("First Name:", self.first_name_input)
        form.addRow("Last Name:", self.last_name_input)
        form.addRow("Date of Birth:", self.dob_input)
        form.addRow("Gender:", self.gender_input)
        form.addRow("Phone:", self.phone_input)
        form.addRow("Email:", self.email_input)
        form.addRow("Address:", self.address_input)
        form.addRow("Emergency Contact:", self.emergency_contact_input)
        form.addRow("Emergency Phone:", self.emergency_phone_input)

        layout.addLayout(form)

        save_button = QPushButton("Register Patient")
        save_button.clicked.connect(self.register_patient)
        layout.addWidget(save_button)
        update_button = QPushButton("Update Selected Patient")
        update_button.clicked.connect(self.update_selected_patient)
        layout.addWidget(update_button)

        refresh_button = QPushButton("Refresh Patient Records")
        refresh_button.clicked.connect(self.load_patients)
        layout.addWidget(refresh_button)
        self.patient_search = QLineEdit()
        self.patient_search.setPlaceholderText(
            "Search patients by name, phone or email..."
        )
        self.patient_search.textChanged.connect(
            self.search_patients
        )
        layout.addWidget(self.patient_search)

        self.patient_table = QTableWidget()
        self.patient_table.cellClicked.connect(self.select_patient)
        self.patient_table.setColumnCount(8)
        self.patient_table.setHorizontalHeaderLabels([
            "ID", "First Name", "Last Name", "Date of Birth",
            "Gender", "Phone", "Email", "Address"
        ])

        self.patient_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.patient_table)

        self.load_patients()

  def register_patient(self):

        first_name = self.first_name_input.text().strip()
        last_name = self.last_name_input.text().strip()

        if not first_name or not last_name:
            QMessageBox.warning(
                self, "Missing Information",
                "First name and last name are required."
            )
            return

        success = add_patient(
            first_name,
            last_name,
            self.dob_input.date().toString("yyyy-MM-dd"),
            self.gender_input.currentText(),
            self.phone_input.text().strip() or None,
            self.email_input.text().strip() or None,
            self.address_input.text().strip() or None,
            self.emergency_contact_input.text().strip() or None,
            self.emergency_phone_input.text().strip() or None
        )

        if success:
            QMessageBox.information(
                self, "Success",
                "Patient registered successfully."
            )

            self.clear_patient_form()
            self.load_patients()

        else:
            QMessageBox.critical(
                self, "Registration Failed",
                "The patient could not be registered. "
                "Check the application output for details."
            )

  def select_patient(self, row, column):

      patient_id_item = self.patient_table.item(row, 0)

      if patient_id_item is None:
          return

      patient_id = int(patient_id_item.text())

      patients = get_all_patients()

      for patient in patients:
          if patient[0] == patient_id:
              self.first_name_input.setText(str(patient[1]))
              self.last_name_input.setText(str(patient[2]))

              self.dob_input.setDate(
                  QDate.fromString(str(patient[3]), "yyyy-MM-dd")
              )

              self.gender_input.setCurrentText(str(patient[4]))
              self.phone_input.setText(str(patient[5] or ""))
              self.email_input.setText(str(patient[6] or ""))
              self.address_input.setText(str(patient[7] or ""))

              self.emergency_contact_input.setText(
                  str(patient[8] or "")
              )
              self.emergency_phone_input.setText(
                  str(patient[9] or "")
              )

              self.selected_patient_id = patient_id
              break

  def update_selected_patient(self):
      if not hasattr(self, "selected_patient_id") or self.selected_patient_id is None:
          QMessageBox.warning(
              self,
              "No Patient Selected",
              "Please select a patient from the table first."
          )
          return

      first_name = self.first_name_input.text().strip()
      last_name = self.last_name_input.text().strip()
      date_of_birth = self.dob_input.date().toString("yyyy-MM-dd")
      gender = self.gender_input.currentText()
      phone = self.phone_input.text().strip()
      email = self.email_input.text().strip()
      address = self.address_input.text().strip()
      emergency_contact = self.emergency_contact_input.text().strip()
      emergency_phone = self.emergency_phone_input.text().strip()

      if not first_name or not last_name:
          QMessageBox.warning(
              self,
              "Missing Information",
              "First name and last name are required."
          )
          return

      success = update_patient(
          self.selected_patient_id,
          first_name,
          last_name,
          date_of_birth,
          gender,
          phone,
          email,
          address,
          emergency_contact,
          emergency_phone
      )

      if success:
          QMessageBox.information(
              self,
              "Success",
              "Patient record updated successfully."
          )
          self.selected_patient_id = None
          self.load_patients()
          self.clear_patient_form()
      else:
          QMessageBox.critical(
              self,
              "Update Failed",
              "Could not update the patient record."
          )

  def create_doctor_page(self, layout):
        form = QFormLayout()

        self.doctor_first_name = QLineEdit()
        self.doctor_last_name = QLineEdit()
        self.doctor_specialization = QLineEdit()
        self.doctor_phone = QLineEdit()
        self.doctor_email = QLineEdit()

        self.doctor_department = QComboBox()
        self.doctor_department.addItems([
            "General Medicine",
            "Paediatrics",
            "Surgery",
            "Maternity",
            "Emergency"
        ])

        form.addRow("First Name:", self.doctor_first_name)
        form.addRow("Last Name:", self.doctor_last_name)
        form.addRow("Specialization:", self.doctor_specialization)
        form.addRow("Phone:", self.doctor_phone)
        form.addRow("Email:", self.doctor_email)
        form.addRow("Department:", self.doctor_department)

        layout.addLayout(form)

        self.doctor_register_button = QPushButton("Register Doctor")
        layout.addWidget(self.doctor_register_button)
        self.doctor_register_button.clicked.connect(self.register_doctor)
        self.doctor_table = QTableWidget()
        self.doctor_table.setColumnCount(6)
        self.doctor_table.setHorizontalHeaderLabels([
            "ID", "First Name", "Last Name",
            "Specialization", "Phone", "Department"
        ])

        layout.addWidget(self.doctor_table)
        self.load_doctors()

  def create_department_page(self, layout):
      self.department_table = QTableWidget()
      self.department_table.setColumnCount(4)

      self.department_table.setHorizontalHeaderLabels([
          "Department ID",
          "Department Name",
          "Description",
          "Location"
      ])

      layout.addWidget(self.department_table)
      self.load_departments()

  def load_departments(self):
      conn = None
      cursor = None

      try:
          conn = get_connection()
          cursor = conn.cursor()

          cursor.execute("""
              SELECT department_id, department_name,
                     description, location
              FROM hospital.departments
              ORDER BY department_id
          """)

          departments = cursor.fetchall()
          self.department_table.setRowCount(len(departments))

          for row, department in enumerate(departments):
              for column, value in enumerate(department):
                  item = QTableWidgetItem(
                      str(value) if value is not None else ""
                  )
                  self.department_table.setItem(row, column, item)

          self.department_table.resizeColumnsToContents()

      except Exception as error:
          QMessageBox.critical(self, "Department Error", str(error))

      finally:
          if cursor:
              cursor.close()
          if conn:
              conn.close()

  def clear_patient_form(self):

        self.first_name_input.clear()
        self.last_name_input.clear()
        self.dob_input.setDate(QDate(2000, 1, 1))
        self.gender_input.setCurrentIndex(0)
        self.phone_input.clear()
        self.email_input.clear()
        self.address_input.clear()
        self.emergency_contact_input.clear()
        self.emergency_phone_input.clear()

  def load_patients(self):

        patients = get_all_patients()

        self.patient_table.setRowCount(len(patients))

        for row, patient in enumerate(patients):

            for column, value in enumerate(patient):
                item = QTableWidgetItem(
                    str(value) if value is not None else ""
                )

                self.patient_table.setItem(row, column, item)

        self.patient_table.resizeColumnsToContents()

  def search_patients(self, search_text):
      search_text = search_text.strip().lower()

      for row in range(self.patient_table.rowCount()):
          first_name = self.patient_table.item(row, 1)
          last_name = self.patient_table.item(row, 2)
          phone = self.patient_table.item(row, 5)
          email = self.patient_table.item(row, 6)

          first = first_name.text().lower() if first_name else ""
          last = last_name.text().lower() if last_name else ""
          full_name = f"{first} {last}"

          phone_text = phone.text().lower() if phone else ""
          email_text = email.text().lower() if email else ""

          match_found = (
                  search_text in full_name
                  or search_text in phone_text
                  or search_text in email_text
          )

          self.patient_table.setRowHidden(row, not match_found)

  def register_doctor(self):
        first_name = self.doctor_first_name.text().strip()
        last_name = self.doctor_last_name.text().strip()
        specialization = self.doctor_specialization.text().strip()
        phone = self.doctor_phone.text().strip()
        email = self.doctor_email.text().strip()
        department = self.doctor_department.currentText()

        if not all([first_name, last_name, specialization, phone, email]):
            QMessageBox.warning(self, "Missing Information",
                                "Please complete all doctor fields.")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                 INSERT INTO hospital.doctors
                 (first_name, last_name, specialization, phone, email, department_id)
                 VALUES (
                     %s, %s, %s, %s, %s,
                     (SELECT department_id
                      FROM hospital.departments
                      WHERE department_name = %s)
                 )
             """, (first_name, last_name, specialization,
                   phone, email, department))

            conn.commit()
            cursor.close()
            conn.close()

            self.load_doctors()

            QMessageBox.information(
                self, "Success", "Doctor registered successfully."
            )

        except Exception as error:
            QMessageBox.critical(self, "Database Error", str(error))

  def load_doctors(self):
      try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                d.doctor_id,
                d.first_name,
                d.last_name,
                d.specialization,
                d.phone,
                dep.department_name
            FROM hospital.doctors d
            JOIN hospital.departments dep
                ON d.department_id = dep.department_id
            ORDER BY d.doctor_id
        """)

        doctors = cursor.fetchall()

        self.doctor_table.setRowCount(len(doctors))

        for row, doctor in enumerate(doctors):
            for column, value in enumerate(doctor):
                item = QTableWidgetItem(
                    str(value) if value is not None else ""
                )
                self.doctor_table.setItem(row, column, item)

        self.doctor_table.resizeColumnsToContents()

        cursor.close()
        conn.close()

      except Exception as error:
        QMessageBox.critical(
          self, "Database Error", str(error)
        )

  def register_appointment(self):
        patient_id = self.appointment_patient.currentData()
        doctor_id = self.appointment_doctor.currentData()
        appointment_date = self.appointment_datetime.dateTime().toString("yyyy-MM-dd HH:mm:ss")
        reason = self.appointment_reason.text().strip()

        if patient_id is None or doctor_id is None:
            QMessageBox.warning(
                self, "Missing Information",
                "Please select a patient and a doctor."
            )
            return

        if not appointment_date or not reason:
            QMessageBox.warning(
                self, "Missing Information",
                "Please enter the appointment date and reason."
            )
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Check for an existing appointment for this doctor
            cursor.execute(
                """
                SELECT 1
                FROM hospital.appointments
                WHERE doctor_id = %s
                AND DATE_TRUNC('minute', appointment_date) =
                    DATE_TRUNC('minute', %s::timestamp)
                """,
                (doctor_id, appointment_date)
            )

            if cursor.fetchone():
                cursor.close()
                conn.close()
                QMessageBox.warning(
                    self,
                    "Appointment Conflict",
                    "This doctor already has an appointment at this date and time."
                )
                return

            cursor.execute(
                """
                INSERT INTO hospital.appointments
                (patient_id, doctor_id, appointment_date, reason)
                VALUES (%s, %s, %s, %s)
                """,
                (patient_id, doctor_id, appointment_date, reason)
            )

            conn.commit()
            cursor.close()
            conn.close()

            self.load_appointments()

            QMessageBox.information(
                self,
                "Success",
                "Appointment booked successfully."
            )

            self.appointment_datetime.setDateTime(QDateTime.currentDateTime())
            self.appointment_reason.clear()

        except Exception as error:
            QMessageBox.critical(
                self, "Database Error", str(error)
            )

  def create_appointment_page(self, layout):
        form = QFormLayout()
        self.appointment_patient = QComboBox()
        self.appointment_doctor = QComboBox()
        self.appointment_datetime = QDateTimeEdit()
        self.appointment_datetime.setCalendarPopup(True)
        self.appointment_datetime.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.appointment_datetime.setDateTime(QDateTime.currentDateTime())

        self.appointment_reason = QLineEdit()
        self.appointment_reason.setPlaceholderText(
            "Enter appointment reason"
        )

        form.addRow("Patient:", self.appointment_patient)
        form.addRow("Doctor:", self.appointment_doctor)
        form.addRow("Appointment Date:", self.appointment_datetime)
        form.addRow("Reason:", self.appointment_reason)

        layout.addLayout(form)

        self.appointment_register_button = QPushButton(
            "Book Appointment"
        )
        layout.addWidget(self.appointment_register_button)
        self.appointment_register_button.clicked.connect(
            self.register_appointment
        )
        self.appointment_table = QTableWidget()
        self.appointment_table.setColumnCount(6)
        self.appointment_table.setHorizontalHeaderLabels([
            "ID", "Patient", "Doctor",
            "Appointment Date", "Reason", "Status"
        ])
        self.appointment_status = QComboBox()
        self.appointment_status.addItems([
            "Scheduled",
            "Completed",
            "Cancelled"
        ])

        self.update_status_button = QPushButton("Update Appointment Status")
        self.update_status_button.clicked.connect(self.update_appointment_status)

        layout.addWidget(QLabel("New Appointment Status:"))
        layout.addWidget(self.appointment_status)
        layout.addWidget(self.update_status_button)
        layout.addWidget(self.appointment_table)
        self.load_appointments()
        self.load_appointment_options()

  def load_appointment_options(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Load patients
            cursor.execute("""
                SELECT patient_id, first_name, last_name
                FROM hospital.patients
                ORDER BY first_name, last_name
            """)

            patients = cursor.fetchall()
            self.appointment_patient.clear()

            for patient in patients:
                patient_id, first_name, last_name = patient
                self.appointment_patient.addItem(
                    f"{first_name} {last_name}",
                    patient_id
                )

            # Load doctors
            cursor.execute("""
                SELECT doctor_id, first_name, last_name
                FROM hospital.doctors
                ORDER BY first_name, last_name
            """)

            doctors = cursor.fetchall()
            self.appointment_doctor.clear()

            for doctor in doctors:
                doctor_id, first_name, last_name = doctor
                self.appointment_doctor.addItem(
                    f"Dr. {first_name} {last_name}",
                    doctor_id
                )

            cursor.close()
            conn.close()

        except Exception as error:
            QMessageBox.critical(
                self, "Database Error", str(error)
            )
  def load_appointments(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    a.appointment_id,
                    p.first_name || ' ' || p.last_name,
                    d.first_name || ' ' || d.last_name,
                    a.appointment_date,
                    a.reason,
                    a.status
                FROM hospital.appointments a
                JOIN hospital.patients p
                    ON a.patient_id = p.patient_id
                JOIN hospital.doctors d
                    ON a.doctor_id = d.doctor_id
                ORDER BY a.appointment_date DESC
            """)

            appointments = cursor.fetchall()
            self.appointment_table.setRowCount(len(appointments))

            for row, appointment in enumerate(appointments):
                for column, value in enumerate(appointment):
                    item = QTableWidgetItem(
                        str(value) if value is not None else ""
                    )
                    self.appointment_table.setItem(row, column, item)

            self.appointment_table.resizeColumnsToContents()

            cursor.close()
            conn.close()

        except Exception as error:
            QMessageBox.critical(
                self, "Database Error", str(error)
            )

  def update_appointment_status(self):
            selected_row = self.appointment_table.currentRow()

            if selected_row < 0:
                QMessageBox.warning(
                    self,
                    "No Appointment Selected",
                    "Please select an appointment from the table."
                )
                return

            appointment_item = self.appointment_table.item(selected_row, 0)

            if appointment_item is None:
                QMessageBox.warning(
                    self,
                    "Invalid Selection",
                    "Could not read the selected appointment ID."
                )
                return

            appointment_id = appointment_item.text()
            new_status = self.appointment_status.currentText()

            conn = None
            cursor = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Could not connect to the database.")

                cursor = conn.cursor()

                cursor.execute(
                    """
                    UPDATE hospital.appointments
                    SET status = %s
                    WHERE appointment_id = %s
                    """,
                    (new_status, appointment_id)
                )

                if cursor.rowcount == 0:
                    raise Exception("Appointment was not found.")

                conn.commit()

                self.load_appointments()

                QMessageBox.information(
                    self,
                    "Success",
                    "Appointment status updated successfully."
                )

            except Exception as error:
                if conn:
                    conn.rollback()

                QMessageBox.critical(
                    self,
                    "Database Error",
                    str(error)
                )

            finally:
                if cursor:
                    cursor.close()

                if conn:
                    conn.close()

  def create_payment_page(self, layout):
        form = QFormLayout()
        # Payment summary section
        self.payment_summary = QLabel("Loading payment summary...")
        self.payment_summary.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #174A7E;
            padding: 10px;
            background-color: #EAF3FF;
            border-radius: 8px;
        """)

        layout.addWidget(self.payment_summary)

        self.payment_appointment = QComboBox()
        self.payment_amount = QLineEdit()
        self.payment_method = QComboBox()
        self.payment_status = QComboBox()
        self.payment_reference = QLineEdit()

        self.payment_amount.setPlaceholderText("Enter payment amount")
        self.payment_reference.setPlaceholderText("Enter reference number")

        self.payment_method.addItems([
          "Cash",
          "Mobile Money",
          "Bank Transfer",
          "Card"
            ])

        self.payment_status.addItems([
            "Pending",
            "Paid",
            "Failed",
            "Refunded"
            ])

        form.addRow("Appointment:", self.payment_appointment)
        form.addRow("Amount:", self.payment_amount)
        form.addRow("Payment Method:", self.payment_method)
        form.addRow("Payment Status:", self.payment_status)
        form.addRow("Reference Number:", self.payment_reference)

        layout.addLayout(form)

        self.payment_register_button = QPushButton("Save Payment")
        self.payment_register_button.clicked.connect(self.register_payment)
        layout.addWidget(self.payment_register_button)

        self.payment_search = QLineEdit()
        self.payment_search.setPlaceholderText(
            "Search payments by ID, appointment, amount, status or reference..."
        )
        self.payment_search.textChanged.connect(self.filter_payment_table)
        layout.addWidget(self.payment_search)

        self.payment_table = QTableWidget()
        self.payment_table.setColumnCount(7)
        self.payment_table.setHorizontalHeaderLabels([
            "Payment ID",
            "Appointment",
            "Amount",
            "Method",
            "Status",
            "Payment Date",
            "Reference"
            ])

        layout.addWidget(self.payment_table)

        self.load_payment_options()
        self.load_payments()
        self.update_payment_summary()

  def update_payment_summary(self):
      conn = None
      cursor = None

      try:
          conn = get_connection()

          if conn is None:
              self.payment_summary.setText(
                  "Unable to load payment summary."
              )
              return

          cursor = conn.cursor()

          cursor.execute("""
              SELECT
                  COALESCE(SUM(amount) FILTER (
                      WHERE payment_status = 'Paid'
                  ), 0),
                  COUNT(*) FILTER (
                      WHERE payment_status = 'Paid'
                  ),
                  COUNT(*) FILTER (
                      WHERE payment_status = 'Pending'
                  ),
                  COUNT(*) FILTER (
                      WHERE payment_status = 'Failed'
                  )
              FROM hospital.payments
          """)

          revenue, paid, pending, failed = cursor.fetchone()

          self.payment_summary.setText(
              f"Revenue Collected: {revenue:,.2f}   |   "
              f"Paid: {paid}   |   "
              f"Pending: {pending}   |   "
              f"Failed: {failed}"
          )

      except Exception as error:
          self.payment_summary.setText(
              f"Payment summary unavailable: {error}"
          )

      finally:
          if cursor:
              cursor.close()
          if conn:
              conn.close()

  def filter_payment_table(self, text):
      search_text = text.strip().lower()

      for row in range(self.payment_table.rowCount()):
          match_found = False

          for column in range(self.payment_table.columnCount()):
              item = self.payment_table.item(row, column)

              if item and search_text in item.text().lower():
                  match_found = True
                  break

          self.payment_table.setRowHidden(row, not match_found)

  def load_payment_options(self):
            conn = None
            cursor = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Could not connect to database.")

                cursor = conn.cursor()

                cursor.execute("""
                    SELECT a.appointment_id,
                           p.first_name || ' ' || p.last_name,
                           a.appointment_date
                    FROM hospital.appointments a
                    JOIN hospital.patients p
                        ON a.patient_id = p.patient_id
                    ORDER BY a.appointment_date DESC
                """)

                appointments = cursor.fetchall()
                self.payment_appointment.clear()

                for appointment_id, patient_name, appointment_date in appointments:
                    self.payment_appointment.addItem(
                        f"{patient_name} - {appointment_date}",
                        appointment_id
                    )

            except Exception as error:
                QMessageBox.critical(self, "Database Error", str(error))

            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

  def register_payment(self):
            appointment_id = self.payment_appointment.currentData()
            amount_text = self.payment_amount.text().strip()
            reference = self.payment_reference.text().strip()

            if appointment_id is None:
                QMessageBox.warning(
                    self,
                    "Validation Error",
                    "Please select an appointment."
                )
                return

            try:
                amount = float(amount_text)

                if amount <= 0:
                    raise ValueError

            except ValueError:
                QMessageBox.warning(
                    self,
                    "Invalid Amount",
                    "Please enter a valid amount greater than zero."
                )
                return

            conn = None
            cursor = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Could not connect to database.")

                cursor = conn.cursor()

                cursor.execute(
                    """
                    INSERT INTO hospital.payments
                    (appointment_id, amount, payment_method,
                     payment_status, reference_number)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        appointment_id,
                        amount,
                        self.payment_method.currentText(),
                        self.payment_status.currentText(),
                        reference if reference else None
                    )
                )

                conn.commit()

                self.payment_amount.clear()
                self.payment_reference.clear()

                self.load_payments()
                self.update_payment_summary()

                QMessageBox.information(
                    self,
                    "Success",
                    "Payment saved successfully."
                )

            except Exception as error:
                if conn:
                    conn.rollback()

                QMessageBox.critical(
                    self,
                    "Payment Error",
                    str(error)
                )

            finally:
                if cursor:
                    cursor.close()

                if conn:
                    conn.close()

  def load_payments(self):
            conn = None
            cursor = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Could not connect to database.")

                cursor = conn.cursor()

                cursor.execute("""
                    SELECT payment_id,
                           appointment_id,
                           amount,
                           payment_method,
                           payment_status,
                           payment_date,
                           reference_number
                    FROM hospital.payments
                    ORDER BY payment_id DESC
                """)

                payments = cursor.fetchall()
                self.payment_table.setRowCount(len(payments))

                for row, payment in enumerate(payments):
                    for column, value in enumerate(payment):
                        item = QTableWidgetItem(
                            str(value) if value is not None else ""
                        )
                        self.payment_table.setItem(row, column, item)

                self.payment_table.resizeColumnsToContents()

            except Exception as error:
                QMessageBox.critical(
                    self, "Database Error", str(error)
                )

            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

  def load_payment_options(self):
            try:
             conn = get_connection()

             if conn is None:
                raise Exception("Could not connect to database.")

             cursor = conn.cursor()

             cursor.execute("""
                SELECT a.appointment_id,
                       p.first_name || ' ' || p.last_name,
                       a.appointment_date
                FROM hospital.appointments a
                JOIN hospital.patients p
                    ON a.patient_id = p.patient_id
                ORDER BY a.appointment_date DESC
              """)

             appointments = cursor.fetchall()

             self.payment_appointment.clear()

             for appointment_id, patient_name, appointment_date in appointments:
                self.payment_appointment.addItem(
                    f"{patient_name} - {appointment_date}",
                    appointment_id
                )

             cursor.close()
             conn.close()

            except Exception as error:
             QMessageBox.critical(
                self, "Database Error", str(error)
              )

  def register_payment(self):
            appointment_id = self.payment_appointment.currentData()
            amount_text = self.payment_amount.text().strip()
            reference = self.payment_reference.text().strip()

            if appointment_id is None:
                QMessageBox.warning(
                    self, "Validation Error",
                    "Please select an appointment."
                )
                return

            try:
                amount = float(amount_text)
                if amount <= 0:
                    raise ValueError

            except ValueError:
                QMessageBox.warning(
                    self, "Invalid Amount",
                    "Please enter a valid amount greater than zero."
                )
                return

            conn = None
            cursor = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Could not connect to database.")

                cursor = conn.cursor()

                cursor.execute(
                    """
                    INSERT INTO hospital.payments
                    (appointment_id, amount, payment_method,
                     payment_status, reference_number)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        appointment_id,
                        amount,
                        self.payment_method.currentText(),
                        self.payment_status.currentText(),
                        reference if reference else None
                    )
                )

                conn.commit()

                self.payment_amount.clear()
                self.payment_reference.clear()
                self.load_payments()

                QMessageBox.information(
                    self, "Success",
                    "Payment saved successfully."
                )

            except Exception as error:
                if conn:
                    conn.rollback()

                QMessageBox.critical(
                    self, "Payment Error", str(error)
                )

            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

  def load_payments(self):
          try:
            conn = get_connection()

            if conn is None:
                raise Exception("Could not connect to database.")

            cursor = conn.cursor()

            cursor.execute("""
                SELECT payment_id,
                       appointment_id,
                       amount,
                       payment_method,
                       payment_status,
                       payment_date,
                       reference_number
                FROM hospital.payments
                ORDER BY payment_id DESC
            """)

            payments = cursor.fetchall()

            self.payment_table.setRowCount(len(payments))

            for row, payment in enumerate(payments):
                for column, value in enumerate(payment):
                    item = QTableWidgetItem(
                        str(value) if value is not None else ""
                    )
                    self.payment_table.setItem(row, column, item)

            self.payment_table.resizeColumnsToContents()

            cursor.close()
            conn.close()

          except Exception as error:
            QMessageBox.critical(
              self, "Database Error", str(error)
            )



  def create_prescription_page(self, layout):
        title = QLabel("Prescriptions")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #1b3a5b;"
        )
        layout.addWidget(title)

        form = QFormLayout()

        self.prescription_record = QComboBox()
        self.prescription_medication = QComboBox()
        self.prescription_dosage = QLineEdit()
        self.prescription_frequency = QLineEdit()
        self.prescription_duration = QLineEdit()
        self.prescription_quantity = QLineEdit()
        self.prescription_instructions = QLineEdit()
        self.prescription_notes = QLineEdit()

        self.prescription_dosage.setPlaceholderText("Enter dosage")
        self.prescription_frequency.setPlaceholderText("Enter frequency")
        self.prescription_duration.setPlaceholderText("Enter duration")
        self.prescription_quantity.setPlaceholderText("Enter quantity")
        self.prescription_instructions.setPlaceholderText("Enter instructions")
        self.prescription_notes.setPlaceholderText("Enter notes")

        form.addRow("Medical Record:", self.prescription_record)
        form.addRow("Medication:", self.prescription_medication)
        form.addRow("Dosage:", self.prescription_dosage)
        form.addRow("Frequency:", self.prescription_frequency)
        form.addRow("Duration:", self.prescription_duration)
        form.addRow("Quantity:", self.prescription_quantity)
        form.addRow("Instructions:", self.prescription_instructions)
        form.addRow("Notes:", self.prescription_notes)

        layout.addLayout(form)

        self.prescription_save_button = QPushButton("Save Prescription")
        layout.addWidget(self.prescription_save_button)

        self.prescription_save_button.clicked.connect(
            self.save_prescription
        )

        self.prescription_table = QTableWidget()
        self.prescription_table.setColumnCount(7)
        self.prescription_table.setHorizontalHeaderLabels([
            "Prescription ID",
            "Record ID",
            "Medication",
            "Dosage",
            "Frequency",
            "Duration",
            "Quantity"
        ])

        layout.addWidget(self.prescription_table)

        self.load_prescription_records()
        self.load_prescription_medications()
        self.load_prescriptions()

  def load_prescriptions(self):
          try:
            conn = get_connection()
            if conn is None:
                raise Exception("Could not connect to the database.")

            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    p.prescription_id,
                    p.record_id,
                    m.medication_name,
                    pi.dosage,
                    pi.frequency,
                    pi.duration,
                    pi.quantity
                FROM hospital.prescriptions p
                JOIN hospital.prescription_items pi
                    ON p.prescription_id = pi.prescription_id
                JOIN hospital.medications m
                    ON pi.medication_id = m.medication_id
                ORDER BY p.prescription_id DESC
            """)

            prescriptions = cursor.fetchall()

            self.prescription_table.setRowCount(len(prescriptions))

            for row, prescription in enumerate(prescriptions):
                for column, value in enumerate(prescription):
                    item = QTableWidgetItem(str(value))
                    self.prescription_table.setItem(row, column, item)

            self.prescription_table.resizeColumnsToContents()

            cursor.close()
            conn.close()

          except Exception as error:
            QMessageBox.critical(
                self, "Database Error", str(error)
            )


  def save_prescription(self):
        record_id = self.prescription_record.currentData()
        medication_id = self.prescription_medication.currentData()

        dosage = self.prescription_dosage.text().strip()
        frequency = self.prescription_frequency.text().strip()
        duration = self.prescription_duration.text().strip()
        quantity_text = self.prescription_quantity.text().strip()
        instructions = self.prescription_instructions.text().strip()
        notes = self.prescription_notes.text().strip()

        if record_id is None or medication_id is None:
            QMessageBox.warning(
                self,
                "Missing Information",
                "Please select a medical record and medication."
            )
            return

        if not all([dosage, frequency, duration, quantity_text]):
            QMessageBox.warning(
                self,
                "Missing Information",
                "Please complete dosage, frequency, duration and quantity."
            )
            return

        try:
            quantity = int(quantity_text)
            if quantity <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(
                self,
                "Invalid Quantity",
                "Quantity must be a positive whole number."
            )
            return

        conn = None
        cursor = None

        try:
            conn = get_connection()

            if conn is None:
                raise Exception("Could not connect to the database.")

            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO hospital.prescriptions (record_id, notes)
                VALUES (%s, %s)
                RETURNING prescription_id
            """, (record_id, notes))

            prescription_id = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO hospital.prescription_items
                (prescription_id, medication_id, dosage,
                 frequency, duration, quantity, instructions)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                prescription_id,
                medication_id,
                dosage,
                frequency,
                duration,
                quantity,
                instructions
            ))

            conn.commit()

            QMessageBox.information(
                self,
                "Success",
                "Prescription saved successfully."
            )

            self.prescription_dosage.clear()
            self.prescription_frequency.clear()
            self.prescription_duration.clear()
            self.prescription_quantity.clear()
            self.prescription_instructions.clear()
            self.prescription_notes.clear()

            self.load_prescriptions()

        except Exception as error:
            if conn:
                conn.rollback()

            QMessageBox.critical(
                self,
                "Database Error",
                str(error)
            )

        finally:
            if cursor:
                cursor.close()

            if conn:
                conn.close()



  def create_medical_records_page(self, layout):
         title = QLabel("Medical Records")
         title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1b3a5b;")
         layout.addWidget(title)

         form = QFormLayout()

         self.record_appointment = QComboBox()
         self.record_diagnosis = QLineEdit()
         self.record_treatment = QLineEdit()
         self.record_notes = QLineEdit()

         self.record_diagnosis.setPlaceholderText("Enter diagnosis")
         self.record_treatment.setPlaceholderText("Enter treatment")
         self.record_notes.setPlaceholderText("Enter medical notes")

         form.addRow("Appointment:", self.record_appointment)
         form.addRow("Diagnosis:", self.record_diagnosis)
         form.addRow("Treatment:", self.record_treatment)
         form.addRow("Notes:", self.record_notes)

         layout.addLayout(form)

         self.record_save_button = QPushButton("Save Medical Record")
         layout.addWidget(self.record_save_button)

         self.record_save_button.clicked.connect(self.save_medical_record)

         self.record_table = QTableWidget()
         self.record_table.setColumnCount(6)
         self.record_table.setHorizontalHeaderLabels([
            "Record ID", "Appointment ID", "Diagnosis",
            "Treatment", "Notes", "Date Recorded"
         ])
         layout.addWidget(self.record_table)

         self.load_record_appointments()
         self.load_medical_records()

  def load_record_appointments(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    a.appointment_id,
                    p.first_name || ' ' || p.last_name,
                    a.appointment_date
                FROM hospital.appointments a
                JOIN hospital.patients p
                    ON a.patient_id = p.patient_id
                LEFT JOIN hospital.medical_records mr
                    ON a.appointment_id = mr.appointment_id
                WHERE mr.record_id IS NULL
                ORDER BY a.appointment_date DESC
            """)
            appointments = cursor.fetchall()
            self.record_appointment.clear()

            for appointment_id, patient_name, appointment_date in appointments:
                self.record_appointment.addItem(
                    f"{patient_name} - {appointment_date}",
                    appointment_id
                )

            cursor.close()
            conn.close()

        except Exception as error:
            QMessageBox.critical(self, "Database Error", str(error))

  def save_medical_record(self):
        appointment_id = self.record_appointment.currentData()
        diagnosis = self.record_diagnosis.text().strip()
        treatment = self.record_treatment.text().strip()
        notes = self.record_notes.text().strip()

        if appointment_id is None or not diagnosis or not treatment:
            QMessageBox.warning(
                self,
                "Missing Information",
                "Select an appointment and enter diagnosis and treatment."
            )
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO hospital.medical_records
                (appointment_id, diagnosis, treatment, notes)
                VALUES (%s, %s, %s, %s)
            """, (appointment_id, diagnosis, treatment, notes))

            conn.commit()
            cursor.close()
            conn.close()

            QMessageBox.information(
                self,
                "Success",
                "Medical record saved successfully."
            )

            self.record_diagnosis.clear()
            self.record_treatment.clear()
            self.record_notes.clear()

            self.load_medical_records()
            self.load_record_appointments()

        except Exception as error:
            QMessageBox.critical(self, "Database Error", str(error))

  def load_medical_records(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT record_id, appointment_id, diagnosis,
                       treatment, notes, recorded_at
                FROM hospital.medical_records
                ORDER BY record_id DESC
            """)

            records = cursor.fetchall()
            self.record_table.setRowCount(len(records))

            for row, record in enumerate(records):
                for column, value in enumerate(record):
                    item = QTableWidgetItem(
                        str(value) if value is not None else ""
                    )
                    self.record_table.setItem(row, column, item)

            self.record_table.resizeColumnsToContents()

            cursor.close()
            conn.close()

        except Exception as error:
            QMessageBox.critical(self, "Database Error", str(error))

  def load_prescription_records(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT mr.record_id,
                       p.first_name || ' ' || p.last_name ||
                       ' - Record #' || mr.record_id
                FROM hospital.medical_records mr
                JOIN hospital.appointments a
                    ON mr.appointment_id = a.appointment_id
                JOIN hospital.patients p
                    ON a.patient_id = p.patient_id
                ORDER BY mr.record_id DESC
            """)

            records = cursor.fetchall()

            self.prescription_record.clear()

            for record_id, display_name in records:
                self.prescription_record.addItem(
                    display_name, record_id
                )

            cursor.close()
            conn.close()

        except Exception as error:
            QMessageBox.critical(
                self, "Database Error", str(error)
            )

  def load_prescription_medications(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT medication_id, medication_name
                FROM hospital.medications
                ORDER BY medication_name
            """)

            medications = cursor.fetchall()

            self.prescription_medication.clear()

            for medication_id, medication_name in medications:
                self.prescription_medication.addItem(
                    medication_name, medication_id
                )

            cursor.close()
            conn.close()

        except Exception as error:
            QMessageBox.critical(
                self, "Database Error", str(error)
            )


if __name__ == "__main__":

    app = QApplication(sys.argv)
    print("QApplication created.")

    window = HospitalManagementSystem()
    print("Hospital window created.")

    window.show()
    print("Hospital window displayed.")

    sys.exit(app.exec())



