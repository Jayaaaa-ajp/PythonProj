from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QLineEdit, QPushButton, QMessageBox, QSpacerItem, QSizePolicy
from PyQt6.QtCore import Qt

class AuthView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.init_ui()

    def init_ui(self):
        # Main layout for the entire content area
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # The White Card
        self.card = QFrame()
        self.card.setObjectName("login_card")
        self.card.setFixedWidth(400)
        self.card.setMinimumHeight(450)
        
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(40, 30, 40, 30)
        card_layout.setSpacing(15)

        # Header
        self.header = QLabel("ACCOUNT LOGIN")
        self.header.setObjectName("login_header")
        self.header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(self.header)

        welcome = QLabel("Welcome to Blue Haven Hotel")
        welcome.setStyleSheet("color: #1E3A8A; font-size: 11px;")
        welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(welcome)
        
        card_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed))

        # Name Input (Hidden for Login)
        self.name_label = QLabel("Full Name:")
        self.name_label.setProperty("class", "form_label")
        card_layout.addWidget(self.name_label)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your full name")
        card_layout.addWidget(self.name_input)
        
        self.name_label.hide()
        self.name_input.hide()

        # Email Input
        email_label = QLabel("Email Address:")
        email_label.setProperty("class", "form_label")
        card_layout.addWidget(email_label)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter your email address")
        card_layout.addWidget(self.email_input)

        # Password Input
        pass_label = QLabel("Password:")
        pass_label.setProperty("class", "form_label")
        card_layout.addWidget(pass_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        card_layout.addWidget(self.password_input)

        # Admin Toggle (Visual only for now)
        admin_toggle_layout = QHBoxLayout()
        admin_toggle_layout.addStretch()
        self.admin_btn = QPushButton("Admin Login?")
        self.admin_btn.setProperty("class", "link_btn")
        self.admin_btn.setStyleSheet("border: 1px solid #A6A6A6; border-radius: 4px; padding: 2px 10px; color: #1E3A8A;")
        self.admin_btn.clicked.connect(lambda: self.email_input.setText("admin@bluehaven.com") if self.is_login_mode else None)
        admin_toggle_layout.addWidget(self.admin_btn)
        admin_toggle_layout.addStretch()
        card_layout.addLayout(admin_toggle_layout)

        # Submit Button
        self.submit_btn = QPushButton("LOGIN TO DASHBOARD")
        self.submit_btn.setObjectName("login_submit_btn")
        self.submit_btn.clicked.connect(self.on_submit_click)
        card_layout.addWidget(self.submit_btn)
        
        # Footer Links
        footer_layout = QHBoxLayout()
        
        self.no_account_lbl = QLabel("Don't have an account?")
        self.no_account_lbl.setStyleSheet("color: #555; font-size: 11px;")
        # Make the label clickable
        self.no_account_lbl.mousePressEvent = self.on_no_account_clicked
        self.no_account_lbl.setCursor(Qt.CursorShape.PointingHandCursor)
        footer_layout.addWidget(self.no_account_lbl)
        
        footer_layout.addStretch()
        
        self.toggle_btn = QPushButton("Create New Account")
        self.toggle_btn.setProperty("class", "link_btn")
        self.toggle_btn.clicked.connect(self.on_toggle_click)
        footer_layout.addWidget(self.toggle_btn)
        
        card_layout.addLayout(footer_layout)

        main_layout.addWidget(self.card)
        self.is_login_mode = True

    def toggle_mode(self, force_login=None):
        if force_login is not None:
            self.is_login_mode = force_login
        else:
            self.is_login_mode = not self.is_login_mode
            
        if self.is_login_mode:
            self.header.setText("ACCOUNT LOGIN")
            self.name_label.hide()
            self.name_input.hide()
            self.submit_btn.setText("LOGIN TO DASHBOARD")
            self.no_account_lbl.setText("Don't have an account?")
            self.toggle_btn.setText("Create New Account")
        else:
            self.header.setText("ACCOUNT REGISTRATION")
            self.name_label.show()
            self.name_input.show()
            self.submit_btn.setText("REGISTER ACCOUNT")
            self.no_account_lbl.setText("Already have an account?")
            self.toggle_btn.setText("Login Here")
            
        self.clear_entries()

    def on_submit_click(self):
        email = self.email_input.text()
        password = self.password_input.text()
        
        if self.is_login_mode:
            self.controller.login(email, password)
        else:
            name = self.name_input.text()
            self.controller.register(email, name, password)

    def on_toggle_click(self):
        self.toggle_mode()
        
    def on_no_account_clicked(self, _checked):
        if self.is_login_mode:
            reply = QMessageBox.question(self, "Create Account", "Do you want to create an account?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.toggle_mode(force_login=False)
        else:
            self.toggle_mode(force_login=True)

    def display_message(self, message):
        QMessageBox.information(self, "Success", message)

    def display_error(self, message):
        QMessageBox.warning(self, "Error", message)

    def clear_entries(self):
        self.name_input.clear()
        self.email_input.clear()
        self.password_input.clear()
