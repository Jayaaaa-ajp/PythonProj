from datetime import datetime
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QLineEdit, QTabWidget, QAbstractItemView
from PyQt6.QtCore import Qt

class AdminPanelView(QWidget):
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
        header_label = QLabel("👑 ADMINISTRATION PANEL 👑")
        header_label.setStyleSheet("color: #FFC107; font-size: 18px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(header_label)
        main_layout.addWidget(header_frame)

        # Tab Widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 2px solid #5B9BD5; border-radius: 5px; background-color: transparent; }
            QTabBar::tab { background-color: #34495E; color: white; padding: 8px 20px; margin-right: 5px; border-top-left-radius: 5px; border-top-right-radius: 5px; font-weight: bold; }
            QTabBar::tab:selected { background-color: #5B9BD5; }
            QTabBar::tab:hover { background-color: #2980B9; }
        """)
        
        # Build Tabs
        self.build_user_mgmt_tab()
        self.build_database_tab()
        self.build_reports_tab()
        
        main_layout.addWidget(self.tabs)

    def build_user_mgmt_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)

        # Search Area
        search_frame = QFrame()
        search_frame.setStyleSheet("background-color: white; border: 2px solid #5B9BD5; border-radius: 5px;")
        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(10, 5, 10, 5)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name or email...")
        self.search_input.setStyleSheet("border: none; color: black; font-size: 12px;")
        
        self.search_btn = QPushButton("🔍 SEARCH")
        self.search_btn.setStyleSheet("background-color: #5B9BD5; color: white; font-weight: bold; padding: 5px 15px; border-radius: 3px;")
        self.search_btn.clicked.connect(self.controller.search)
        
        self.clear_btn = QPushButton("🗑️ CLEAR")
        self.clear_btn.setStyleSheet("background-color: #5B9BD5; color: white; font-weight: bold; padding: 5px 15px; border-radius: 3px;")
        self.clear_btn.clicked.connect(self.controller.load_users)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_btn)
        search_layout.addWidget(self.clear_btn)
        layout.addWidget(search_frame)

        # Users Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Email", "Contact", "Admin", "Joined", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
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
        layout.addWidget(self.table)
        
        self.tabs.addTab(tab, "👥 USER MANAGEMENT")

    def build_database_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)

        # Header
        db_header = QLabel("📊 DATABASE TABLES OVERVIEW")
        db_header.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        layout.addWidget(db_header)

        self.db_summary_label = QLabel("Loading database information...")
        self.db_summary_label.setStyleSheet("color: #E8F1FF; font-size: 12px; margin-bottom: 10px;")
        layout.addWidget(self.db_summary_label)

        # Database Table
        self.db_table = QTableWidget()
        self.db_table.setColumnCount(5)
        self.db_table.setHorizontalHeaderLabels([
            "Table Name", "Records", "Size", "Last Updated", "Status"
        ])
        self.db_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.db_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.db_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.db_table.setAlternatingRowColors(True)
        self.db_table.setStyleSheet("""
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
        layout.addWidget(self.db_table)

        # Load Button
        self.db_load_btn = QPushButton(" LOAD DATABASE INFO")
        self.db_load_btn.setStyleSheet("background-color: #5B9BD5; color: white; font-weight: bold; padding: 10px; border-radius: 4px;")
        self.db_load_btn.clicked.connect(self.controller.load_database_info)
        layout.addWidget(self.db_load_btn)

        # Bottom Buttons
        bottom_layout = QHBoxLayout()
        backup_btn = QPushButton(" BACKUP DATABASE")
        backup_btn.setStyleSheet("background-color: #5B9BD5; color: white; font-weight: bold; padding: 8px 15px; border-radius: 4px;")
        export_btn = QPushButton("EXPORT DATA")
        export_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 8px 15px; border-radius: 4px;")
        
        bottom_layout.addWidget(backup_btn)
        bottom_layout.addWidget(export_btn)
        bottom_layout.addStretch()
        layout.addLayout(bottom_layout)
        
        self.tabs.addTab(tab, "DATABASE")

    def build_reports_tab(self):
        from PyQt6.QtWidgets import QComboBox, QTextEdit
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)

        # Header
        report_header = QLabel(" MONTHLY REPORTS GENERATOR")
        report_header.setStyleSheet("color: #1A1A5A; font-size: 14px; font-weight: bold;")
        layout.addWidget(report_header)

        self.report_summary_label = QLabel("Select a period and report type, then click GENERATE MONTHLY REPORT.")
        self.report_summary_label.setStyleSheet("color: #1A1A5A; font-size: 12px; margin-bottom: 10px;")
        layout.addWidget(self.report_summary_label)

        # Filters Area
        filter_frame = QFrame()
        filter_frame.setStyleSheet("background-color: white; border-radius: 5px; padding: 10px;")
        filter_layout = QHBoxLayout(filter_frame)
        
        lbl_month = QLabel("Select Month:")
        lbl_month.setStyleSheet("color: black; font-weight: bold;")
        self.combo_month = QComboBox()
        current_year = datetime.now().year
        self.combo_month.addItems([
            f"January {current_year}", f"February {current_year}", f"March {current_year}", f"April {current_year}",
            f"May {current_year}", f"June {current_year}", f"July {current_year}", f"August {current_year}",
            f"September {current_year}", f"October {current_year}", f"November {current_year}", f"December {current_year}"
        ])
        self.combo_month.setStyleSheet("color: black; border: 1px solid #CCC; padding: 3px;")
        
        lbl_type = QLabel("Report Type:")
        lbl_type.setStyleSheet("color: black; font-weight: bold;")
        self.combo_type = QComboBox()
        self.combo_type.addItems(["Comprehensive Report", "Financial Summary", "Occupancy Statistics", "Inventory Report"])
        self.combo_type.setStyleSheet("color: black; border: 1px solid #CCC; padding: 3px;")
        
        filter_layout.addWidget(lbl_month)
        filter_layout.addWidget(self.combo_month)
        filter_layout.addSpacing(20)
        filter_layout.addWidget(lbl_type)
        filter_layout.addWidget(self.combo_type)
        filter_layout.addStretch()
        layout.addWidget(filter_frame)

        # Generate Button
        self.generate_btn = QPushButton(" GENERATE MONTHLY REPORT")
        self.generate_btn.setStyleSheet("background-color: #FFC107; color: #1A1A5A; font-weight: bold; padding: 10px; border-radius: 4px; text-align: left; padding-left: 15px;")
        self.generate_btn.clicked.connect(self.controller.generate_report)
        layout.addWidget(self.generate_btn)

        # Preview Area
        preview_header = QLabel("REPORT PREVIEW")
        preview_header.setStyleSheet("color: #1A1A5A; font-size: 12px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(preview_header)
        
        self.report_preview = QTextEdit()
        self.report_preview.setReadOnly(True)
        self.report_preview.setStyleSheet("background-color: white; color: black; border-radius: 5px; font-family: monospace; font-size: 12px; padding: 10px;")
        layout.addWidget(self.report_preview)

        # Bottom Buttons
        bottom_layout = QHBoxLayout()
        self.save_btn = QPushButton("SAVE REPORT")
        self.save_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 8px 15px; border-radius: 4px;")
        self.save_btn.clicked.connect(self.controller.save_report)
        
        self.print_btn = QPushButton("PRINT REPORT")
        self.print_btn.setStyleSheet("background-color: #9E9E9E; color: white; font-weight: bold; padding: 8px 15px; border-radius: 4px;")
        self.print_btn.clicked.connect(self.controller.print_report)
        
        bottom_layout.addWidget(self.save_btn)
        bottom_layout.addWidget(self.print_btn)
        bottom_layout.addStretch()
        layout.addLayout(bottom_layout)
        
        self.tabs.addTab(tab, "MONTHLY REPORTS")
