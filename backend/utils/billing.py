import sqlite3
from datetime import datetime
import uuid
from .database import get_db_connection

class BillingSystem:
    def __init__(self):
        self.tax_rate = 0.18  # 18% GST
        self.service_charge_rate = 0.10  # 10% service charge
    
    def generate_bill(self, order_data):
        """Generate bill for an order"""
        try:
            # Extract order information
            items = order_data.get('items', [])
            customer_info = order_data.get('customer', {})
            table_number = order_data.get('table_number')
            discount_percent = order_data.get('discount', 0)
            
            # Calculate bill details
            bill_details = self.calculate_bill(items, discount_percent)
            
            # Generate unique order number
            order_number = self.generate_order_number()
            
            # Save order to database
            order_id = self.save_order(
                order_number, customer_info, table_number, 
                bill_details, items
            )
            
            # Update inventory
            self.update_inventory(items)
            
            # Update customer analytics
            if customer_info.get('phone'):
                self.update_customer_analytics(customer_info, bill_details['total'])
            
            # Prepare bill response
            bill = {
                'order_id': order_id,
                'order_number': order_number,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'customer': customer_info,
                'table_number': table_number,
                'items': items,
                'subtotal': bill_details['subtotal'],
                'discount': bill_details['discount'],
                'tax': bill_details['tax'],
                'service_charge': bill_details['service_charge'],
                'total': bill_details['total']
            }
            
            return bill
            
        except Exception as e:
            raise Exception(f"Error generating bill: {str(e)}")
    
    def calculate_bill(self, items, discount_percent=0):
        """Calculate bill totals"""
        subtotal = 0
        
        # Calculate subtotal
        for item in items:
            item_total = item['price'] * item['quantity']
            item['total'] = item_total
            subtotal += item_total
        
        # Calculate discount
        discount_amount = (subtotal * discount_percent) / 100
        
        # Calculate tax on discounted amount
        taxable_amount = subtotal - discount_amount
        tax_amount = taxable_amount * self.tax_rate
        
        # Calculate service charge
        service_charge = taxable_amount * self.service_charge_rate
        
        # Calculate total
        total = taxable_amount + tax_amount + service_charge
        
        return {
            'subtotal': round(subtotal, 2),
            'discount': round(discount_amount, 2),
            'tax': round(tax_amount, 2),
            'service_charge': round(service_charge, 2),
            'total': round(total, 2)
        }
    
    def generate_order_number(self):
        """Generate unique order number"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M')
        unique_id = str(uuid.uuid4())[:4].upper()
        return f"ORD-{timestamp}-{unique_id}"
    
    def save_order(self, order_number, customer_info, table_number, bill_details, items):
        """Save order to database"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Insert order
            cursor.execute('''
                INSERT INTO orders (
                    order_number, customer_name, customer_phone, table_number,
                    total_amount, tax_amount, discount_amount
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                order_number,
                customer_info.get('name', ''),
                customer_info.get('phone', ''),
                table_number,
                bill_details['total'],
                bill_details['tax'],
                bill_details['discount']
            ))
            
            order_id = cursor.lastrowid
            
            # Insert order items
            for item in items:
                cursor.execute('''
                    INSERT INTO order_items (
                        order_id, menu_item_id, quantity, unit_price, total_price
                    ) VALUES (?, ?, ?, ?, ?)
                ''', (
                    order_id,
                    item['id'],
                    item['quantity'],
                    item['price'],
                    item['total']
                ))
            
            conn.commit()
            return order_id
            
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def update_inventory(self, items):
        """Update inventory based on order items"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            for item in items:
                # Get recipe ingredients for this menu item
                cursor.execute('''
                    SELECT ri.ingredient_id, ri.quantity_required, i.ingredient_name
                    FROM recipe_ingredients ri
                    JOIN inventory i ON ri.ingredient_id = i.id
                    WHERE ri.menu_item_id = ?
                ''', (item['id'],))
                
                ingredients = cursor.fetchall()
                
                # Update inventory for each ingredient
                for ingredient in ingredients:
                    total_used = ingredient['quantity_required'] * item['quantity']
                    cursor.execute('''
                        UPDATE inventory 
                        SET current_stock = current_stock - ?,
                            last_updated = CURRENT_TIMESTAMP
                        WHERE id = ?
                    ''', (total_used, ingredient['ingredient_id']))
            
            conn.commit()
            
        except Exception as e:
            conn.rollback()
            print(f"Error updating inventory: {str(e)}")
        finally:
            conn.close()
    
    def update_customer_analytics(self, customer_info, order_total):
        """Update customer analytics"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            phone = customer_info.get('phone')
            
            # Check if customer exists
            cursor.execute('''
                SELECT * FROM customer_analytics WHERE customer_phone = ?
            ''', (phone,))
            
            existing_customer = cursor.fetchone()
            
            if existing_customer:
                # Update existing customer
                cursor.execute('''
                    UPDATE customer_analytics 
                    SET total_orders = total_orders + 1,
                        total_spent = total_spent + ?,
                        last_visit = CURRENT_TIMESTAMP
                    WHERE customer_phone = ?
                ''', (order_total, phone))
            else:
                # Create new customer record
                cursor.execute('''
                    INSERT INTO customer_analytics (
                        customer_phone, total_orders, total_spent, last_visit
                    ) VALUES (?, 1, ?, CURRENT_TIMESTAMP)
                ''', (phone, order_total))
            
            conn.commit()
            
        except Exception as e:
            conn.rollback()
            print(f"Error updating customer analytics: {str(e)}")
        finally:
            conn.close()
    
    def get_recent_orders(self, limit=10):
        """Get recent orders"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM orders 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (limit,))
        
        orders = cursor.fetchall()
        conn.close()
        
        return [dict(order) for order in orders]