from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QScrollArea, QPushButton, QMessageBox
from PyQt6.QtCore import Qt
from models.room_type import RoomType

class UserView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Scroll Area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background-color: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(20)

        # Header Section
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #1E3A8A; border-radius: 10px; padding: 20px;")
        header_layout = QVBoxLayout(header_frame)
        header_label = QLabel("WELCOME TO BLUE HAVEN HOTEL")
        header_label.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(header_label)
        scroll_layout.addWidget(header_frame)

        # Intro Text
        intro_frame = QFrame()
        intro_frame.setStyleSheet("background-color: white; border-radius: 10px; padding: 20px;")
        intro_layout = QVBoxLayout(intro_frame)
        intro_text = QLabel("Experience Luxury And At Blue Haven Hotel! Nestled In The Heart of the City, We Offer Good Accommodations, Exceptional Service, And Amenities Designed To Make Your Stay Unforgettable.")
        intro_text.setStyleSheet("color: black; font-size: 14px; font-weight: bold;")
        intro_text.setWordWrap(True)
        intro_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        intro_layout.addWidget(intro_text)
        scroll_layout.addWidget(intro_frame)

        # Subtitle
        subtitle = QLabel("OUR LUXURIOUS ROOMS")
        subtitle.setStyleSheet("color: white; font-size: 18px; font-weight: bold;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scroll_layout.addWidget(subtitle)

        # Room Cards
        room_types = RoomType.get_all_room_types()
        for rt in room_types:
            card = self.create_room_card(rt)
            scroll_layout.addWidget(card)

        scroll_layout.addStretch()
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)

    def create_room_card(self, room_type):
        card = QFrame()
        card.setStyleSheet("QFrame { background-color: white; border-radius: 10px; }")
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)

        # Left Side (Icon and Price)
        left_layout = QVBoxLayout()
        left_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        icon_lbl = QLabel("🛏️")
        icon_lbl.setStyleSheet("font-size: 40px;")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(icon_lbl)

        price_lbl = QLabel(f"P{room_type.base_price:,.0f}/night")
        price_lbl.setStyleSheet("color: #F5A623; font-weight: bold; font-size: 14px;")
        price_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(price_lbl)
        
        card_layout.addLayout(left_layout)
        
        # Spacer
        card_layout.addSpacing(20)

        # Right Side (Details)
        right_layout = QVBoxLayout()
        
        desc_lbl = QLabel(room_type.description.split('\\n')[0] if '\\n' in room_type.description else room_type.description.split('\n')[0])
        desc_lbl.setStyleSheet("color: black; font-size: 12px;")
        desc_lbl.setWordWrap(True)
        right_layout.addWidget(desc_lbl)
        
        audience_text = ""
        if '\n' in room_type.description:
            audience_text = room_type.description.split('\n')[1]
        elif '\\n' in room_type.description:
            audience_text = room_type.description.split('\\n')[1]
            
        audience_lbl = QLabel(f"<i>{audience_text}</i>")
        audience_lbl.setStyleSheet("color: #555; font-size: 11px;")
        right_layout.addWidget(audience_lbl)
        
        feat_header = QLabel("<b>Room Features:</b>")
        feat_header.setStyleSheet("color: black; font-size: 12px; margin-top: 10px;")
        right_layout.addWidget(feat_header)
        
        # Features 2-column grid
        feat_layout = QHBoxLayout()
        features = room_type.amenities.split(',')
        col1 = QVBoxLayout()
        col2 = QVBoxLayout()
        for i, feat in enumerate(features):
            feat_lbl = QLabel(f"✓ {feat.strip()}")
            feat_lbl.setStyleSheet("color: black; font-size: 11px;")
            if i % 2 == 0:
                col1.addWidget(feat_lbl)
            else:
                col2.addWidget(feat_lbl)
        
        col1.addStretch()
        col2.addStretch()
        feat_layout.addLayout(col1)
        feat_layout.addLayout(col2)
        
        right_layout.addLayout(feat_layout)
        card_layout.addLayout(right_layout)
        card_layout.setStretch(1, 1)

        return card

    def display_message(self, message):
        QMessageBox.information(self, "Guest Info", message)

    def display_error(self, message):
        QMessageBox.warning(self, "Error", message)
