from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QLineEdit, QComboBox, QDateEdit, QSpinBox, QScrollArea, QPushButton, QGridLayout, QMessageBox
from PyQt6.QtCore import Qt, QDate

class ReserveView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background-color: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(15)

        # Header Section
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #1E3A8A; border-radius: 10px; padding: 15px;")
        header_layout = QVBoxLayout(header_frame)
        header_label = QLabel("RESERVE A ROOM")
        header_label.setStyleSheet("color: white; font-size: 20px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(header_label)
        scroll_layout.addWidget(header_frame)

        # Main Form Card
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame { background-color: white; border-radius: 10px; border: 1px solid #1E3A8A; }
            QLabel { color: #1E3A8A; font-weight: bold; font-size: 11px; border: none; }
            QLineEdit, QComboBox, QDateEdit, QSpinBox {
                border: 1px solid #A6A6A6;
                border-radius: 4px;
                padding: 8px;
                background-color: white;
                color: black;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #5B9BD5;
                selection-color: white;
                outline: 0px;
            }
            QCalendarWidget QWidget {
                color: black;
                background-color: white;
            }
            QCalendarWidget QToolButton {
                color: white;
                background-color: #1E3A8A;
                font-weight: bold;
                border-radius: 4px;
            }
            QCalendarWidget QToolButton::hover {
                background-color: #5B9BD5;
            }
            QCalendarWidget QMenu {
                color: black;
                background-color: white;
            }
            QCalendarWidget QSpinBox {
                color: black;
                background-color: white;
            }
            QCalendarWidget QAbstractItemView:enabled {
                color: black;
                background-color: white;
                selection-background-color: #5B9BD5;
                selection-color: white;
            }
        """)
        form_layout = QGridLayout(form_frame)
        form_layout.setContentsMargins(30, 30, 30, 30)
        form_layout.setSpacing(20)

        # Row 0
        form_layout.addWidget(QLabel("👤 Guest Name:"), 0, 0)
        self.guest_name_input = QLineEdit()
        self.guest_name_input.setPlaceholderText("Enter guest full name")
        form_layout.addWidget(self.guest_name_input, 0, 1)

        form_layout.addWidget(QLabel("Contact Number:"), 0, 2)
        self.contact_input = QLineEdit()
        self.contact_input.setPlaceholderText("Enter contact number")
        form_layout.addWidget(self.contact_input, 0, 3)

        # Row 1
        form_layout.addWidget(QLabel("🛏Room Type:"), 1, 0)
        self.room_type_cb = QComboBox()
        self.room_type_cb.currentIndexChanged.connect(self.controller.update_available_rooms)
        form_layout.addWidget(self.room_type_cb, 1, 1)

        form_layout.addWidget(QLabel("Nationality:"), 1, 2)
        self.nationality_input = QLineEdit()
        self.nationality_input.setPlaceholderText("Enter nationality")
        form_layout.addWidget(self.nationality_input, 1, 3)

        # Row 2
        form_layout.addWidget(QLabel("Bed Type:"), 2, 0)
        self.bed_type_cb = QComboBox()
        form_layout.addWidget(self.bed_type_cb, 2, 1)

        form_layout.addWidget(QLabel("Breakfast:"), 2, 2)
        self.breakfast_cb = QComboBox()
        self.breakfast_cb.currentIndexChanged.connect(self.controller.calculate_price)
        form_layout.addWidget(self.breakfast_cb, 2, 3)

        # Row 3
        form_layout.addWidget(QLabel("Room Number:"), 3, 0)
        self.room_number_cb = QComboBox()
        form_layout.addWidget(self.room_number_cb, 3, 1)

        form_layout.addWidget(QLabel("Check-in Date:"), 3, 2)
        self.checkin_date = QDateEdit()
        self.checkin_date.setCalendarPopup(True)
        self.checkin_date.setDate(QDate.currentDate())
        self.checkin_date.dateChanged.connect(self.controller.calculate_price)
        form_layout.addWidget(self.checkin_date, 3, 3)

        # Row 4
        form_layout.addWidget(QLabel("Number of Guests:"), 4, 0)
        self.num_guests = QSpinBox()
        self.num_guests.setMinimum(1)
        self.num_guests.valueChanged.connect(self.controller.calculate_price)
        form_layout.addWidget(self.num_guests, 4, 1)

        form_layout.addWidget(QLabel("Check-out Date:"), 4, 2)
        self.checkout_date = QDateEdit()
        self.checkout_date.setCalendarPopup(True)
        self.checkout_date.setDate(QDate.currentDate().addDays(1))
        self.checkout_date.dateChanged.connect(self.controller.calculate_price)
        form_layout.addWidget(self.checkout_date, 4, 3)

        # Row 5 (Special Requests spanning across)
        req_layout = QHBoxLayout()
        req_lbl = QLabel("Special Requests:")
        req_lbl.setFixedWidth(120)
        self.requests_input = QLineEdit()
        req_layout.addWidget(req_lbl)
        req_layout.addWidget(self.requests_input)
        
        # A container to hold the special requests across both columns cleanly
        req_container = QWidget()
        req_container.setStyleSheet("border: none;")
        req_container.setLayout(req_layout)
        form_layout.addWidget(req_container, 5, 0, 1, 4)

        scroll_layout.addWidget(form_frame)

        # Price Banner
        self.price_banner = QFrame()
        self.price_banner.setStyleSheet("background-color: #1E3A8A; border-radius: 5px; padding: 10px;")
        price_layout = QVBoxLayout(self.price_banner)
        self.price_label = QLabel("ESTIMATED PRICE: P0.00 for 1 night(s)")
        self.price_label.setStyleSheet("color: #F5A623; font-size: 16px; font-weight: bold;")
        self.price_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        price_layout.addWidget(self.price_label)
        scroll_layout.addWidget(self.price_banner)
        
        # Availability Status
        self.avail_banner = QFrame()
        self.avail_banner.setStyleSheet("background-color: white; border: 1px solid #4CAF50; border-radius: 3px; padding: 5px;")
        avail_layout = QVBoxLayout(self.avail_banner)
        self.avail_label = QLabel("0 room(s) available")
        self.avail_label.setStyleSheet("color: #4CAF50; font-size: 11px;")
        avail_layout.addWidget(self.avail_label)
        scroll_layout.addWidget(self.avail_banner)
        
        # Submit Button
        submit_btn = QPushButton("Submit Reservation")
        submit_btn.setStyleSheet("""
            QPushButton {
                background-color: #0d6efd;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #0b5ed7; }
        """)
        submit_btn.clicked.connect(self.controller.submit_reservation)
        scroll_layout.addWidget(submit_btn)

        scroll_layout.addStretch()
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)

    def update_price_banner(self, price, nights):
        self.price_label.setText(f"ESTIMATED PRICE: P{price:,.2f} for {nights} night(s)")

    def update_availability_label(self, count):
        if count > 0:
            self.avail_banner.setStyleSheet("background-color: white; border: 1px solid #4CAF50; border-radius: 3px; padding: 5px;")
            self.avail_label.setStyleSheet("color: #4CAF50; font-size: 11px;")
            self.avail_label.setText(f"✅ {count} room(s) available")
        else:
            self.avail_banner.setStyleSheet("background-color: white; border: 1px solid red; border-radius: 3px; padding: 5px;")
            self.avail_label.setStyleSheet("color: red; font-size: 11px;")
            self.avail_label.setText(f"❌ 0 room(s) available")

    def display_message(self, message):
        QMessageBox.information(self, "Info", message)
