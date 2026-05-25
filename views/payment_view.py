from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QLineEdit, QMessageBox, QAbstractItemView
from PyQt6.QtCore import Qt

class PaymentView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)

        # Header Section
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #1A1A5A; border-radius: 5px; padding: 10px; border: 1px solid #5B9BD5;")
        header_layout = QVBoxLayout(header_frame)
        header_label = QLabel("PAYMENT PROCESSING")
        header_label.setStyleSheet("color: white; font-size: 18px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(header_label)
        main_layout.addWidget(header_frame)

        # Main Table Header
        db_header = QLabel("PAYMENT DATABASE")
        db_header.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        main_layout.addWidget(db_header)

        # Top Table (Payments)
        self.top_table = QTableWidget()
        self.top_table.setColumnCount(10)
        self.top_table.setHorizontalHeaderLabels([
            "Receipt #", "Reservation ID", "Guest Name", "Room #", "Room Type", 
            "Amount", "Payment Method", "Payment Date", "Status", "Amount Paid"
        ])
        self.top_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.top_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.top_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.top_table.setStyleSheet("""
            QTableWidget { background-color: white; color: black; border-radius: 5px; }
            QTableWidget::item { color: black; }
            QHeaderView::section { background-color: #1A1A5A; color: white; font-weight: bold; border: 1px solid white; }
        """)
        main_layout.addWidget(self.top_table)

        # Load Button & Stats
        mid_layout = QHBoxLayout()
        
        self.load_btn = QPushButton("LOAD PAYMENT DATA")
        self.load_btn.setStyleSheet("""
            QPushButton { background-color: #5B9BD5; color: white; font-weight: bold; padding: 6px 12px; border-radius: 4px; }
            QPushButton:hover { background-color: #1A1A5A; }
        """)
        self.load_btn.clicked.connect(self.controller.load_data)
        mid_layout.addWidget(self.load_btn)
        
        mid_layout.addStretch()
        
        self.stats_label = QLabel("Today's Payments: 0 |  Total Revenue: P0.00")
        self.stats_label.setStyleSheet("color: white; font-size: 12px; font-weight: bold;")
        mid_layout.addWidget(self.stats_label)
        
        main_layout.addLayout(mid_layout)

        # Search Area
        search_frame = QFrame()
        search_frame.setStyleSheet("background-color: white; border: 2px solid #5B9BD5; border-radius: 5px;")
        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(10, 5, 10, 5)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by guest name, reservation ID, or room number...")
        self.search_input.setStyleSheet("border: none; color: black;")
        
        self.search_btn = QPushButton("🔍 SEARCH")
        self.search_btn.setStyleSheet("background-color: #5B9BD5; color: white; font-weight: bold; padding: 5px 10px; border-radius: 3px;")
        self.search_btn.clicked.connect(self.controller.search)
        
        self.refresh_btn = QPushButton("🔄 REFRESH")
        self.refresh_btn.setStyleSheet("background-color: #5B9BD5; color: white; font-weight: bold; padding: 5px 10px; border-radius: 3px;")
        self.refresh_btn.clicked.connect(self.controller.load_data)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_btn)
        search_layout.addWidget(self.refresh_btn)
        main_layout.addWidget(search_frame)

        # Bottom Action Table (Reservations)
        self.bottom_table = QTableWidget()
        self.bottom_table.setColumnCount(11)
        self.bottom_table.setHorizontalHeaderLabels([
            "ID", "Guest", "Room #", "Room Type", "Check-in", "Check-out", 
            "Status", "Total Price", "Amount Paid", "Payment Status", "Action"
        ])
        self.bottom_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.bottom_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.bottom_table.setAlternatingRowColors(True)
        self.bottom_table.setStyleSheet("""
            QTableWidget { 
                background-color: white; 
                alternate-background-color: #000033;
                color: black; 
                border-radius: 5px; 
            }
            QTableWidget::item { color: black; }
            QTableWidget::item:alternate { color: white; }
            QHeaderView::section { background-color: #5B9BD5; color: white; font-weight: bold; border-bottom: 1px solid white; }
        """)
        main_layout.addWidget(self.bottom_table)

    def display_message(self, message):
        QMessageBox.information(self, "Payment Info", message)
