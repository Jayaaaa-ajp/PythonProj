from PyQt6.QtWidgets import QTableWidgetItem, QPushButton
from PyQt6.QtCore import Qt
from views.check_out_view import CheckOutView
from data.database_manager import DatabaseManager
from datetime import datetime

class CheckOutController:
    def __init__(self, main_controller):
        self.main_controller = main_controller
        self.view = CheckOutView(self)
        self.load_data()

    def load_data(self, query=None):
        db = DatabaseManager()
        
        sql = """
            SELECT 
                r.id as res_id, u.name as guest_name, rm.room_number, rt.type_name as room_type,
                r.check_in_date, r.check_out_date, r.status, r.payment_status, r.total_amount,
                rt.base_price
            FROM reservations r
            JOIN users u ON r.user_id = u.id
            JOIN rooms rm ON r.room_id = rm.id
            JOIN room_types rt ON rm.room_type_id = rt.id
        """
        
        params = ()
        if query:
            sql += " WHERE u.name LIKE %s OR r.id LIKE %s"
            params = (f"%{query}%", f"%{query}%")
            
        reservations = db.fetch_all(sql, params)
        db.close()
        
        # Dynamically calculate total_amount if it is 0
        for res in reservations:
            total_amt = float(res['total_amount']) if res['total_amount'] else 0.0
            if total_amt <= 0:
                try:
                    nights = (res['check_out_date'] - res['check_in_date']).days
                    if nights <= 0: nights = 1
                    res['total_amount'] = float(res['base_price']) * nights
                except:
                    pass
                    
        # Sort so that 'CHECKED OUT' guests are pushed to the bottom of the list
        reservations.sort(key=lambda x: 1 if x['status'].upper() == 'CHECKED OUT' else 0)

        self.populate_main_table(reservations)
        
        # Remove Checked Out guests from the Action table
        action_reservations = [res for res in reservations if res['status'].upper() != 'CHECKED OUT']
        self.populate_action_table(action_reservations)
        
        self.update_stats(reservations)

    def populate_main_table(self, data):
        self.view.main_table.setRowCount(0)
        for row_idx, res in enumerate(data):
            self.view.main_table.insertRow(row_idx)
            
            # Calculate nights safely
            try:
                ci = datetime.strptime(str(res['check_in_date']), "%Y-%m-%d")
                co = datetime.strptime(str(res['check_out_date']), "%Y-%m-%d")
                nights = (co - ci).days
            except:
                nights = 1
                
            cols = [
                res['res_id'], res['guest_name'], res['room_number'], res['room_type'],
                str(res['check_in_date']), str(res['check_out_date']), 
                nights, f"P{res['total_amount']:,.2f}", res['payment_status'].upper(), res['status'].upper()
            ]
            
            for col_idx, text in enumerate(cols):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.view.main_table.setItem(row_idx, col_idx, item)

    def populate_action_table(self, data):
        self.view.action_table.setRowCount(0)
        for row_idx, res in enumerate(data):
            self.view.action_table.insertRow(row_idx)
            
            payment_status = res['payment_status'].upper()
            amt_paid = res['total_amount'] if payment_status == "PAID" else 0.0
            
            cols = [
                res['res_id'], res['guest_name'], res['room_number'], res['room_type'],
                str(res['check_in_date']), str(res['check_out_date']), 
                res['status'].upper(), payment_status, f"P{res['total_amount']:,.2f}", f"P{amt_paid:,.2f}"
            ]
            
            for col_idx, text in enumerate(cols):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Paid status styling
                if col_idx == 7: # Paid
                    if text == "PAID":
                        item.setText("✅ YES")
                        # For dark rows we want light green, for white rows dark green.
                        # Setting the background or text color explicitly might override alternate color styling.
                        # It's usually safe to set foreground color to pure green/red.
                        item.setForeground(Qt.GlobalColor.green)
                    else:
                        item.setText("❌ NO")
                        item.setForeground(Qt.GlobalColor.red)
                        
                self.view.action_table.setItem(row_idx, col_idx, item)
                
            # Action button
            action_btn = QPushButton("Check Out")
            action_btn.setStyleSheet("background-color: #5B9BD5; color: white; border-radius: 3px; padding: 2px;")
            action_btn.clicked.connect(lambda checked, r_id=res['res_id']: self.handle_check_out(r_id))
            self.view.action_table.setCellWidget(row_idx, 10, action_btn)

    def update_stats(self, data):
        total = len(data)
        revenue = sum(float(r['total_amount']) if r['total_amount'] is not None else 0.0
                      for r in data
                      if str(r['payment_status']).upper() == 'PAID')
        self.view.stats_label.setText(f"Today's Check-outs: {total} | Total Revenue: P{revenue:,.2f}")

    def search(self):
        query = self.view.search_input.text()
        self.load_data(query)

    def handle_check_out(self, res_id):
        db = DatabaseManager()
        try:
            # Update reservation status to Checked Out
            db.execute_query("UPDATE reservations SET status = 'Checked Out' WHERE id = %s", (res_id,))
            
            # Update room status to make it available again
            res = db.fetch_one("SELECT room_id FROM reservations WHERE id = %s", (res_id,))
            if res:
                db.execute_query("UPDATE rooms SET status = 'AVAILABLE', is_available = 1 WHERE id = %s", (res['room_id'],))
                
            self.view.display_message(f"Reservation {res_id} has been successfully checked out!")
            self.load_data() # Refresh tables
        except Exception as e:
            self.view.display_message(f"Error processing check out: {e}")
        finally:
            db.close()
