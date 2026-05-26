from views.user_view import UserView
from models.service import Service
from models.room import Room
from models.room_type import RoomType

class GuestController:
    def __init__(self, main_controller, current_user):
        self.main_controller = main_controller
        self.current_user = current_user
        self.view = UserView(self)

    def view_services(self):
        services = Service.get_all_services()
        msg = "\n".join([str(s) for s in services]) if services else "No services available at the moment."
        self.view.display_message(f"--- Hotel Services ---\n{msg}")

    def make_reservation(self):
        # For regular users, do not reveal detailed room info (room numbers, internal status).
        # Show only counts and available room types/prices.
        rooms = Room.get_all_rooms()
        available_count = sum(1 for r in rooms if r.is_available)

        room_types = RoomType.get_all_room_types()
        types_msg = "\n".join([f"{rt.display_name} - ${rt.base_price:,.2f}" for rt in room_types]) if room_types else "No room types defined."

        if available_count:
            msg = f"{available_count} rooms available.\n\nAvailable Types:\n{types_msg}"
        else:
            msg = "No rooms available."

        self.view.display_message(f"--- Reservation ---\n{msg}\n\nReservation logic implementation in progress.")

    def check_in(self):
        self.view.display_message("Check-in feature coming soon.")

    def check_out(self):
        self.view.display_message("Check-out feature coming soon.")

    def process_payments(self):
        self.view.display_message("Payment processing feature coming soon.")

    def access_profile(self):
        self.view.display_message(f"--- Your Profile ---\n{str(self.current_user)}")

    def set_user(self, user):
        self.current_user = user

    def logout(self):
        self.main_controller.show_auth_view()
