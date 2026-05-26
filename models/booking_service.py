from data.database_manager import DatabaseManager

class BookingService:
    def __init__(self, id_=None, reservation_id=None, service_id=None, quantity=None, total_price=None, service_date=None, **kwargs):
        if 'id' in kwargs:
            id_ = kwargs.pop('id')
        self.id = id_
        self.reservation_id = reservation_id
        self.service_id = service_id
        self.quantity = quantity
        self.total_price = total_price
        self.service_date = service_date

    @classmethod
    def get_services_by_reservation(cls, reservation_id):
        db = DatabaseManager()
        rows = db.fetch_all("SELECT * FROM booking_services WHERE reservation_id=%s", (reservation_id,))
        db.close()
        return [cls(**row) for row in rows]
