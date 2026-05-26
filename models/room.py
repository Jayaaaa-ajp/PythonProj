from data.database_manager import DatabaseManager

class Room:
    def __init__(self, id_=None, room_number=None, room_type_id=None, floor=None, status=None, features=None, is_available=1, **kwargs):
        if 'id' in kwargs:
            id_ = kwargs.pop('id')
        self.id = id_
        self.room_number = room_number
        self.room_type_id = room_type_id
        self.floor = floor
        self.status = status
        self.features = features
        self.is_available = is_available

    @classmethod
    def get_all_rooms(cls):
        db = DatabaseManager()
        rows = db.fetch_all("SELECT * FROM rooms")
        db.close()
        return [cls(**row) for row in rows]

    def __str__(self):
        availability = "Available" if self.is_available else "Not Available"
        return f"Room {self.room_number} (Type {self.room_type_id}) - {availability} - Status: {self.status}"
