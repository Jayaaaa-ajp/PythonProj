class Hotel:
    def __init__(self, hotel_id, name, location):
        self.hotel_id = hotel_id
        self.name = name
        self.location = location
        self.rooms = []

    def add_room(self, room):
        self.rooms.append(room)

    def __str__(self):
        return f"{self.name} ({self.location})"
