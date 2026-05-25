from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QComboBox, QSpinBox, QPushButton, QHBoxLayout, QMessageBox
from PyQt6.QtCore import Qt

class RoomDialog(QDialog):
    def __init__(self, room_data, room_types, parent=None):
        super().__init__(parent)
        self.room_data = room_data
        self.room_types = room_types
        self.is_edit = room_data is not None
        
        self.setWindowTitle("Edit Room" if self.is_edit else "Add New Room")
        self.setFixedSize(400, 300)
        self.setStyleSheet("""
            QDialog { background-color: white; color: black; }
            QLabel { color: #1A1A5A; font-weight: bold; }
            QLineEdit, QComboBox, QSpinBox {
                border: 1px solid #CCC;
                border-radius: 4px;
                padding: 6px;
                background-color: white;
                color: black;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #5B9BD5;
                selection-color: white;
            }
            QPushButton {
                background-color: #5B9BD5;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 8px 15px;
            }
            QPushButton:hover { background-color: #1A1A5A; }
        """)
        
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # Room Number
        self.room_num_input = QLineEdit()
        self.room_num_input.setPlaceholderText("e.g. 101")
        if self.is_edit:
            self.room_num_input.setText(str(self.room_data['room_number']))
        form_layout.addRow("Room Number:", self.room_num_input)
        
        # Room Type
        self.type_cb = QComboBox()
        for rt in self.room_types:
            self.type_cb.addItem(rt['type_name'], rt['id'])
            
        if self.is_edit:
            index = self.type_cb.findText(self.room_data['type_name'])
            if index >= 0:
                self.type_cb.setCurrentIndex(index)
        form_layout.addRow("Room Type:", self.type_cb)
        
        # Floor
        self.floor_spin = QSpinBox()
        self.floor_spin.setRange(1, 100)
        if self.is_edit:
            self.floor_spin.setValue(int(self.room_data['floor']))
        form_layout.addRow("Floor:", self.floor_spin)
        
        # Status
        self.status_cb = QComboBox()
        self.status_cb.addItems(["AVAILABLE", "OCCUPIED", "RESERVED", "MAINTENANCE"])
        if self.is_edit:
            self.status_cb.setCurrentText(self.room_data['status'].upper())
        form_layout.addRow("Status:", self.status_cb)
        
        layout.addLayout(form_layout)
        
        # Buttons
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setStyleSheet("background-color: #4CAF50;")
        save_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("background-color: #F44336;")
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        
        layout.addStretch()
        layout.addLayout(btn_layout)
        
    def get_data(self):
        return {
            'room_number': self.room_num_input.text().strip(),
            'room_type_id': self.type_cb.currentData(),
            'floor': self.floor_spin.value(),
            'status': self.status_cb.currentText(),
            'is_available': 1 if self.status_cb.currentText() == "AVAILABLE" else 0
        }
