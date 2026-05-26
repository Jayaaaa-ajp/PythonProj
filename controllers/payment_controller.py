from PyQt6.QtWidgets import QTableWidgetItem, QPushButton
from PyQt6.QtCore import Qt
from mysql.connector import Error as MySQLError
from views.payment_view import PaymentView
from data.database_manager import DatabaseManager

#Payment
class PaymentController:
    def __init__(self, main_controller):
        self.main_controller = main_controller
        self.view = PaymentView(self)
        self.load_data()

    def load_data(self, query=None):
        db = DatabaseManager()
        
        # Load Payments for Top Table
        sql_payments = """
            SELECT p.receipt_number, p.reservation_id, u.name as guest_name, rm.room_number, 
            rt.type_name as room_type, r.total_amount as base_amount, p.payment_method, 
            p.payment_date, p.status, p.amount as amount_paid,
            rt.base_price, r.check_in_date, r.check_out_date

            FROM payments p
            JOIN reservations r ON p.reservation_id = r.id
            JOIN users u ON r.user_id = u.id
            JOIN rooms rm ON r.room_id = rm.id
            JOIN room_types rt ON rm.room_type_id = rt.id
        """
        
        # Load Reservations for Bottom Table
        sql_reservations = """
            SELECT r.id, u.name as guest_name, rm.room_number, rt.type_name as room_type,
            r.check_in_date, r.check_out_date, r.status, r.total_amount, r.payment_status,
            rt.base_price
            FROM reservations r
            JOIN users u ON r.user_id = u.id
            JOIN rooms rm ON r.room_id = rm.id
            JOIN room_types rt ON rm.room_type_id = rt.id
        """
        
        params = ()
        if query:
            sql_reservations += " WHERE u.name LIKE %s OR r.id LIKE %s OR rm.room_number LIKE %s"
            params = (f"%{query}%", f"%{query}%", f"%{query}%")
            
        payments = db.fetch_all(sql_payments)
        reservations = db.fetch_all(sql_reservations, params)
        db.close()

        self.populate_top_table(payments)
        self.populate_bottom_table(reservations)
        self.update_stats(payments)


#BODY
    def populate_top_table(self, data):
        self.view.top_table.setRowCount(0)
        for row_idx, p in enumerate(data):
            self.view.top_table.insertRow(row_idx)
            
            date_str = p['payment_date'].strftime("%Y-%m-%d %H:%M") if p['payment_date'] else "N/A"
            
            # Recalculate if base_amount is 0
            base_amt = float(p['base_amount']) if p['base_amount'] else 0.0
            if base_amt <= 0:
                try:
                    nights = (p['check_out_date'] - p['check_in_date']).days
                    if nights <= 0:
                        nights = 1
                    base_amt = float(p['base_price']) * nights
                except (TypeError, ValueError, AttributeError):
                    pass
                    
            # Recalculate amount_paid if it's 0 (since they are in the payments table, they paid the full amount)
            amt_paid = float(p['amount_paid']) if p['amount_paid'] else 0.0
            if amt_paid <= 0:
                amt_paid = base_amt
            
            cols = [
                p['receipt_number'], p['reservation_id'], p['guest_name'], p['room_number'],
                p['room_type'], f"P{base_amt:,.2f}", p['payment_method'],
                date_str, p['status'], f"P{amt_paid:,.2f}"
            ]
            
            for col_idx, text in enumerate(cols):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Dark Blue ID styling
                if col_idx == 0:
                    item.setBackground(Qt.GlobalColor.darkBlue)
                    item.setForeground(Qt.GlobalColor.white)
                    item.setFont(self.view.font())
                    
                self.view.top_table.setItem(row_idx, col_idx, item)

    def populate_bottom_table(self, data):
        self.view.bottom_table.setRowCount(0)
        for row_idx, r in enumerate(data):
            self.view.bottom_table.insertRow(row_idx)
            
            # Automatically calculate total amount if it's 0 (dummy data issue)
            total_amt = float(r['total_amount'])
            if total_amt <= 0:
                try:
                    nights = (r['check_out_date'] - r['check_in_date']).days
                    if nights <= 0:
                        nights = 1
                    total_amt = float(r['base_price']) * nights
                except (TypeError, ValueError, AttributeError):
                    pass
            
            paid_status = r['payment_status'].upper()
            amt_paid = total_amt if paid_status == 'PAID' else 0.00
            
            cols = [
                r['id'], r['guest_name'], r['room_number'], r['room_type'],
                str(r['check_in_date']), str(r['check_out_date']), r['status'].upper(),
                f"P{total_amt:,.2f}", f"P{amt_paid:,.2f}", paid_status
            ]
            
            for col_idx, text in enumerate(cols):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Payment Status styling
                if col_idx == 9:
                            if text == "PAID":
                                item.setText("PAID")
                                item.setForeground(Qt.GlobalColor.green)
                            else:
                                item.setText("PENDING")
                                item.setForeground(Qt.GlobalColor.red)
                        
                self.view.bottom_table.setItem(row_idx, col_idx, item)
                
            # Action button
                if paid_status == "PAID":
                    action_btn = QPushButton("RECEIPT")
                    action_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; border-radius: 3px; padding: 2px;")
                    action_btn.clicked.connect(lambda checked, r_id=r['id']: self.view.display_message(f"Printing receipt for {r_id}..."))
                else:
                    action_btn = QPushButton("PAY NOW")
                    action_btn.setStyleSheet("background-color: #FFC107; color: black; font-weight: bold; border-radius: 3px; padding: 2px;")
                    action_btn.clicked.connect(lambda checked, r_id=r['id']: self.handle_payment(r_id))
                
            self.view.bottom_table.setCellWidget(row_idx, 10, action_btn)

    def update_stats(self, data):
        total = len(data)
        revenue = sum(p['amount_paid'] for p in data)
        self.view.stats_label.setText(f"Today's Payments: {total} | Total Revenue: P{revenue:,.2f}")

    def search(self):
        query = self.view.search_input.text()
        self.load_data(query)

#FETCH DB
    def handle_payment(self, res_id):
        db = DatabaseManager()
        sql = """
            SELECT r.id, u.name as guest_name, rm.room_number, rt.type_name as room_type,
            r.check_in_date, r.check_out_date, r.total_amount, rt.base_price
            FROM reservations r
            JOIN users u ON r.user_id = u.id
            JOIN rooms rm ON r.room_id = rm.id
            JOIN room_types rt ON rm.room_type_id = rt.id
            WHERE r.id = %s
        """
        res_data = db.fetch_one(sql, (res_id,))
        db.close()
        
        if res_data:
            # Auto-calculate if 0
            if res_data['total_amount'] <= 0:
                try:
                    nights = (res_data['check_out_date'] - res_data['check_in_date']).days
                    if nights <= 0:
                        nights = 1
                    res_data['total_amount'] = nights * res_data['base_price']
                except (TypeError, ValueError, AttributeError):
                    res_data['total_amount'] = float(res_data.get('base_price') or 0.0)

            from views.payment_dialog import PaymentDialog
            dialog = PaymentDialog(res_data, self)
            dialog.exec()


#Payment
    def process_payment_to_db(self, res_id, amount, method, receipt):
        from datetime import datetime
        db = DatabaseManager()
        try:
            # 1. Insert into payments
            sql_insert = """
                INSERT INTO payments (receipt_number, reservation_id, amount, payment_method, payment_date, status)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            db.execute_query(sql_insert, (receipt, res_id, amount, method, datetime.now(), 'CONFIRMED'))
            
            # 2. Update reservations
            sql_update = "UPDATE reservations SET payment_status = 'Paid' WHERE id = %s"
            db.execute_query(sql_update, (res_id,))
            
            # 3. Reload data
            self.load_data()
            return True
        except MySQLError as e:
            print(f"Error processing payment: {e}")
            return False
        finally:
            db.close()
