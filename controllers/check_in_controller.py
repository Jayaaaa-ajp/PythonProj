from PyQt6.QtWidgets import QTableWidgetItem, QPushButton
from PyQt6.QtCore import Qt
from mysql.connector import Error as MySQLError
from views.check_in_view import CheckInView
from data.database_manager import DatabaseManager

class CheckInController:
    def __init__(self, main_controller):
        self.main_controller = main_controller
        self.view = CheckInView(self)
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
        active_reservations = []
        for res in reservations:
            # Hide checked out guests from the Check-In page completely
            if res['status'].upper() == 'CHECKED OUT':
                continue
                
            total_amt = float(res['total_amount']) if res['total_amount'] else 0.0
            if total_amt <= 0:
                try:
                    nights = (res['check_out_date'] - res['check_in_date']).days
                    if nights <= 0:
                        nights = 1
                    res['total_amount'] = float(res['base_price']) * nights
                except (TypeError, ValueError, AttributeError):
                    pass
            active_reservations.append(res)

        self.populate_main_table(active_reservations)
        
        # Hide guests that are already checked in from the action table
        action_reservations = [res for res in active_reservations if res['status'].upper() != 'CHECKED IN']
        self.populate_action_table(action_reservations)
        
        self.update_stats(active_reservations)

    def populate_main_table(self, data):
        self.view.main_table.setRowCount(0)
        for row_idx, res in enumerate(data):
            self.view.main_table.insertRow(row_idx)
            
            # Map data to columns
            cols = [
                res['res_id'], res['guest_name'], res['room_number'], res['room_type'],
                str(res['check_in_date']), str(res['check_out_date']), 
                res['status'].upper(), res['payment_status'].upper(), f"P{res['total_amount']:,.2f}"
            ]
            
            for col_idx, text in enumerate(cols):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Payment Status coloring
                if col_idx == 7: # Payment Status
                    if text == "PAID":
                            item.setText("PAID")
                            item.setForeground(Qt.GlobalColor.darkGreen)
                    else:
                            item.setText("PENDING")
                            item.setForeground(Qt.GlobalColor.red)
                        
                self.view.main_table.setItem(row_idx, col_idx, item)

    def populate_action_table(self, data):
        self.view.action_table.setRowCount(0)
        for row_idx, res in enumerate(data):
            self.view.action_table.insertRow(row_idx)
            
            cols = [
                res['res_id'], res['guest_name'], res['room_number'], res['room_type'],
                str(res['check_in_date']), str(res['check_out_date']), 
                res['status'].upper(), f"P{res['total_amount']:,.2f}"
            ]
            
            for col_idx, text in enumerate(cols):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.view.action_table.setItem(row_idx, col_idx, item)
                
            # Action button
            action_btn = QPushButton("Check In")
            action_btn.setStyleSheet("background-color: #1E3A8A; color: white; border-radius: 3px; padding: 2px;")
            action_btn.clicked.connect(lambda checked, r_id=res['res_id']: self.handle_check_in(r_id))
            self.view.action_table.setCellWidget(row_idx, 8, action_btn)

    def update_stats(self, data):
        total = len(data)
        pending = sum(1 for r in data if str(r['payment_status']).upper() != 'PAID')
        completed = sum(1 for r in data if str(r['status']).upper() == 'COMPLETED')
        revenue = sum(float(r['total_amount']) if r['total_amount'] is not None else 0.0
                      for r in data
                      if str(r['payment_status']).upper() == 'PAID')
        
        self.view.stats_label.setText(f"Total Check-ins Today: {total} | Pending: {pending} | Completed: {completed} | Revenue: P{revenue:,.2f}")

    def search(self):
        query = self.view.search_input.text()
        self.load_data(query)

    def handle_check_in(self, res_id):
        db = DatabaseManager()
        try:
            # Update reservation status to Checked In
            db.execute_query("UPDATE reservations SET status = 'Checked In' WHERE id = %s", (res_id,))
            
            # Also update room status
            res = db.fetch_one("SELECT room_id FROM reservations WHERE id = %s", (res_id,))
            if res:
                db.execute_query("UPDATE rooms SET status = 'OCCUPIED', is_available = 0 WHERE id = %s", (res['room_id'],))
                
            self.view.display_message(f"Reservation {res_id} successfully checked in!")
            self.load_data() # Refresh tables
        except MySQLError as e:
            self.view.display_message(f"Error checking in: {e}")
        finally:
            db.close()
