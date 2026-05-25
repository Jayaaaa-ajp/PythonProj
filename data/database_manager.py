import mysql.connector
from mysql.connector import Error

DB_NAME = 'bluehaven_hotel'

class DatabaseManager:
    def __init__(self):
        self.conn = None
        self.cursor = None
        self._ensure_database_exists()
        self._connect_to_db()
        self._initialize_tables()

    def _ensure_database_exists(self):
        try:
            temp_conn = mysql.connector.connect(host='localhost', user='root', password='')
            temp_cursor = temp_conn.cursor()
            temp_cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
            temp_conn.commit()
            temp_cursor.close()
            temp_conn.close()
        except Error as e:
            print(f"Error checking/creating database: {e}")

    def _connect_to_db(self):
        try:
            self.conn = mysql.connector.connect(host='localhost', user='root', password='', database=DB_NAME)
            self.cursor = self.conn.cursor(dictionary=True)
        except Error as e:
            print(f"Error connecting to MySQL Database: {e}")

    def _initialize_tables(self):
        if not self.conn or not self.conn.is_connected():
            return

        try:
            # Users Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT(11) AUTO_INCREMENT PRIMARY KEY,
                    email VARCHAR(255),
                    name VARCHAR(255),
                    password VARCHAR(255),
                    is_admin TINYINT(1),
                    contact VARCHAR(50),
                    address TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Room Types Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS room_types (
                    id INT(11) AUTO_INCREMENT PRIMARY KEY,
                    type_code VARCHAR(50),
                    type_name VARCHAR(100),
                    display_name VARCHAR(100),
                    description TEXT,
                    base_price DECIMAL(10,2),
                    max_occupancy INT(11),
                    bed_type VARCHAR(100),
                    amenities LONGTEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Rooms Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS rooms (
                    id INT(11) AUTO_INCREMENT PRIMARY KEY,
                    room_number VARCHAR(20),
                    room_type_id INT(11),
                    floor INT(11),
                    status VARCHAR(50),
                    features LONGTEXT,
                    is_available TINYINT(1),
                    FOREIGN KEY(room_type_id) REFERENCES room_types(id)
                )
            ''')

            # Services Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS services (
                    id INT(11) AUTO_INCREMENT PRIMARY KEY,
                    service_name VARCHAR(255),
                    description TEXT,
                    price DECIMAL(10,2),
                    category VARCHAR(100)
                )
            ''')

            # Inventory Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS inventory (
                    id INT(11) AUTO_INCREMENT PRIMARY KEY,
                    item_name VARCHAR(255),
                    category VARCHAR(100),
                    quantity INT(11),
                    reorder_level INT(11),
                    unit_price DECIMAL(10,2),
                    location VARCHAR(100),
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            ''')

            # Reservations Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS reservations (
                    id VARCHAR(8) PRIMARY KEY,
                    user_id INT,
                    room_id INT,
                    check_in_date DATE NOT NULL,
                    check_out_date DATE NOT NULL,
                    status VARCHAR(20) DEFAULT 'Pending',
                    total_amount DECIMAL(10, 2),
                    payment_status VARCHAR(20) DEFAULT 'Unpaid',
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (room_id) REFERENCES rooms(id)
                )
            ''')
            self.cursor.fetchall()
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS payments (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    receipt_number VARCHAR(50) UNIQUE NOT NULL,
                    reservation_id VARCHAR(8) NOT NULL,
                    amount DECIMAL(10, 2) NOT NULL,
                    payment_method VARCHAR(50),
                    payment_date DATETIME,
                    status VARCHAR(20),
                    FOREIGN KEY (reservation_id) REFERENCES reservations(id)
                )
            ''')

            # Booking Services Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS booking_services (
                    id INT(11) AUTO_INCREMENT PRIMARY KEY,
                    reservation_id CHAR(8),
                    service_id INT(11),
                    quantity INT(11),
                    total_price DECIMAL(10,2),
                    service_date DATE,
                    FOREIGN KEY(reservation_id) REFERENCES reservations(id),
                    FOREIGN KEY(service_id) REFERENCES services(id)
                )
            ''')

            # Room Inventory Log Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS room_inventory_log (
                    id INT(11) AUTO_INCREMENT PRIMARY KEY,
                    room_id INT(11),
                    item_id INT(11),
                    quantity_used INT(11),
                    log_date DATE,
                    FOREIGN KEY(room_id) REFERENCES rooms(id),
                    FOREIGN KEY(item_id) REFERENCES inventory(id)
                )
            ''')

            # Insert default admin if not exists
            self.cursor.execute("SELECT * FROM users WHERE name='admin'")
            admin_users = self.cursor.fetchall()
            if not admin_users:
                self.cursor.execute('''
                    INSERT INTO users (email, name, password, is_admin, contact, address) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                ''', ('admin@bluehaven.com', 'admin', 'admin', 1, '000000', 'System'))

            # Insert dummy room types if none exist
            self.cursor.execute("SELECT * FROM room_types")
            existing_rooms = self.cursor.fetchall()
            if not existing_rooms:
                dummy_rooms = [
                    ('SGL', 'Single Room', 'Standard Single', 'Designed for one guest with comfortable bed, air-conditioning, TV, free Wi-Fi, work desk, and private bathroom.\nPerfect for: Ideal for solo travelers seeking affordable stay.', 1500.00, 1, 'Single bed', 'Single bed,Free Wi-Fi,Flat-screen TV,Private bathroom,Air conditioning'),
                    ('QN', 'Queen Room', 'Standard Queen', 'Ideal for two guests with Queen-sized bed, air-conditioning, TV, free Wi-Fi, and private bathroom.\nPerfect for: Perfect for couples or travel companions.', 3400.00, 2, 'Queen-size bed', 'Queen-size bed,Free Wi-Fi,Mini fridge,Private bathroom,Air conditioning'),
                    ('KNG', 'King Suite', 'Luxury King Suite', 'Luxury accommodation with King bed, separate living area, premium amenities, and enhanced privacy.\nPerfect for: Ideal for guests seeking exclusive high-end experience.', 5500.00, 2, 'King bed', 'King bed,Living area,Premium Toiletries,Free Wi-Fi,Air conditioning')
                ]
                for room in dummy_rooms:
                    self.cursor.execute('''
                        INSERT INTO room_types (type_code, type_name, display_name, description, base_price, max_occupancy, bed_type, amenities)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ''', room)

            # Insert dummy physical rooms if none exist
            self.cursor.execute("SELECT * FROM rooms")
            existing_physical_rooms = self.cursor.fetchall()
            if not existing_physical_rooms:
                self.cursor.execute("SELECT id, type_code FROM room_types")
                types = self.cursor.fetchall()
                room_number = 101
                for rt in types:
                    for i in range(9): # 9 rooms per type
                        floor = (i // 3) + 1
                        self.cursor.execute('''
                            INSERT INTO rooms (room_number, room_type_id, floor, status, features, is_available)
                            VALUES (%s, %s, %s, %s, %s, %s)
                        ''', (f"{room_number}", rt['id'], floor, 'AVAILABLE', 'Standard features', 1))
                        room_number += 1

            # Insert dummy services if none exist
            self.cursor.execute("SELECT * FROM services")
            existing_services = self.cursor.fetchall()
            if not existing_services:
                dummy_services = [
                    ('Swimming Pool', 'Heated outdoor pool', 0.00, 'Recreation'),
                    ('Fitness Center', 'Modern gym equipment', 0.00, 'Recreation'),
                    ('Restaurant & Bar', 'Fine dining & cocktails', 0.00, 'Dining'),
                    ('Secure Parking', '24/7 monitored parking', 0.00, 'Facility'),
                    ('Concierge', 'Personalized assistance', 0.00, 'Service'),
                    ('Room Service', '24-hour service', 0.00, 'Dining'),
                    ('Laundry', 'Dry cleaning service', 0.00, 'Service'),
                    ('Airport Transfer', 'Complimentary shuttle', 0.00, 'Transport')
                ]
                for svc in dummy_services:
                    self.cursor.execute('''
                        INSERT INTO services (service_name, description, price, category)
                        VALUES (%s, %s, %s, %s)
                    ''', svc)

            # Insert dummy reservations if none exist
            self.cursor.execute("SELECT * FROM reservations")
            existing_reservations = self.cursor.fetchall()
            if not existing_reservations:
                # Need dummy users first
                dummy_users = [
                    ('guest1@example.com', 'adfasfsaaszxca', 'pass', 0, '0000', 'N/A'),
                    ('guest2@example.com', 'asdasdsad', 'pass', 0, '0000', 'N/A'),
                    ('guest3@example.com', 'angelo', 'pass', 0, '0000', 'N/A')
                ]
                for u in dummy_users:
                    self.cursor.execute("SELECT id FROM users WHERE email=%s", (u[0],))
                    if not self.cursor.fetchall():
                        self.cursor.execute('INSERT INTO users (email, name, password, is_admin, contact, address) VALUES (%s, %s, %s, %s, %s, %s)', u)
                
                # Fetch users and rooms
                self.cursor.execute("SELECT id, name FROM users WHERE is_admin=0")
                users = self.cursor.fetchall()
                self.cursor.execute("SELECT id FROM rooms LIMIT 3")
                rooms = self.cursor.fetchall()

                if len(users) >= 3 and len(rooms) >= 3:
                    import uuid
                    dummy_res = [
                        (str(uuid.uuid4())[:8].upper(), users[0]['id'], rooms[0]['id'], '2025-12-18', '2025-12-21', 'Confirmed', 0.00, 'Paid'),
                        (str(uuid.uuid4())[:8].upper(), users[1]['id'], rooms[1]['id'], '2025-12-18', '2025-12-22', 'Reserved', 0.00, 'Pending'),
                        (str(uuid.uuid4())[:8].upper(), users[2]['id'], rooms[2]['id'], '2025-12-18', '2025-12-24', 'Confirmed', 0.00, 'Paid')
                    ]
                    for res in dummy_res:
                        self.cursor.execute('''
                            INSERT INTO reservations (id, user_id, room_id, check_in_date, check_out_date, status, total_amount, payment_status)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ''', res)

                # Seed dummy payments for the 'Paid' reservations
                self.cursor.execute("SELECT id, total_amount FROM reservations WHERE payment_status='Paid'")
                paid_res = self.cursor.fetchall()
                self.cursor.execute("SELECT * FROM payments")
                if not self.cursor.fetchall() and paid_res:
                    from datetime import datetime
                    for idx, res in enumerate(paid_res):
                        receipt = f"RCPT{datetime.now().strftime('%Y%m%d%H%M%S')}{idx}"
                        self.cursor.execute('''
                            INSERT INTO payments (receipt_number, reservation_id, amount, payment_method, payment_date, status)
                            VALUES (%s, %s, %s, %s, %s, %s)
                        ''', (receipt, res['id'], 0.00, 'Cash', datetime.now(), 'CONFIRMED'))

            self.conn.commit()
        except Error as e:
            print(f"Error initializing tables: {e}")

    def execute_query(self, query, params=()):
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return self.cursor
        except Error as e:
            print(f"Error executing query: {e}")
            return None

    def fetch_all(self, query, params=()):
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except Error as e:
            print(f"Error fetching all: {e}")
            return []

    def fetch_one(self, query, params=()):
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchone()
        except Error as e:
            print(f"Error fetching one: {e}")
            return None

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.conn and self.conn.is_connected():
            self.conn.close()
