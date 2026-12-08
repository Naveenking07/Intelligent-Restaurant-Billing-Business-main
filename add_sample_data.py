"""
Add sample data to the database for testing analytics charts
"""
import sqlite3
from datetime import datetime, timedelta
import random

def add_sample_data():
    conn = sqlite3.connect('backend/database/restaurant.db')
    cursor = conn.cursor()
    
    print("Adding sample data...")
    
    # Add sample orders
    payment_methods = ['Cash', 'Card', 'UPI', 'Wallet']
    customers = ['John Doe', 'Jane Smith', 'Bob Johnson', 'Alice Williams', 'Charlie Brown']
    
    for i in range(50):
        # Create orders over the last 7 days
        days_ago = random.randint(0, 7)
        hours = random.randint(9, 22)
        minutes = random.randint(0, 59)
        
        order_date = datetime.now() - timedelta(days=days_ago)
        order_date = order_date.replace(hour=hours, minute=minutes)
        
        order_number = f"ORD{1000 + i}"
        customer_name = random.choice(customers)
        customer_phone = f"+91 {random.randint(70000, 99999)} {random.randint(10000, 99999)}"
        table_number = random.randint(1, 20)
        payment_method = random.choice(payment_methods)
        subtotal = random.uniform(200, 2000)
        tax_amount = subtotal * 0.18  # 18% tax
        discount_amount = 0
        total_amount = subtotal + tax_amount
        
        cursor.execute('''
            INSERT INTO orders (order_number, customer_name, customer_phone, table_number, 
                              payment_method, total_amount, tax_amount, discount_amount, order_status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (order_number, customer_name, customer_phone, table_number, 
              payment_method, total_amount, tax_amount, discount_amount, 'completed', order_date))
        
        order_id = cursor.lastrowid
        
        # Add order items
        num_items = random.randint(1, 5)
        for j in range(num_items):
            menu_item_id = random.randint(1, 20)  # Assuming menu items exist
            quantity = random.randint(1, 3)
            unit_price = random.uniform(50, 500)
            total_price = quantity * unit_price
            
            try:
                cursor.execute('''
                    INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price)
                    VALUES (?, ?, ?, ?, ?)
                ''', (order_id, menu_item_id, quantity, unit_price, total_price))
            except:
                pass  # Skip if menu item doesn't exist
    
    # Add sample feedback
    ratings = [5, 5, 5, 4, 4, 4, 4, 3, 3, 2, 1]  # Weighted towards positive
    categories = ['Food Quality', 'Service', 'Ambiance', 'Value for Money']
    
    for i in range(30):
        days_ago = random.randint(0, 30)
        feedback_date = datetime.now() - timedelta(days=days_ago)
        
        rating = random.choice(ratings)
        category = random.choice(categories)
        customer_name = random.choice(customers)
        
        comments = [
            "Great food and service!",
            "Loved the ambiance",
            "Good value for money",
            "Could be better",
            "Excellent experience",
            "Nice place",
            "Food was delicious",
            "Service was slow",
            "Will visit again"
        ]
        
        try:
            cursor.execute('''
                INSERT INTO customer_feedback (customer_name, rating, category, comments, 
                                              feedback_date, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (customer_name, rating, category, random.choice(comments), 
                  feedback_date, 'new'))
        except Exception as e:
            print(f"Error adding feedback: {e}")
    
    conn.commit()
    conn.close()
    
    print("Sample data added successfully!")
    print("- Added 50 orders with items")
    print("- Added 30 feedback entries")
    print("\nYou can now view the analytics charts with real data!")

if __name__ == '__main__':
    add_sample_data()
