from data.database_manager import DatabaseManager

class RoomInventoryLog:
    def __init__(self, id_=None, room_id=None, item_id=None, quantity_used=None, log_date=None, **kwargs):
        if 'id' in kwargs:
            id_ = kwargs.pop('id')
        self.id = id_
        self.room_id = room_id
        self.item_id = item_id
        self.quantity_used = quantity_used
        self.log_date = log_date

    @classmethod
    def get_logs_by_room(cls, room_id):
        db = DatabaseManager()
        rows = db.fetch_all("SELECT * FROM room_inventory_log WHERE room_id=%s", (room_id,))
        db.close()
        return [cls(**row) for row in rows]
