from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QLineEdit, QMessageBox, QAbstractItemView
from PyQt6.QtCore import Qt

class RoomMgmtView(QWidget):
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
        header_label = QLabel("🏨 ROOM MANAGEMENT")
        header_label.setStyleSheet("color: white; font-size: 18px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(header_label)
        main_layout.addWidget(header_frame)

        # Stats Banner
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(10)
        
        self.stat_labels = {}
        stats_data = [
            ("Total", "#5B9BD5"), ("Available", "#4CAF50"), 
            ("Occupied", "#F44336"), ("Reserved", "#FF9800"), 
            ("Maintenance", "#9E9E9E")
        ]
        
        for name, color in stats_data:
            lbl = QLabel(f"{name}: 0")
            lbl.setStyleSheet(f"background-color: {color}; color: white; font-size: 11px; font-weight: bold; border-radius: 10px; padding: 4px 12px;")
            stats_layout.addWidget(lbl)
            self.stat_labels[name.lower()] = lbl
            
        stats_layout.addStretch()
        main_layout.addLayout(stats_layout)

        # Filter Bar
        filter_frame = QFrame()
        filter_frame.setStyleSheet("background-color: white; border-radius: 5px; padding: 5px;")
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(5, 5, 5, 5)
        
        self.filters = []
        placeholders = ["Room #", "Type", "Status", "Floor"]
        for p in placeholders:
            le = QLineEdit()
            le.setPlaceholderText(p)
            le.setStyleSheet("border: 1px solid #CCC; border-radius: 3px; padding: 4px; color: black;")
            filter_layout.addWidget(le)
            self.filters.append(le)
            
        apply_btn = QPushButton("Apply Filters")
        apply_btn.setStyleSheet("background-color: #5B9BD5; color: white; font-weight: bold; border-radius: 3px; padding: 5px 10px;")
        apply_btn.clicked.connect(self.controller.apply_filters)
        
        clear_btn = QPushButton("🗑️")
        clear_btn.setStyleSheet("background-color: #E0E0E0; border-radius: 3px; padding: 5px 10px;")
        clear_btn.clicked.connect(self.controller.clear_filters)
        
        filter_layout.addWidget(apply_btn)
        filter_layout.addWidget(clear_btn)
        main_layout.addWidget(filter_frame)

        # Main Table
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "ID", "Room #", "Type", "Display Name", "Floor", "Status", "Bed Type", "Price/Night", "Actions"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        # ID column is smaller
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setStyleSheet("""
            QTableWidget { background-color: white; color: black; border-radius: 5px; }
            QTableWidget::item { color: black; }
            QHeaderView::section { background-color: #1A1A5A; color: white; font-weight: bold; border: 1px solid white; }
        """)
        main_layout.addWidget(self.table)

        # Bottom Action Bar
        action_layout = QHBoxLayout()
        
        refresh_btn = QPushButton("Refresh Data")
        refresh_btn.setStyleSheet("background-color: #5B9BD5; color: white; font-weight: bold; border-radius: 4px; padding: 8px 15px;")
        refresh_btn.clicked.connect(self.controller.load_data)
        
        export_btn = QPushButton("Export Report")
        export_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; border-radius: 4px; padding: 8px 15px;")
        export_btn.clicked.connect(self.controller.export_csv)
        
        add_btn = QPushButton("➕ Add Room")
        add_btn.setStyleSheet("background-color: #FFC107; color: black; font-weight: bold; border-radius: 4px; padding: 8px 15px;")
        add_btn.clicked.connect(self.controller.add_room)
        
        action_layout.addWidget(refresh_btn)
        action_layout.addWidget(export_btn)
        action_layout.addWidget(add_btn)
        action_layout.addStretch()
        main_layout.addLayout(action_layout)

    def display_message(self, message):
        QMessageBox.information(self, "Info", message)
