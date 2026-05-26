from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, QLabel, QLineEdit, QPushButton, QMessageBox, QScrollArea, QWidget
from PyQt6.QtCore import Qt
from datetime import datetime

class PaymentDialog(QDialog):
    def __init__(self, res_data, parent_controller):
        super().__init__()
        self.res_data = res_data
        self.parent_controller = parent_controller
        self.selected_method = "Cash"
        self.total_amount = float(res_data['total_amount'])
        self.receipt_number = f"RCPT{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Payment Processing")
        self.setFixedSize(400, 750)
        self.setStyleSheet("background-color: #5B9BD5;") # Light blue background like mockup
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # Scroll Area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background-color: #5B9BD5;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(10)

        # Header
        header_lbl = QLabel("PAYMENT PROCESSING")
        header_lbl.setStyleSheet("color: white; font-size: 16px; font-weight: bold; border-bottom: 2px solid white; padding-bottom: 5px;")
        scroll_layout.addWidget(header_lbl)
        
        sub_header = QLabel(f"For: {self.res_data['guest_name']}")
        sub_header.setStyleSheet("color: white; font-size: 12px; margin-bottom: 10px;")
        scroll_layout.addWidget(sub_header)

        # ----- SECTION 1: RESERVATION SUMMARY -----
        summary_frame = QFrame()
        summary_frame.setStyleSheet("background-color: white; border-radius: 8px; padding: 5px;")
        summary_layout = QVBoxLayout(summary_frame)
        
        summary_title = QLabel("RESERVATION SUMMARY")
        summary_title.setStyleSheet("color: #1A1A5A; font-weight: bold; border: 1px solid #1A1A5A; border-radius: 4px; padding: 4px;")
        summary_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        summary_layout.addWidget(summary_title)
        
        grid = QGridLayout()
        grid.setSpacing(5)
        
        # Helper to add rows
        def add_row(row, label, value):
            lbl = QLabel(label)
            lbl.setStyleSheet("color: #1A1A5A; font-weight: bold; font-size: 11px;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            val = QLineEdit(str(value))
            val.setReadOnly(True)
            val.setStyleSheet("color: black; border: 1px solid #CCC; border-radius: 3px; padding: 3px; background-color: #F9F9F9;")
            
            grid.addWidget(lbl, row, 0)
            grid.addWidget(val, row, 1)

        # Calculate nights
        try:
            ci = datetime.strptime(str(self.res_data['check_in_date']), "%Y-%m-%d")
            co = datetime.strptime(str(self.res_data['check_out_date']), "%Y-%m-%d")
            nights = (co - ci).days
        except (ValueError, TypeError):
            nights = 1

        add_row(0, "Reservation ID:", self.res_data['id'])
        add_row(1, "Guest Name:", self.res_data['guest_name'])
        add_row(2, "Room Number:", self.res_data['room_number'])
        add_row(3, "Room Type:", self.res_data['room_type'])
        add_row(4, "Check-in:", self.res_data['check_in_date'])
        add_row(5, "Check-out:", self.res_data['check_out_date'])
        add_row(6, "Nights:", nights)
        
        summary_layout.addLayout(grid)
        
        # Total Amount Badge
        total_layout = QHBoxLayout()
        total_lbl = QLabel("TOTAL AMOUNT:")
        total_lbl.setStyleSheet("color: #1A1A5A; font-weight: bold; font-size: 12px;")
        
        total_val = QLabel(f"P{self.total_amount:,.2f}")
        total_val.setStyleSheet("color: #FFC107; font-weight: bold; font-size: 16px; border: 2px solid #FFC107; border-radius: 5px; padding: 2px 10px;")
        
        total_layout.addWidget(total_lbl)
        total_layout.addStretch()
        total_layout.addWidget(total_val)
        summary_layout.addLayout(total_layout)
        
        scroll_layout.addWidget(summary_frame)

        # ----- SECTION 2: PAYMENT METHOD -----
        method_frame = QFrame()
        method_frame.setStyleSheet("background-color: white; border-radius: 8px; padding: 5px;")
        method_layout = QVBoxLayout(method_frame)
        
        method_title = QLabel("SELECT PAYMENT METHOD")
        method_title.setStyleSheet("color: #1A1A5A; font-weight: bold; border: 1px solid #1A1A5A; border-radius: 4px; padding: 4px;")
        method_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        method_layout.addWidget(method_title)
        
        btn_grid = QGridLayout()
        methods = ["Cash", "Credit Card", "GCash", "Debit Card", "PayMaya", "Bank Transfer"]
        self.method_buttons = {}
        
        for i, m in enumerate(methods):
            btn = QPushButton(m)
            btn.setStyleSheet("""
                QPushButton { border: 1px solid #5B9BD5; color: #1A1A5A; font-weight: bold; padding: 8px; border-radius: 4px; }
                QPushButton:hover { background-color: #E0F7FA; }
            """)
            btn.clicked.connect(lambda checked, method=m: self.select_method(method))
            self.method_buttons[m] = btn
            btn_grid.addWidget(btn, i // 3, i % 3)
            
        method_layout.addLayout(btn_grid)
        
        self.selected_banner = QLabel("Selected: Cash")
        self.selected_banner.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; border-radius: 4px; padding: 6px;")
        self.selected_banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        method_layout.addWidget(self.selected_banner)
        
        scroll_layout.addWidget(method_frame)
        
        # Initial Selection
        self.select_method("Cash")

        # ----- SECTION 3: AMOUNT RECEIVED & CHANGE -----
        amt_frame = QFrame()
        amt_frame.setStyleSheet("background-color: white; border-radius: 8px; padding: 5px;")
        amt_layout = QVBoxLayout(amt_frame)
        
        amt_title = QLabel("AMOUNT RECEIVED")
        amt_title.setStyleSheet("color: #1A1A5A; font-weight: bold; border: 1px solid #1A1A5A; border-radius: 4px; padding: 4px;")
        amt_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        amt_layout.addWidget(amt_title)
        
        input_layout = QHBoxLayout()
        peso_lbl = QLabel("P")
        peso_lbl.setStyleSheet("color: #FFC107; font-size: 20px; font-weight: bold;")
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0.00")
        self.amount_input.setStyleSheet("color: black; font-size: 16px; border: 1px solid #1A1A5A; border-radius: 4px; padding: 5px;")
        self.amount_input.textChanged.connect(self.calculate_change)
        
        input_layout.addWidget(peso_lbl)
        input_layout.addWidget(self.amount_input)
        amt_layout.addLayout(input_layout)
        
        quick_layout = QHBoxLayout()
        quicks = [0, 100, 500, 1000]
        for q in quicks:
            btn = QPushButton(f"P{q:,}")
            btn.setStyleSheet("background-color: #5B9BD5; color: white; font-weight: bold; border-radius: 3px; padding: 5px;")
            btn.clicked.connect(lambda checked, val=q: self.add_quick_amount(val))
            quick_layout.addWidget(btn)
        amt_layout.addLayout(quick_layout)
        
        change_title = QLabel("CHANGE CALCULATION")
        change_title.setStyleSheet("color: #1A1A5A; font-weight: bold; border: 1px solid #1A1A5A; border-radius: 4px; padding: 4px; margin-top: 10px;")
        change_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        amt_layout.addWidget(change_title)
        
        self.change_lbl = QLabel("Change: P0.00")
        self.change_lbl.setStyleSheet("color: #4CAF50; font-weight: bold; border: 1px solid #4CAF50; border-radius: 4px; padding: 6px;")
        self.change_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        amt_layout.addWidget(self.change_lbl)
        
        scroll_layout.addWidget(amt_frame)

        # Receipt
        receipt_frame = QFrame()
        receipt_frame.setStyleSheet("background-color: #D3D3D3; border-radius: 4px; padding: 8px;")
        receipt_layout = QVBoxLayout(receipt_frame)
        receipt_lbl = QLabel(f"Receipt #: {self.receipt_number}")
        receipt_lbl.setStyleSheet("color: #333; font-size: 11px;")
        receipt_layout.addWidget(receipt_lbl)
        scroll_layout.addWidget(receipt_frame)

        # Footer Buttons
        footer_layout = QHBoxLayout()
        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setStyleSheet("background-color: #F44336; color: white; font-weight: bold; border-radius: 5px; padding: 10px;")
        cancel_btn.clicked.connect(self.reject)
        
        process_btn = QPushButton("PROCESS PAYMENT")
        process_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; border-radius: 5px; padding: 10px;")
        process_btn.clicked.connect(self.process_payment)
        
        footer_layout.addWidget(cancel_btn)
        footer_layout.addWidget(process_btn)
        scroll_layout.addLayout(footer_layout)

        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)

    def select_method(self, method):
        self.selected_method = method
        for m, btn in self.method_buttons.items():
            if m == method:
                btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; border-radius: 4px;")
            else:
                btn.setStyleSheet("border: 1px solid #5B9BD5; color: #1A1A5A; font-weight: bold; padding: 8px; border-radius: 4px;")
        self.selected_banner.setText(f"Selected: {method}")

    def add_quick_amount(self, val):
        if val == 0:
            self.amount_input.setText("0")
        else:
            current = self.amount_input.text().replace(',', '')
            try:
                current_val = float(current) if current else 0
            except ValueError:
                current_val = 0
            new_val = current_val + val
            self.amount_input.setText(str(new_val))

    def calculate_change(self):
        try:
            amt = float(self.amount_input.text().replace(',', ''))
            change = amt - self.total_amount
            if change < 0:
                self.change_lbl.setText("Insufficient Amount")
                self.change_lbl.setStyleSheet("color: #F44336; font-weight: bold; border: 1px solid #F44336; border-radius: 4px; padding: 6px;")
            else:
                self.change_lbl.setText(f"Change: P{change:,.2f}")
                self.change_lbl.setStyleSheet("color: #4CAF50; font-weight: bold; border: 1px solid #4CAF50; border-radius: 4px; padding: 6px;")
        except ValueError:
            self.change_lbl.setText("Change: P0.00")
            self.change_lbl.setStyleSheet("color: #4CAF50; font-weight: bold; border: 1px solid #4CAF50; border-radius: 4px; padding: 6px;")

    def process_payment(self):
        try:
            amt = float(self.amount_input.text().replace(',', ''))
            if amt < self.total_amount:
                QMessageBox.warning(self, "Warning", "Amount received is less than total amount.")
                return
        except ValueError:
            QMessageBox.warning(self, "Warning", "Please enter a valid amount.")
            return
            
        change = amt - self.total_amount

        # Custom Confirmation Box
        confirm_msg = QMessageBox(self)
        confirm_msg.setWindowTitle("CONFIRM PAYMENT")
        confirm_msg.setIcon(QMessageBox.Icon.Question)
        confirm_msg.setText(f"<span style='font-size: 14px;'>Process payment for <b>{self.res_data['guest_name']}</b>?</span>")
        
        details = f"""
        <table style='width: 100%; margin-top: 10px; font-size: 12px;'>
            <tr><td><b>Total Amount:</b></td><td>P{self.total_amount:,.2f}</td></tr>
            <tr><td><b>Amount Paid:</b></td><td>P{amt:,.2f}</td></tr>
            <tr><td><b>Change:</b></td><td>P{change:,.2f}</td></tr>
            <tr><td><b>Payment Method:</b></td><td>{self.selected_method}</td></tr>
            <tr><td><b>Receipt #:</b></td><td>{self.receipt_number}</td></tr>
        </table>
        """
        confirm_msg.setInformativeText(details)
        confirm_msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        confirm_msg.setStyleSheet("""
            QMessageBox { background-color: #5B9BD5; }
            QLabel { color: #1A1A5A; }
            QPushButton { background-color: #3498DB; color: white; padding: 5px 20px; font-weight: bold; border-radius: 3px; border: 1px solid white; }
            QPushButton:hover { background-color: #2980B9; }
        """)

        reply = confirm_msg.exec()
        if reply == QMessageBox.StandardButton.Yes:
            # Call the controller to handle DB logic
            success = self.parent_controller.process_payment_to_db(
                self.res_data['id'], self.total_amount, self.selected_method, self.receipt_number
            )
            
            if success:
                success_msg = QMessageBox(self)
                success_msg.setWindowTitle("PAYMENT SUCCESSFUL")
                success_msg.setIcon(QMessageBox.Icon.Information)
                success_msg.setText("<span style='color: #00FF00; font-size: 14px; font-weight: bold;'>Payment processed successfully!</span>")
                s_details = f"""
                <table style='width: 100%; margin-top: 10px; font-size: 12px;'>
                    <tr><td style='text-align: right; padding-right: 10px;'><b>Receipt #:</b></td><td>{self.receipt_number}</td></tr>
                    <tr><td style='text-align: right; padding-right: 10px;'><b>Amount:</b></td><td>P{amt:,.2f}</td></tr>
                    <tr><td style='text-align: right; padding-right: 10px;'><b>Change:</b></td><td>P{change:,.2f}</td></tr>
                    <tr><td style='text-align: right; padding-right: 10px;'><b>Guest:</b></td><td>{self.res_data['guest_name']}</td></tr>
                </table>
                """
                success_msg.setInformativeText(s_details)
                success_msg.setStandardButtons(QMessageBox.StandardButton.Ok)
                success_msg.setStyleSheet("""
                    QMessageBox { background-color: #5B9BD5; }
                    QLabel { color: #1A1A5A; }
                    QPushButton { background-color: #3498DB; color: white; padding: 5px 20px; font-weight: bold; border-radius: 3px; border: 1px solid white; }
                    QPushButton:hover { background-color: #2980B9; }
                """)
                success_msg.exec()
                self.accept()
            else:
                QMessageBox.critical(self, "Error", "Failed to process payment.")
