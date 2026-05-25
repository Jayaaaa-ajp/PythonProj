from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QScrollArea, QMessageBox
from PyQt6.QtCore import Qt

class ServicesView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Scroll Area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea { border: none; background-color: transparent; }
            QScrollBar:vertical { width: 10px; }
        """)
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background-color: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(15)

        # Main Header Section
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #1A1A5A; border-radius: 5px; padding: 15px; border: 1px solid #5B9BD5;")
        header_layout = QVBoxLayout(header_frame)
        header_label = QLabel("HOTEL SERVICES & AMENITIES")
        header_label.setStyleSheet("color: white; font-size: 18px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(header_label)
        scroll_layout.addWidget(header_frame)

        # ---------------- SECTION 1: HOTEL FACILITIES ----------------
        fac_header = QLabel("HOTEL FACILITIES")
        fac_header.setStyleSheet("color: white; font-size: 14px; font-weight: bold; background-color: transparent; padding: 5px;")
        scroll_layout.addWidget(fac_header)

        facilities = [
            ("Swimming Pool", "Enjoy our heated outdoor pool with lounge chairs", "Open: 8:00 AM - 10:00 PM", "#2E7D32"),
            ("🏋 Fitness Center", "24/7 access to modern gym equipment", "Complete with showers and lockers", "#2E7D32"),
            ("🍽 Restaurant", "International cuisine buffet breakfast", "Serving: 6:00 AM - 11:00 PM", "#2E7D32"),
            ("Rooftop Bar", "Cocktails with panoramic city views", "Happy Hour: 5:00 PM - 7:00 PM", "#1E88E5"),
            ("Business Center", "Computers, printers, and meeting rooms", "", "")
        ]

        for title, desc, extra, extra_color in facilities:
            card = QFrame()
            card.setStyleSheet("background-color: white; border-radius: 8px;")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(20, 15, 20, 15)
            
            title_lbl = QLabel(title)
            title_lbl.setStyleSheet("color: #1A1A5A; font-size: 14px; font-weight: bold; border: 1px solid #1A1A5A; border-radius: 4px; padding: 2px 8px;")
            title_lbl.setFixedWidth(200) # Give it that pill look
            card_layout.addWidget(title_lbl)
            
            desc_lbl = QLabel(desc)
            desc_lbl.setStyleSheet("color: black; font-size: 11px;")
            card_layout.addWidget(desc_lbl)
            
            if extra:
                extra_lbl = QLabel(extra)
                extra_lbl.setStyleSheet(f"color: {extra_color}; font-size: 10px; font-weight: bold;")
                card_layout.addWidget(extra_lbl)
                
            scroll_layout.addWidget(card)


        # ---------------- SECTION 2: ROOM SERVICES ----------------
        rs_header = QLabel("🛎 ROOM SERVICES")
        rs_header.setStyleSheet("color: white; font-size: 14px; font-weight: bold; background-color: transparent; padding: 5px; margin-top: 10px;")
        scroll_layout.addWidget(rs_header)

        rs_container = QFrame()
        rs_container.setStyleSheet("background-color: white; border-radius: 8px;")
        rs_layout = QVBoxLayout(rs_container)
        rs_layout.setContentsMargins(20, 20, 20, 20)
        rs_layout.setSpacing(5)

        room_services = [
            "24-hour room service", "Daily housekeeping", "Turn-down service upon request",
            "Mini-bar restocking", "In-room dining", "Wake-up calls",
            "Ironing facilities upon request", "Extra pillows and blankets",
            "Complimentary toiletries", "High-speed Wi-Fi"
        ]

        for svc in room_services:
            item_lbl = QLabel(f"✓ {svc}")
            item_lbl.setStyleSheet("color: #333; font-size: 11px; border: 1px solid #CCC; padding: 4px;")
            rs_layout.addWidget(item_lbl)
            
        scroll_layout.addWidget(rs_container)


        # ---------------- SECTION 3: ADDITIONAL INFORMATION ----------------
        info_header = QLabel("ℹ ADDITIONAL INFORMATION")
        info_header.setStyleSheet("color: white; font-size: 14px; font-weight: bold; background-color: transparent; padding: 5px; margin-top: 10px;")
        scroll_layout.addWidget(info_header)

        info_container = QFrame()
        info_container.setStyleSheet("background-color: white; border-radius: 8px;")
        info_layout = QVBoxLayout(info_container)
        info_layout.setContentsMargins(20, 20, 20, 20)
        info_layout.setSpacing(10)

        info_items = [
            ("", "Check-in Time:"), ("⏰", "Check-out Time:"),
            ("⏳", "Late Check-out:"), ("🐾", "Pet Policy:"),
            ("🚭", "Smoking Policy:"), ("📶", "Wi-Fi:"),
            ("♿", "Accessibility:")
        ]

        for icon, label in info_items:
            h_layout = QHBoxLayout()
            icon_lbl = QLabel(icon)
            icon_lbl.setStyleSheet("font-size: 12px;")
            icon_lbl.setFixedWidth(20)
            text_lbl = QLabel(label)
            text_lbl.setStyleSheet("color: #1A1A5A; font-size: 11px; font-weight: bold;")
            h_layout.addWidget(icon_lbl)
            h_layout.addWidget(text_lbl)
            h_layout.addStretch()
            info_layout.addLayout(h_layout)

        scroll_layout.addWidget(info_container)
        
        # Add a little bottom padding
        scroll_layout.addSpacing(20)

        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)

    def display_message(self, message):
        QMessageBox.information(self, "Services Info", message)

    def display_error(self, message):
        QMessageBox.warning(self, "Error", message)
