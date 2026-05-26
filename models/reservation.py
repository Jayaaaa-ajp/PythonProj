from data.database_manager import DatabaseManager
import random
import string

#MODELs
class Reservation:
    def __init__(self, id_=None, user_id=None, guest_name=None, room_id=None, room_type_id=None, bed_type=None, num_guests=None, contact=None, nationality=None, breakfast_option=None, check_in=None, check_out=None, total_price=None, status=None, paid=0, amount_paid=None, change_amount=None, payment_method=None, payment_date=None, receipt_number=None, special_requests=None, created_at=None, **kwargs):
        if 'id' in kwargs:
            id_ = kwargs.pop('id')
        self.id = id_
        self.user_id = user_id
        self.guest_name = guest_name
        self.room_id = room_id
        self.room_type_id = room_type_id
        self.bed_type = bed_type
        self.num_guests = num_guests
        self.contact = contact
        self.nationality = nationality
        self.breakfast_option = breakfast_option
        self.check_in = check_in
        self.check_out = check_out
        self.total_price = total_price
        self.status = status
        self.paid = paid
        self.amount_paid = amount_paid
        self.change_amount = change_amount
        self.payment_method = payment_method
        self.payment_date = payment_date
        self.receipt_number = receipt_number
        self.special_requests = special_requests
        self.created_at = created_at

    @staticmethod
    def generate_id():
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

    @classmethod
    def get_all_reservations(cls):
        db = DatabaseManager()
        rows = db.fetch_all("SELECT * FROM reservations")
        db.close()
        return [cls(**row) for row in rows]

    def __str__(self):
        return f"Res {self.id}: {self.guest_name} | Room {self.room_id} | In: {self.check_in} Out: {self.check_out} | [{self.status}]"
