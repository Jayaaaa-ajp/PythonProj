from PyQt6.QtWidgets import QTableWidgetItem, QFileDialog, QMessageBox
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtCore import Qt
from mysql.connector import Error as MySQLError
from views.admin_panel_view import AdminPanelView
from data.database_manager import DatabaseManager

MONTH_NAMES = {
    'January': 1, 'February': 2, 'March': 3, 'April': 4,
    'May': 5, 'June': 6, 'July': 7, 'August': 8,
    'September': 9, 'October': 10, 'November': 11, 'December': 12
}

class AdminPanelController:
    def __init__(self, main_controller):
        self.main_controller = main_controller
        self.view = AdminPanelView(self)
        self.load_users()
        self.load_database_info()

    def load_users(self, query=None):
        db = DatabaseManager()
        
        sql = "SELECT id, name, email, contact, is_admin, created_at FROM users"
        params = ()
        
        if query:
            sql += " WHERE name LIKE %s OR email LIKE %s"
            params = (f"%{query}%", f"%{query}%")

        users = db.fetch_all(sql, params)
        db.close()

        self.populate_table(users)

    def populate_table(self, data):
        self.view.table.setRowCount(0)
        for row_idx, u in enumerate(data):
            self.view.table.insertRow(row_idx)
            
            is_admin = bool(u['is_admin'])
            joined_str = u['created_at'].strftime("%Y-%m-%d") if u['created_at'] else "N/A"
            
            cols = [
                u['id'], u['name'], u['email'], u['contact'],
                "YES" if is_admin else "NO", joined_str, "ACTIVE"
            ]
            
            for col_idx, text in enumerate(cols):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Admin styling
                if col_idx == 4:
                    if is_admin:
                        item.setText("YES")
                        item.setForeground(Qt.GlobalColor.green)
                    else:
                        item.setText("NO")
                        item.setForeground(Qt.GlobalColor.red)
                        
                self.view.table.setItem(row_idx, col_idx, item)

    def search(self):
        query = self.view.search_input.text()
        self.load_users(query)

    def load_database_info(self):
        db = DatabaseManager()
        
        # We will manually query count for our known tables
        tables = [
            "users", "rooms", "room_types", "reservations", 
            "inventory", "services", "booking_services", 
            "room_inventory_log", "payments"
        ]
        
        total_records = 0
        total_size_kb = 0.0
        db_stats = []
        for tbl in tables:
            try:
                res = db.fetch_one(f"SELECT COUNT(*) as count FROM {tbl}")
                count = res['count'] if res else 0
                total_records += count
                
                # Estimate size roughly (16KB base + 4KB per record)
                size_kb = 16.0 + (count * 4.0)
                total_size_kb += size_kb
                
                updated = "N/A"
                for ts_col in ('last_updated', 'updated_at', 'created_at', 'payment_date', 'check_in_date', 'check_out_date'):
                    try:
                        ts = db.fetch_one(f"SELECT MAX({ts_col}) AS ts FROM {tbl}")
                        if ts and ts['ts']:
                            updated = ts['ts'].strftime("%Y-%m-%d %H:%M:%S") if hasattr(ts['ts'], 'strftime') else str(ts['ts'])
                            break
                    except (TypeError, ValueError, AttributeError, MySQLError):
                        continue
                
                status = "Active" if count > 0 else "Empty"
                
                db_stats.append({
                    "name": tbl,
                    "records": count,
                    "size": f"{size_kb:.2f} KB",
                    "updated": updated,
                    "status": status
                })
            except MySQLError:
                pass
                
        db.close()

        self.view.db_summary_label.setText(
            f"Tables: {len(db_stats)} | Total Records: {total_records} | Estimated Size: {total_size_kb:.2f} KB"
        )
        
        self.view.db_table.setRowCount(0)
        for row_idx, stat in enumerate(db_stats):
            self.view.db_table.insertRow(row_idx)
            
            cols = [
                stat['name'], stat['records'], stat['size'], 
                stat['updated'], stat['status']
            ]
            
            for col_idx, text in enumerate(cols):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                if col_idx == 4: # Status
                    if "Active" in str(text):
                        item.setForeground(Qt.GlobalColor.green)
                    else:
                        item.setForeground(Qt.GlobalColor.darkYellow)
                        
                self.view.db_table.setItem(row_idx, col_idx, item)

    def generate_report(self):
        month = self.view.combo_month.currentText()
        r_type = self.view.combo_type.currentText()
        month_name, year = month.split()
        month_num = MONTH_NAMES.get(month_name, 1)
        
        db = DatabaseManager()
        report_period = f"{month_name} {year}"
        
        users = db.fetch_one("SELECT COUNT(*) AS total_users FROM users")
        total_users = users['total_users'] if users else 0
        
        reservations = db.fetch_one(
            "SELECT COUNT(*) AS total_reservations, "
            "SUM(CASE WHEN payment_status='Paid' THEN 1 ELSE 0 END) AS paid_reservations, "
            "SUM(CASE WHEN payment_status!='Paid' THEN 1 ELSE 0 END) AS unpaid_reservations "
            "FROM reservations "
            "WHERE MONTH(check_in_date)=%s AND YEAR(check_in_date)=%s",
            (month_num, year)
        )
        total_reservations = reservations['total_reservations'] or 0
        paid_reservations = reservations['paid_reservations'] or 0
        unpaid_reservations = reservations['unpaid_reservations'] or 0
        
        payments = db.fetch_one(
            "SELECT COUNT(*) AS total_payments, SUM(amount) AS total_revenue "
            "FROM payments "
            "WHERE MONTH(payment_date)=%s AND YEAR(payment_date)=%s AND status='CONFIRMED'",
            (month_num, year)
        )
        total_payments = payments['total_payments'] or 0
        total_revenue = payments['total_revenue'] or 0.0
        
        rooms = db.fetch_one("SELECT COUNT(*) AS total_rooms FROM rooms")
        total_rooms = rooms['total_rooms'] or 0
        
        occupied = db.fetch_one(
            "SELECT COUNT(*) AS occupied_rooms FROM reservations "
            "WHERE MONTH(check_in_date)=%s AND YEAR(check_in_date)=%s "
            "AND status IN ('Confirmed', 'Reserved')",
            (month_num, year)
        )
        occupied_rooms = occupied['occupied_rooms'] or 0
        occupancy_rate = f"{(occupied_rooms / total_rooms * 100):.1f}%" if total_rooms else "0%"
        
        self.view.report_summary_label.setText(
            f"Period: {report_period} | Users: {total_users} | Reservations: {total_reservations} | Revenue: P{total_revenue:,.2f}"
        )
        
        if r_type == "Inventory Report":
            inv = db.fetch_one("SELECT COUNT(*) AS total_items, SUM(quantity) AS total_qty FROM inventory")
            total_items = inv['total_items'] or 0
            total_qty = inv['total_qty'] or 0
        else:
            total_items = 0
            total_qty = 0
        
        db.close()
        
        report_text = f"--- {r_type.upper()} ---\n"
        report_text += f"Period: {report_period}\n"
        report_text += f"Generated: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report_text += "-" * 40 + "\n\n"
        report_text += f"Total Users in System: {total_users}\n"
        report_text += f"Total Rooms: {total_rooms}\n"
        report_text += f"Occupancy Rate: {occupancy_rate}\n"
        report_text += f"Reservations This Month: {total_reservations}\n"
        report_text += f"Paid Reservations: {paid_reservations}\n"
        report_text += f"Unpaid Reservations: {unpaid_reservations}\n"
        report_text += f"Payments Confirmed: {total_payments}\n"
        report_text += f"Total Revenue: P{total_revenue:,.2f}\n\n"
        
        if r_type == "Comprehensive Report":
            report_text += "Executive Summary:\n"
            report_text += f"The hotel had {total_reservations} bookings in {report_period}, with {paid_reservations} paid and {unpaid_reservations} pending.\n\n"
            report_text += "Key Metrics:\n"
            report_text += f"- Total Revenue: P{total_revenue:,.2f}\n"
            report_text += f"- Occupancy Rate: {occupancy_rate}\n"
            report_text += f"- Registered Users: {total_users}\n"
        elif r_type == "Financial Summary":
            report_text += "Revenue Streams:\n"
            report_text += f"- Confirmed Payments: {total_payments}\n"
            report_text += f"- Total Revenue: P{total_revenue:,.2f}\n"
        elif r_type == "Occupancy Statistics":
            report_text += "Occupancy Analysis:\n"
            report_text += f"- Occupied/Reserved Rooms: {occupied_rooms}\n"
            report_text += f"- Total Rooms: {total_rooms}\n"
            report_text += f"- Occupancy Rate: {occupancy_rate}\n"
        elif r_type == "Inventory Report":
            inventory_db = DatabaseManager()
            inv = inventory_db.fetch_one("SELECT COUNT(*) AS total_items, SUM(quantity) AS total_qty FROM inventory")
            inventory_db.close()
            total_items = inv['total_items'] or 0
            total_qty = inv['total_qty'] or 0
            report_text += "Inventory Summary:\n"
            report_text += f"- Total Inventory Items: {total_items}\n"
            report_text += f"- Total Quantity on Hand: {total_qty}\n"
        else:
            report_text += "Data not yet available for this report type.\n"
            
        report_text += "\n" + "=" * 40 + "\n"
        report_text += "End of Report."
        
        self.view.report_preview.setText(report_text)

    def save_report(self):
        report_text = self.view.report_preview.toPlainText().strip()
        if not report_text:
            QMessageBox.warning(self.view, "Save Report", "No report content is available to save.")
            return

        path, _ = QFileDialog.getSaveFileName(self.view, "Save Report", "hotel_report.txt", "Text Files (*.txt);;All Files (*)")
        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(report_text)
            QMessageBox.information(self.view, "Save Report", f"Report saved to {path}")
        except OSError as e:
            QMessageBox.critical(self.view, "Save Report", f"Unable to save report: {e}")

    def print_report(self):
        report_text = self.view.report_preview.toPlainText().strip()
        if not report_text:
            QMessageBox.warning(self.view, "Print Report", "No report content is available to print.")
            return

        printer = QPrinter()
        dialog = QPrintDialog(printer, self.view)
        dialog.setWindowTitle("Print Report")
        if dialog.exec() == QPrintDialog.DialogCode.Accepted:
            self.view.report_preview.print(printer)
