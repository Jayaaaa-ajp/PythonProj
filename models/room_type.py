from data.database_manager import DatabaseManager

class RoomType:
    def __init__(self, id_=None, type_code=None, type_name=None, display_name=None, description=None, base_price=None, max_occupancy=None, bed_type=None, amenities=None, created_at=None, **kwargs):
        if 'id' in kwargs:
            id_ = kwargs.pop('id')
        self.id = id_
        self.type_code = type_code
        self.type_name = type_name
        self.display_name = display_name
        self.description = description
        self.base_price = base_price
        self.max_occupancy = max_occupancy
        self.bed_type = bed_type
        self.amenities = amenities
        self.created_at = created_at

    @classmethod
    def get_all_room_types(cls):
        db = DatabaseManager()
        rows = db.fetch_all("SELECT * FROM room_types")
        db.close()
        return [cls(**row) for row in rows]

    def __str__(self):
        return f"{self.display_name} ({self.type_code}) - ${self.base_price}"
