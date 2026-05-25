from views.admin_view import AdminView
from models.user import User
from models.room import Room
from models.reservation import Reservation
from models.service import Service

class AdminController:
    def __init__(self, main_controller, current_user):
        self.main_controller = main_controller
        self.current_user = current_user
        self.view = AdminView(self)

    def manage_users(self):
        users = User.get_all_users()
        msg = "\n".join([str(u) for u in users]) if users else "No users found."
        self.view.display_message(f"--- All Users ---\n{msg}")

    def monitor_database(self):
        msg = f"Total Users: {len(User.get_all_users())}\n"
        msg += f"Total Rooms: {len(Room.get_all_rooms())}\n"
        msg += f"Total Reservations: {len(Reservation.get_all_reservations())}"
        self.view.display_message(f"--- Database Report ---\n{msg}")

    def oversee_payments(self):
        reservations = Reservation.get_all_reservations()
        msg = "\n".join([f"Res {r.id}: ${r.amount_paid} / ${r.total_price} - Paid: {bool(r.paid)}" for r in reservations]) if reservations else "No payments found."
        self.view.display_message(f"--- Payments (via Reservations) ---\n{msg}")

    def manage_inventory(self):
        rooms = Room.get_all_rooms()
        msg = "\n".join([str(r) for r in rooms]) if rooms else "No rooms found."
        self.view.display_message(f"--- Room Inventory ---\n{msg}")

    def handle_checkin_checkout(self):
        self.view.display_message("Feature placeholder: Check-in/out logic for Admin.")

    def administer_maintenance(self):
        self.view.display_message("Feature placeholder: Maintenance log logic.")

    def manage_services(self):
        services = Service.get_all_services()
        msg = "\n".join([str(s) for s in services]) if services else "No services found."
        self.view.display_message(f"--- Hotel Services ---\n{msg}")

    def logout(self):
        self.main_controller.show_auth_view()
