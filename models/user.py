from data.database_manager import DatabaseManager

class User:
    def __init__(self, id=None, email=None, name=None, password=None, is_admin=0, contact=None, address=None, created_at=None):
        self.id = id
        self.email = email
        self.name = name
        self.password = password
        self.is_admin = is_admin
        self.contact = contact
        self.address = address
        self.created_at = created_at

    @classmethod
    def authenticate(cls, email, password):
        db = DatabaseManager()
        user_data = db.fetch_one("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        db.close()
        if user_data:
            return cls(**user_data)
        return None

    @classmethod
    def get_all_users(cls):
        db = DatabaseManager()
        rows = db.fetch_all("SELECT * FROM users")
        db.close()
        return [cls(**row) for row in rows]

    @classmethod
    def register(cls, email, name, password, contact, address, is_admin=0):
        db = DatabaseManager()
        try:
            db.execute_query('''
                INSERT INTO users (email, name, password, is_admin, contact, address) 
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (email, name, password, is_admin, contact, address))
            db.close()
            return True
        except Exception:
            db.close()
            return False

    def __str__(self):
        role_str = "ADMIN" if self.is_admin else "USER"
        return f"[{role_str}] {self.name} ({self.email})"
