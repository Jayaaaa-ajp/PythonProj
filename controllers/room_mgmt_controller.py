from PyQt6.QtWidgets import QTableWidgetItem, QPushButton
from PyQt6.QtCore import Qt
from mysql.connector import Error as MySQLError
from views.room_mgmt_view import RoomMgmtView
from data.database_manager import DatabaseManager

class RoomMgmtController:
    def __init__(self, main_controller):
        self.main_controller = main_controller
        self.view = RoomMgmtView(self)
        self.load_data()

    def load_data(self, filters=None):
        db = DatabaseManager()
        
        sql = """
            SELECT 
                rm.id, rm.room_number, rt.type_name, rt.display_name, rm.floor, 
                rm.status, rt.bed_type, rt.base_price, rt.id as room_type_id
            FROM rooms rm
            JOIN room_types rt ON rm.room_type_id = rt.id
            WHERE 1=1
        """
        params = []
        
        if filters:
            if filters['room']:
                sql += " AND rm.room_number LIKE %s"
                params.append(f"%{filters['room']}%")
            if filters['type']:
                sql += " AND rt.type_name LIKE %s"
                params.append(f"%{filters['type']}%")
            if filters['status']:
                sql += " AND rm.status LIKE %s"
                params.append(f"%{filters['status']}%")
            if filters['floor']:
                sql += " AND rm.floor LIKE %s"
                params.append(f"%{filters['floor']}%")
                
        rooms = db.fetch_all(sql, tuple(params))
        db.close()
        
        self.current_data = rooms # Store for export
        self.populate_table(rooms)
        self.update_stats(rooms)

    def populate_table(self, data):
        self.view.table.setRowCount(0)
        for row_idx, r in enumerate(data):
            self.view.table.insertRow(row_idx)
            
            cols = [
                r['id'], r['room_number'], r['type_name'], r['display_name'],
                r['floor'], r['status'].upper(), r['bed_type'], f"P{r['base_price']:,.2f}"
            ]
            
            for col_idx, text in enumerate(cols):
                item = QTableWidgetItem(str(text))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Special styling for ID column (0)
                if col_idx == 0:
                    item.setBackground(Qt.GlobalColor.darkBlue)
                    item.setForeground(Qt.GlobalColor.white)
                    item.setFont(self.view.font()) # Keep default font but we could bold it
                    
                # Special styling for Status column (5)
                elif col_idx == 5:
                    status = str(text)
                    if status == "AVAILABLE":
                        item.setForeground(Qt.GlobalColor.green)
                    elif status == "OCCUPIED":
                        item.setForeground(Qt.GlobalColor.red)
                    elif status == "RESERVED":
                        item.setForeground(Qt.GlobalColor.darkYellow)
                    elif status == "MAINTENANCE":
                        item.setForeground(Qt.GlobalColor.gray)
                        
                self.view.table.setItem(row_idx, col_idx, item)
                
            # Action button
            action_btn = QPushButton("✏️ Edit")
            action_btn.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 3px; padding: 2px;")
            action_btn.clicked.connect(lambda checked, r_id=r['id']: self.edit_room(r_id))
            self.view.table.setCellWidget(row_idx, 8, action_btn)

    def update_stats(self, data):
        total = len(data)
        available = sum(1 for r in data if r['status'].upper() == 'AVAILABLE')
        occupied = sum(1 for r in data if r['status'].upper() == 'OCCUPIED')
        reserved = sum(1 for r in data if r['status'].upper() == 'RESERVED')
        maintenance = sum(1 for r in data if r['status'].upper() == 'MAINTENANCE')
        
        self.view.stat_labels['total'].setText(f"Total: {total}")
        self.view.stat_labels['available'].setText(f"Available: {available}")
        self.view.stat_labels['occupied'].setText(f"Occupied: {occupied}")
        self.view.stat_labels['reserved'].setText(f"Reserved: {reserved}")
        self.view.stat_labels['maintenance'].setText(f"Maintenance: {maintenance}")

    def apply_filters(self):
        filters = {
            'room': self.view.filters[0].text().strip(),
            'type': self.view.filters[1].text().strip(),
            'status': self.view.filters[2].text().strip(),
            'floor': self.view.filters[3].text().strip()
        }
        self.load_data(filters)
        
    def clear_filters(self):
        for f in self.view.filters:
            f.clear()
        self.load_data()
        
    def export_csv(self):
        if not hasattr(self, 'current_data') or not self.current_data:
            self.view.display_message("No data to export.")
            return
            
        from PyQt6.QtWidgets import QFileDialog
        import csv
        
        path, _ = QFileDialog.getSaveFileName(self.view, "Save Report", "Room_Report.csv", "CSV Files (*.csv)")
        if path:
            try:
                with open(path, mode='w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(["ID", "Room #", "Type", "Display Name", "Floor", "Status", "Bed Type", "Price/Night"])
                    for r in self.current_data:
                        writer.writerow([
                            r['id'], r['room_number'], r['type_name'], r['display_name'],
                            r['floor'], r['status'].upper(), r['bed_type'], r['base_price']
                        ])
                self.view.display_message("Report exported successfully!")
            except (OSError, PermissionError) as e:
                self.view.display_message(f"Error exporting report: {e}")

    def add_room(self):
        self._open_room_dialog()
        
    def edit_room(self, room_id):
        room_data = next((r for r in self.current_data if r['id'] == room_id), None)
        if room_data:
            self._open_room_dialog(room_data)
            
    def _open_room_dialog(self, room_data=None):
        db = DatabaseManager()
        room_types = db.fetch_all("SELECT id, type_name FROM room_types")
        
        from views.room_dialog import RoomDialog
        dialog = RoomDialog(room_data, room_types, self.view)
        if dialog.exec() == RoomDialog.DialogCode.Accepted:
            data = dialog.get_data()
            if not data['room_number']:
                self.view.display_message("Room Number is required.")
                db.close()
                return
                
            try:
                if room_data: # Update
                    db.execute_query(
                        "UPDATE rooms SET room_number=%s, room_type_id=%s, floor=%s, status=%s, is_available=%s WHERE id=%s",
                        (data['room_number'], data['room_type_id'], data['floor'], data['status'], data['is_available'], room_data['id'])
                    )
                    self.view.display_message("Room updated successfully!")
                else: # Insert
                    db.execute_query(
                        "INSERT INTO rooms (room_number, room_type_id, floor, status, features, is_available) VALUES (%s, %s, %s, %s, %s, %s)",
                        (data['room_number'], data['room_type_id'], data['floor'], data['status'], 'Standard', data['is_available'])
                    )
                    self.view.display_message("Room added successfully!")
                self.load_data()
            except MySQLError as e:
                self.view.display_message(f"Database error: {e}")
        db.close()
