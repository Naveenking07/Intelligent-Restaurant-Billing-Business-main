import sqlite3
from datetime import datetime
import os

DATABASE_PATH = 'database/restaurant.db'

def init_db():
    """Initialize database with required tables"""
    # Create database directory if it doesn't exist
    os.makedirs('database', exist_ok=True)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Menu Items Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            cost_price REAL NOT NULL,
            description TEXT,
            is_available BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Orders Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number TEXT UNIQUE NOT NULL,
            customer_name TEXT,
            customer_phone TEXT,
            table_number INTEGER,
            total_amount REAL NOT NULL,
            tax_amount REAL NOT NULL,
            discount_amount REAL DEFAULT 0,
            payment_method TEXT DEFAULT 'cash',
            order_status TEXT DEFAULT 'completed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Order Items Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            menu_item_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (menu_item_id) REFERENCES menu_items (id)
        )
    ''')
    
    # Inventory Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ingredient_name TEXT NOT NULL,
            current_stock REAL NOT NULL,
            minimum_stock REAL NOT NULL,
            unit TEXT NOT NULL,
            cost_per_unit REAL NOT NULL,
            supplier TEXT,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Recipe Ingredients Table (for calculating ingredient requirements)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recipe_ingredients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            menu_item_id INTEGER NOT NULL,
            ingredient_id INTEGER NOT NULL,
            quantity_required REAL NOT NULL,
            FOREIGN KEY (menu_item_id) REFERENCES menu_items (id),
            FOREIGN KEY (ingredient_id) REFERENCES inventory (id)
        )
    ''')
    
    # Customer Analytics Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customer_analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_phone TEXT,
            total_orders INTEGER DEFAULT 0,
            total_spent REAL DEFAULT 0,
            favorite_items TEXT,
            last_visit TIMESTAMP,
            customer_segment TEXT
        )
    ''')
    
    # Business Metrics Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS business_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            metric_date DATE NOT NULL,
            total_sales REAL NOT NULL,
            total_orders INTEGER NOT NULL,
            average_order_value REAL NOT NULL,
            peak_hour INTEGER,
            top_selling_item TEXT,
            profit_margin REAL,
            food_wastage REAL DEFAULT 0
        )
    ''')
    
    # Staff Management Tables
    
    # Staff Profiles Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            address TEXT,
            hire_date DATE NOT NULL,
            salary REAL,
            shift_preference TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Staff Attendance Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff_attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id TEXT NOT NULL,
            date DATE NOT NULL,
            clock_in_time TIMESTAMP,
            clock_out_time TIMESTAMP,
            total_hours REAL,
            shift_type TEXT,
            status TEXT DEFAULT 'present',
            notes TEXT,
            FOREIGN KEY (staff_id) REFERENCES staff (staff_id)
        )
    ''')
    
    # Staff Shifts Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff_shifts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shift_name TEXT NOT NULL,
            start_time TIME NOT NULL,
            end_time TIME NOT NULL,
            description TEXT,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Staff Schedule Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff_schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id TEXT NOT NULL,
            shift_id INTEGER NOT NULL,
            scheduled_date DATE NOT NULL,
            assigned_tables TEXT,
            assigned_counter INTEGER,
            status TEXT DEFAULT 'scheduled',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (staff_id) REFERENCES staff (staff_id),
            FOREIGN KEY (shift_id) REFERENCES staff_shifts (id)
        )
    ''')
    
    # Staff Tasks Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id TEXT NOT NULL,
            task_type TEXT NOT NULL,
            task_description TEXT,
            assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            status TEXT DEFAULT 'pending',
            priority TEXT DEFAULT 'medium',
            assigned_by TEXT,
            FOREIGN KEY (staff_id) REFERENCES staff (staff_id)
        )
    ''')
    
    # Staff Performance Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff_performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id TEXT NOT NULL,
            date DATE NOT NULL,
            orders_handled INTEGER DEFAULT 0,
            bills_generated INTEGER DEFAULT 0,
            tables_served INTEGER DEFAULT 0,
            customer_rating REAL DEFAULT 0,
            service_time_avg REAL DEFAULT 0,
            tasks_completed INTEGER DEFAULT 0,
            performance_score REAL DEFAULT 0,
            FOREIGN KEY (staff_id) REFERENCES staff (staff_id)
        )
    ''')
    
    # Staff Login Sessions Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id TEXT NOT NULL,
            login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            logout_time TIMESTAMP,
            session_duration REAL,
            ip_address TEXT,
            device_info TEXT,
            FOREIGN KEY (staff_id) REFERENCES staff (staff_id)
        )
    ''')
    
    # Staff Roles & Permissions Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff_roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name TEXT UNIQUE NOT NULL,
            permissions TEXT NOT NULL,
            description TEXT,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Customer Feedback Tables
    
    # Feedback Categories Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT UNIQUE NOT NULL,
            description TEXT,
            icon TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Customer Feedback Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customer_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feedback_id TEXT UNIQUE NOT NULL,
            order_id INTEGER,
            customer_name TEXT,
            customer_phone TEXT,
            customer_email TEXT,
            visit_date DATE NOT NULL,
            overall_rating INTEGER NOT NULL CHECK (overall_rating >= 1 AND overall_rating <= 5),
            food_rating INTEGER CHECK (food_rating >= 1 AND food_rating <= 5),
            service_rating INTEGER CHECK (service_rating >= 1 AND service_rating <= 5),
            ambiance_rating INTEGER CHECK (ambiance_rating >= 1 AND ambiance_rating <= 5),
            value_rating INTEGER CHECK (value_rating >= 1 AND value_rating <= 5),
            category_id INTEGER,
            feedback_text TEXT,
            suggestions TEXT,
            would_recommend BOOLEAN,
            visit_frequency TEXT,
            staff_member TEXT,
            table_number INTEGER,
            status TEXT DEFAULT 'new',
            response_text TEXT,
            responded_by TEXT,
            responded_at TIMESTAMP,
            is_anonymous BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (category_id) REFERENCES feedback_categories (id)
        )
    ''')
    
    # Feedback Responses Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback_responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feedback_id TEXT NOT NULL,
            response_text TEXT NOT NULL,
            response_type TEXT DEFAULT 'management',
            responded_by TEXT NOT NULL,
            is_public BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (feedback_id) REFERENCES customer_feedback (feedback_id)
        )
    ''')
    
    # Feedback Analytics Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback_analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE NOT NULL,
            total_feedback INTEGER DEFAULT 0,
            avg_overall_rating REAL DEFAULT 0,
            avg_food_rating REAL DEFAULT 0,
            avg_service_rating REAL DEFAULT 0,
            avg_ambiance_rating REAL DEFAULT 0,
            avg_value_rating REAL DEFAULT 0,
            positive_feedback INTEGER DEFAULT 0,
            negative_feedback INTEGER DEFAULT 0,
            neutral_feedback INTEGER DEFAULT 0,
            response_rate REAL DEFAULT 0,
            nps_score REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Feedback Surveys Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback_surveys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            survey_name TEXT NOT NULL,
            survey_description TEXT,
            questions TEXT NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Restaurant Tables Management
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS restaurant_tables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_number INTEGER UNIQUE NOT NULL,
            capacity INTEGER NOT NULL,
            table_type TEXT NOT NULL DEFAULT 'regular',
            location TEXT,
            status TEXT DEFAULT 'available',
            is_active BOOLEAN DEFAULT 1,
            special_features TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CHECK (status IN ('available', 'occupied', 'reserved', 'cleaning', 'out_of_order')),
            CHECK (table_type IN ('regular', 'vip', 'outdoor', 'private_dining', 'bar'))
        )
    ''')
    
    # Table Reservations
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS table_reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reservation_id TEXT UNIQUE NOT NULL,
            table_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            customer_phone TEXT NOT NULL,
            customer_email TEXT,
            reservation_time TIMESTAMP NOT NULL,
            party_size INTEGER NOT NULL,
            special_requests TEXT,
            status TEXT DEFAULT 'confirmed',
            notes TEXT,
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (table_id) REFERENCES restaurant_tables (id),
            CHECK (status IN ('confirmed', 'cancelled', 'completed', 'no_show'))
        )
    ''')
    
    # Table Assignments (staff to tables)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS table_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_id INTEGER NOT NULL,
            staff_id TEXT NOT NULL,
            assignment_date DATE NOT NULL,
            assigned_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (table_id) REFERENCES restaurant_tables (id),
            FOREIGN KEY (staff_id) REFERENCES staff (staff_id),
            UNIQUE(table_id, assignment_date)
        )
    ''')
    
    # Table Status Log
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS table_status_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_id INTEGER NOT NULL,
            old_status TEXT,
            new_status TEXT NOT NULL,
            changed_by TEXT,
            notes TEXT,
            changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (table_id) REFERENCES restaurant_tables (id)
        )
    ''')
    
    # Survey Responses Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS survey_responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            survey_id INTEGER NOT NULL,
            customer_phone TEXT,
            customer_email TEXT,
            responses TEXT NOT NULL,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (survey_id) REFERENCES feedback_surveys (id)
        )
    ''')
    
    # Insert sample data
    insert_sample_data(cursor)
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

def insert_sample_data(cursor):
    """Insert sample data for demonstration - only if tables are empty"""
    
    # Check if data already exists - if menu_items has data, skip all sample inserts
    cursor.execute('SELECT COUNT(*) FROM menu_items')
    if cursor.fetchone()[0] > 0:
        return  # Data already exists, skip
    
    # Sample menu items
    menu_items = [
        ('Margherita Pizza', 'Main Course', 299.00, 150.00, 'Classic pizza with tomato sauce and mozzarella'),
        ('Chicken Biryani', 'Main Course', 349.00, 180.00, 'Aromatic basmati rice with spiced chicken'),
        ('Caesar Salad', 'Appetizer', 199.00, 80.00, 'Fresh romaine lettuce with caesar dressing'),
        ('Chocolate Brownie', 'Dessert', 149.00, 60.00, 'Rich chocolate brownie with vanilla ice cream'),
        ('Fresh Lime Soda', 'Beverage', 79.00, 25.00, 'Refreshing lime soda with mint'),
        ('Paneer Butter Masala', 'Main Course', 279.00, 140.00, 'Creamy paneer curry with butter naan'),
        ('Fish and Chips', 'Main Course', 399.00, 200.00, 'Crispy battered fish with french fries'),
        ('Garlic Bread', 'Appetizer', 129.00, 45.00, 'Toasted bread with garlic butter'),
        ('Mango Lassi', 'Beverage', 99.00, 35.00, 'Traditional yogurt drink with mango'),
        ('Tiramisu', 'Dessert', 179.00, 75.00, 'Italian coffee-flavored dessert')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO menu_items (name, category, price, cost_price, description)
        VALUES (?, ?, ?, ?, ?)
    ''', menu_items)
    
    # Sample inventory items - only insert if table is empty
    cursor.execute('SELECT COUNT(*) FROM inventory')
    if cursor.fetchone()[0] == 0:
        inventory_items = [
            ('Tomatoes', 50.0, 10.0, 'kg', 40.0, 'Fresh Produce Supplier'),
            ('Chicken', 25.0, 5.0, 'kg', 180.0, 'Meat Supplier Co'),
            ('Rice', 100.0, 20.0, 'kg', 60.0, 'Grain Distributors'),
            ('Cheese', 15.0, 3.0, 'kg', 300.0, 'Dairy Fresh Ltd'),
            ('Flour', 80.0, 15.0, 'kg', 35.0, 'Grain Distributors'),
            ('Onions', 40.0, 8.0, 'kg', 25.0, 'Fresh Produce Supplier'),
            ('Oil', 20.0, 5.0, 'liters', 120.0, 'Cooking Essentials'),
            ('Spices Mix', 10.0, 2.0, 'kg', 200.0, 'Spice House'),
            ('Lettuce', 8.0, 2.0, 'kg', 80.0, 'Fresh Produce Supplier'),
            ('Chocolate', 5.0, 1.0, 'kg', 400.0, 'Sweet Supplies Inc')
        ]
        cursor.executemany('''
            INSERT INTO inventory (ingredient_name, current_stock, minimum_stock, unit, cost_per_unit, supplier)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', inventory_items)
    
    # Sample staff roles
    staff_roles = [
        ('Manager', 'all_access,staff_management,reports,billing,inventory', 'Full system access and staff management'),
        ('Cashier', 'billing,orders,customer_info', 'Handle billing and customer orders'),
        ('Waiter', 'orders,table_management,customer_service', 'Take orders and serve customers'),
        ('Kitchen Staff', 'orders,inventory,food_preparation', 'Prepare food and manage kitchen inventory'),
        ('Admin', 'all_access,system_settings,user_management', 'System administration and settings')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO staff_roles (role_name, permissions, description)
        VALUES (?, ?, ?)
    ''', staff_roles)
    
    # Sample shifts
    shifts = [
        ('Morning Shift', '06:00', '14:00', 'Early morning to afternoon shift'),
        ('Afternoon Shift', '14:00', '22:00', 'Afternoon to evening shift'),
        ('Night Shift', '22:00', '06:00', 'Night shift for 24/7 operations'),
        ('Split Shift', '11:00', '15:00', 'Lunch rush shift')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO staff_shifts (shift_name, start_time, end_time, description)
        VALUES (?, ?, ?, ?)
    ''', shifts)
    
    # Sample staff members
    staff_members = [
        ('STF001', 'John Manager', 'Manager', '+91-9876543210', 'john.manager@restaurant.com', '123 Main St', '2023-01-15', 50000.00, 'Morning Shift'),
        ('STF002', 'Sarah Cashier', 'Cashier', '+91-9876543211', 'sarah.cashier@restaurant.com', '456 Oak Ave', '2023-02-01', 25000.00, 'Afternoon Shift'),
        ('STF003', 'Mike Waiter', 'Waiter', '+91-9876543212', 'mike.waiter@restaurant.com', '789 Pine St', '2023-02-15', 20000.00, 'Morning Shift'),
        ('STF004', 'Lisa Kitchen', 'Kitchen Staff', '+91-9876543213', 'lisa.kitchen@restaurant.com', '321 Elm St', '2023-03-01', 22000.00, 'Morning Shift'),
        ('STF005', 'David Waiter', 'Waiter', '+91-9876543214', 'david.waiter@restaurant.com', '654 Maple Ave', '2023-03-15', 20000.00, 'Afternoon Shift'),
        ('STF006', 'Emma Cashier', 'Cashier', '+91-9876543215', 'emma.cashier@restaurant.com', '987 Cedar St', '2023-04-01', 25000.00, 'Night Shift')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO staff (staff_id, name, role, phone, email, address, hire_date, salary, shift_preference)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', staff_members)
    
    # Sample feedback categories
    feedback_categories = [
        ('Food Quality', 'Feedback about food taste, freshness, and presentation', 'fas fa-utensils'),
        ('Service Quality', 'Feedback about staff service and customer care', 'fas fa-concierge-bell'),
        ('Ambiance', 'Feedback about restaurant atmosphere and environment', 'fas fa-home'),
        ('Cleanliness', 'Feedback about hygiene and cleanliness standards', 'fas fa-broom'),
        ('Value for Money', 'Feedback about pricing and value proposition', 'fas fa-dollar-sign'),
        ('Wait Time', 'Feedback about service speed and waiting times', 'fas fa-clock'),
        ('Staff Behavior', 'Feedback about staff attitude and professionalism', 'fas fa-users'),
        ('Menu Variety', 'Feedback about menu options and variety', 'fas fa-list'),
        ('Accessibility', 'Feedback about accessibility features and facilities', 'fas fa-wheelchair'),
        ('General', 'General feedback and suggestions', 'fas fa-comment')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO feedback_categories (category_name, description, icon)
        VALUES (?, ?, ?)
    ''', feedback_categories)
    
    # Sample customer feedback (using recent dates for trending issues)
    from datetime import date, timedelta
    today = date.today()
    
    sample_feedback = [
        ('FB001', None, 'John Doe', '+91-9876543210', 'john@email.com', (today - timedelta(days=1)).isoformat(), 5, 5, 5, 4, 5, 1, 'Excellent food and service! The biryani was amazing.', 'Keep up the good work!', 1, 'weekly', 'Mike Waiter', 5, 'responded'),
        ('FB002', None, 'Sarah Smith', '+91-9876543211', 'sarah@email.com', (today - timedelta(days=2)).isoformat(), 2, 2, 1, 3, 2, 2, 'Service was very slow and food was cold when it arrived.', 'Need to improve service speed and food temperature.', 0, 'monthly', 'David Waiter', 8, 'new'),
        ('FB003', None, 'Mike Johnson', '+91-9876543212', 'mike@email.com', (today - timedelta(days=3)).isoformat(), 3, 3, 2, 3, 3, 2, 'Average experience. Food was okay but service needs improvement.', 'Train staff to be more attentive.', 0, 'rarely', 'Mike Waiter', 12, 'new'),
        ('FB004', None, 'Lisa Brown', '+91-9876543213', 'lisa@email.com', (today - timedelta(days=4)).isoformat(), 5, 5, 5, 5, 4, 1, 'Outstanding experience! Will definitely come back.', 'Everything was perfect!', 1, 'weekly', 'Sarah Cashier', 3, 'responded'),
        ('FB005', None, 'Anonymous', None, None, (today - timedelta(days=5)).isoformat(), 2, 2, 1, 2, 2, 4, 'Very disappointed with the service and food quality.', 'Need major improvements in all areas.', 0, 'first_time', 'David Waiter', 15, 'new'),
        ('FB006', None, 'Tom Wilson', '+91-9876543214', 'tom@email.com', (today - timedelta(days=2)).isoformat(), 1, 1, 1, 2, 1, 3, 'Terrible experience. Food was undercooked and staff was rude.', 'Complete overhaul needed.', 0, 'first_time', 'Mike Waiter', 7, 'new'),
        ('FB007', None, 'Emma Davis', '+91-9876543215', 'emma@email.com', (today - timedelta(days=1)).isoformat(), 3, 4, 2, 3, 3, 2, 'Food was good but service was disappointing.', 'Better staff training required.', 0, 'weekly', 'David Waiter', 11, 'new'),
        ('FB008', None, 'Alex Chen', '+91-9876543216', 'alex@email.com', (today - timedelta(days=3)).isoformat(), 2, 3, 1, 2, 2, 4, 'Long wait times and poor customer service.', 'Improve efficiency and staff attitude.', 0, 'monthly', 'Sarah Cashier', 9, 'new')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO customer_feedback (
            feedback_id, order_id, customer_name, customer_phone, customer_email, 
            visit_date, overall_rating, food_rating, service_rating, ambiance_rating, 
            value_rating, category_id, feedback_text, suggestions, would_recommend, 
            visit_frequency, staff_member, table_number, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', sample_feedback)
    
    # Sample restaurant tables
    sample_tables = [
        (1, 2, 'regular', 'Main Dining Area', 'available', 1, '[]', 'Window table'),
        (2, 4, 'regular', 'Main Dining Area', 'available', 1, '[]', 'Center table'),
        (3, 4, 'regular', 'Main Dining Area', 'available', 1, '[]', 'Near kitchen'),
        (4, 6, 'regular', 'Main Dining Area', 'available', 1, '[]', 'Large family table'),
        (5, 2, 'vip', 'VIP Section', 'available', 1, '["private_booth", "premium_service"]', 'Private booth'),
        (6, 4, 'vip', 'VIP Section', 'available', 1, '["private_booth", "premium_service"]', 'VIP table with view'),
        (7, 8, 'private_dining', 'Private Room', 'available', 1, '["private_room", "projector", "sound_system"]', 'Conference/party room'),
        (8, 3, 'outdoor', 'Terrace', 'available', 1, '["outdoor_seating", "garden_view"]', 'Terrace table'),
        (9, 3, 'outdoor', 'Terrace', 'available', 1, '["outdoor_seating", "garden_view"]', 'Terrace corner'),
        (10, 4, 'bar', 'Bar Area', 'available', 1, '["bar_seating", "tv_view"]', 'Bar counter seating'),
        (11, 2, 'regular', 'Main Dining Area', 'occupied', 1, '[]', 'Quick service table'),
        (12, 4, 'regular', 'Main Dining Area', 'cleaning', 1, '[]', 'Recently vacated')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO restaurant_tables (
            table_number, capacity, table_type, location, status, is_active, special_features, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', sample_tables)
    
    # Sample table reservations
    from datetime import datetime, timedelta
    today = datetime.now()
    
    sample_reservations = [
        ('RES001', 5, 'John Smith', '+91-9876543210', 'john.smith@email.com', 
         (today + timedelta(hours=2)).isoformat(), 2, 'Anniversary dinner', 'confirmed', 'System'),
        ('RES002', 6, 'Sarah Johnson', '+91-9876543211', 'sarah.j@email.com', 
         (today + timedelta(hours=4)).isoformat(), 4, 'Birthday celebration', 'confirmed', 'System'),
        ('RES003', 7, 'Corporate Event', '+91-9876543212', 'events@company.com', 
         (today + timedelta(days=1, hours=1)).isoformat(), 8, 'Business meeting with lunch', 'confirmed', 'System')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO table_reservations (
            reservation_id, table_id, customer_name, customer_phone, customer_email,
            reservation_time, party_size, special_requests, status, created_by
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', sample_reservations)
    
    # Sample table assignments
    sample_assignments = [
        (1, 'STF001', today.date().isoformat(), 'System'),  # Table 1 to Mike Waiter
        (2, 'STF001', today.date().isoformat(), 'System'),  # Table 2 to Mike Waiter
        (3, 'STF002', today.date().isoformat(), 'System'),  # Table 3 to David Waiter
        (4, 'STF002', today.date().isoformat(), 'System'),  # Table 4 to David Waiter
        (5, 'STF001', today.date().isoformat(), 'System'),  # VIP Table 5 to Mike Waiter
        (6, 'STF001', today.date().isoformat(), 'System'),  # VIP Table 6 to Mike Waiter
        (8, 'STF002', today.date().isoformat(), 'System'),  # Outdoor Table 8 to David Waiter
        (9, 'STF002', today.date().isoformat(), 'System'),  # Outdoor Table 9 to David Waiter
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO table_assignments (
            table_id, staff_id, assignment_date, assigned_by
        ) VALUES (?, ?, ?, ?)
    ''', sample_assignments)

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn