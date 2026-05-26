from data.database_manager import DatabaseManager

class Service:
    def __init__(self, id_=None, service_name=None, description=None, price=None, category=None, **kwargs):
        if 'id' in kwargs:
            id_ = kwargs.pop('id')
        self.id = id_
        self.service_name = service_name
        self.description = description
        self.price = price
        self.category = category

    @classmethod
    def get_all_services(cls):
        db = DatabaseManager()
        rows = db.fetch_all("SELECT * FROM services")
        db.close()
        return [cls(**row) for row in rows]

    def __str__(self):
        return f"{self.service_name} ({self.category}) - ${self.price}"
