from models.booking_service import Booking
from models.room import room

class BookingController:
    # This acts as a helper service for Admin and Guest controllers
    # keeping the reservation logic centralized.
    
    @staticmethod
    def create_booking(user_id, room_id, check_in, check_out):
        # Additional logic to verify room availability could go here
        return Booking.create_booking(user_id, room_id, check_in, check_out)

    @staticmethod
    def cancel_booking(booking_id):
        # Implementation to cancel booking
        pass
