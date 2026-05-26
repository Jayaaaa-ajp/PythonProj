from data.database_manager import DatabaseManager

class Inventory:
    def __init__(self, id_=None, item_name=None, category=None, quantity=None, reorder_level=None, unit_price=None, location=None, last_updated=None, **kwargs):
        if 'id' in kwargs:
            id_ = kwargs.pop('id')
        self.id = id_
        self.item_name = item_name
        self.category = category
        self.quantity = quantity
        self.reorder_level = reorder_level
        self.unit_price = unit_price
        self.location = location
        self.last_updated = last_updated

    @classmethod
    def get_all_inventory(cls):
        db = DatabaseManager()
        rows = db.fetch_all("SELECT * FROM inventory")
        db.close()
        return [cls(**row) for row in rows]

    def __str__(self):
        return f"{self.item_name} (Qty: {self.quantity}) - ${self.unit_price}"
