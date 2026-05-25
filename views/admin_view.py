from PyQt6.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QLabel, QPushButton, QMessageBox
from PyQt6.QtCore import Qt

class AdminView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Admin Dashboard")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        buttons = [
            ("Manage User Accounts", self.controller.manage_users),
            ("Monitor Database/Reports", self.controller.monitor_database),
            ("Oversee Payments", self.controller.oversee_payments),
            ("Manage Room Inventory", self.controller.manage_inventory),
            ("Handle Check-in/Check-out", self.controller.handle_checkin_checkout),
            ("Administer Maintenance Logs", self.controller.administer_maintenance),
            ("Manage Hotel Services", self.controller.manage_services),
            ("Logout", self.controller.logout)
        ]

        grid = QGridLayout()
        grid.setContentsMargins(50, 20, 50, 20)
        grid.setSpacing(15)

        row, col = 0, 0
        for text, command in buttons:
            btn = QPushButton(text)
            btn.setMinimumHeight(50)
            btn.clicked.connect(command)
            grid.addWidget(btn, row, col)
            col += 1
            if col > 1:
                col = 0
                row += 1

        layout.addLayout(grid)
        self.setLayout(layout)

    def display_message(self, message):
        QMessageBox.information(self, "Admin Info", message)

    def display_error(self, message):
        QMessageBox.warning(self, "Error", message)
