from PyQt6.QtCore import QDate
from mysql.connector import Error as MySQLError
from views.reserve_view import ReserveView
from models.room_type import RoomType
from models.room import Room

class ReserveController:
    def __init__(self, main_controller):
        self.main_controller = main_controller
        
        # Load Data
        self.room_types = RoomType.get_all_room_types()
        self.all_rooms = Room.get_all_rooms()
        
        self.view = ReserveView(self)
        self.populate_dropdowns()
        self.calculate_price()

    def populate_dropdowns(self):
        # Room Types
        for rt in self.room_types:
            self.view.room_type_cb.addItem(f"{rt.display_name} - P{rt.base_price:,.2f}/night", rt.id)
            
        # Breakfast
        self.view.breakfast_cb.addItems(["No Breakfast", "Continental (+P500)", "Full English (+P1,000)"])
        
        # Bed Types (Static for now, but could be dynamic)
        self.view.bed_type_cb.addItems(["Single", "Double", "Queen", "King"])
        
        self.update_available_rooms()

    def update_available_rooms(self):
        # Called when Room Type changes
        selected_rt_id = self.view.room_type_cb.currentData()
        if not selected_rt_id: return
        
        self.view.room_number_cb.clear()
        
        # Filter rooms by selected type and availability
        available_rooms = [r for r in self.all_rooms if r.room_type_id == selected_rt_id and r.is_available]
        
        for room in available_rooms:
            self.view.room_number_cb.addItem(f"Room {room.room_number} (Floor {room.floor})", room.id)
            
        self.view.update_availability_label(len(available_rooms))
        self.calculate_price()

    def calculate_price(self):
        selected_rt_id = self.view.room_type_cb.currentData()
        if not selected_rt_id: return
        
        # Find the selected room type
        room_type = next((rt for rt in self.room_types if rt.id == selected_rt_id), None)
        if not room_type: return
        
        # Calculate nights
        checkin = self.view.checkin_date.date()
        checkout = self.view.checkout_date.date()
        nights = checkin.daysTo(checkout)
        
        if nights <= 0:
            nights = 1 # Force at least 1 night for price estimation if dates are invalid
            
        # Get Breakfast Fee
        breakfast_text = self.view.breakfast_cb.currentText()
        breakfast_fee = 0
        if "+P500" in breakfast_text:
            breakfast_fee = 500
        elif "+P1,000" in breakfast_text:
            breakfast_fee = 1000
            
        num_guests = self.view.num_guests.value()
        
        # Breakfast is per guest, per night
        total_breakfast_cost = breakfast_fee * num_guests * nights
        
        # Extra Guest Fee (Optional standard logic: P500 per extra guest over 2)
        extra_guest_cost = 0
        if num_guests > 2:
            extra_guest_cost = (num_guests - 2) * 500 * nights
            
        total_price = (room_type.base_price * nights) + total_breakfast_cost + extra_guest_cost
        self.view.update_price_banner(total_price, nights)

    def submit_reservation(self):
        guest_name = self.view.guest_name_input.text().strip()
        contact = self.view.contact_input.text().strip()
        room_id = self.view.room_number_cb.currentData()
        
        if not guest_name or not room_id:
            self.view.display_message("Please provide a guest name and select a room.")
            return
            
        checkin = self.view.checkin_date.date().toString("yyyy-MM-dd")
        checkout = self.view.checkout_date.date().toString("yyyy-MM-dd")
        
        # Calculate final price
        selected_rt_id = self.view.room_type_cb.currentData()
        room_type = next((rt for rt in self.room_types if rt.id == selected_rt_id), None)
        nights = self.view.checkin_date.date().daysTo(self.view.checkout_date.date())
        if nights <= 0: nights = 1
        
        breakfast_fee = 0
        if "+P500" in self.view.breakfast_cb.currentText(): breakfast_fee = 500
        elif "+P1,000" in self.view.breakfast_cb.currentText(): breakfast_fee = 1000
        num_guests = self.view.num_guests.value()
        
        total_price = (room_type.base_price * nights) + (breakfast_fee * num_guests * nights)
        if num_guests > 2: total_price += (num_guests - 2) * 500 * nights

        from data.database_manager import DatabaseManager
        import uuid
        db = DatabaseManager()
        
        try:
            # 1. Check or Create User
            user = db.fetch_one("SELECT id FROM users WHERE name=%s LIMIT 1", (guest_name,))
            if user:
                user_id = user['id']
            else:
                db.execute_query(
                    "INSERT INTO users (email, name, password, is_admin, contact, address) VALUES (%s, %s, %s, %s, %s, %s)",
                    (f"{guest_name.replace(' ', '').lower()}@guest.com", guest_name, "pass", 0, contact, "N/A")
                )
                user_id = db.cursor.lastrowid
                
            # 2. Create Reservation
            res_id = str(uuid.uuid4())[:8].upper()
            db.execute_query(
                "INSERT INTO reservations (id, user_id, room_id, check_in_date, check_out_date, status, total_amount, payment_status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (res_id, user_id, room_id, checkin, checkout, 'Pending', total_price, 'Unpaid')
            )
            
            # 3. Mark room as unavailable
            db.execute_query("UPDATE rooms SET is_available = 0 WHERE id = %s", (room_id,))
            
            self.view.display_message(f"Reservation successful! ID: {res_id}")
            
            # Clear form
            self.view.guest_name_input.clear()
            self.view.contact_input.clear()
            self.view.requests_input.clear()
            self.view.num_guests.setValue(1)
            self.view.checkin_date.setDate(QDate.currentDate())
            self.view.checkout_date.setDate(QDate.currentDate().addDays(1))
            self.update_available_rooms()
            
        except MySQLError as e:
            self.view.display_message(f"Error creating reservation: {e}")
        finally:
            db.close()
