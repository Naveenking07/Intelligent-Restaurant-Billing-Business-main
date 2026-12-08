import sqlite3
from datetime import datetime, timedelta
from .database import get_db_connection

class InventoryManager:
    def __init__(self):
        pass
    
    def get_inventory_status(self):
        """Get current inventory status"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                id,
                ingredient_name,
                current_stock,
                minimum_stock,
                unit,
                cost_per_unit,
                supplier,
                last_updated,
                CASE 
                    WHEN current_stock <= minimum_stock THEN 'Low Stock'
                    WHEN current_stock <= minimum_stock * 1.5 THEN 'Warning'
                    ELSE 'Good'
                END as status
            FROM inventory
            ORDER BY 
                CASE 
                    WHEN current_stock <= minimum_stock THEN 1
                    WHEN current_stock <= minimum_stock * 1.5 THEN 2
                    ELSE 3
                END,
                ingredient_name
        ''')
        
        inventory = cursor.fetchall()
        conn.close()
        
        return [dict(item) for item in inventory]
    
    def get_low_stock_alerts(self):
        """Get low stock alerts"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                ingredient_name,
                current_stock,
                minimum_stock,
                unit,
                supplier,
                (minimum_stock - current_stock) as shortage_amount
            FROM inventory
            WHERE current_stock <= minimum_stock
            ORDER BY (current_stock / minimum_stock)
        ''')
        
        alerts = cursor.fetchall()
        conn.close()
        
        return [dict(alert) for alert in alerts]
    
    def forecast_ingredient_requirements(self, days_ahead=7):
        """Forecast ingredient requirements based on historical data"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get all inventory items
        cursor.execute('''
            SELECT 
                i.ingredient_name,
                i.current_stock,
                i.minimum_stock,
                i.unit,
                i.cost_per_unit
            FROM inventory i
            ORDER BY i.ingredient_name
        ''')
        
        inventory_items = cursor.fetchall()
        
        # Try to get usage data from recipe_ingredients if available
        cursor.execute('''
            SELECT 
                i.ingredient_name,
                AVG(daily_usage.usage) as avg_daily_usage
            FROM inventory i
            LEFT JOIN (
                SELECT 
                    ri.ingredient_id,
                    DATE(o.created_at) as order_date,
                    SUM(ri.quantity_required * oi.quantity) as usage
                FROM recipe_ingredients ri
                JOIN order_items oi ON ri.menu_item_id = oi.menu_item_id
                JOIN orders o ON oi.order_id = o.id
                WHERE o.created_at >= date('now', '-30 days')
                GROUP BY ri.ingredient_id, DATE(o.created_at)
            ) daily_usage ON i.id = daily_usage.ingredient_id
            GROUP BY i.id, i.ingredient_name
        ''')
        
        usage_data = {row['ingredient_name']: row['avg_daily_usage'] for row in cursor.fetchall()}
        conn.close()
        
        # Calculate forecasted requirements
        requirements = []
        for item in inventory_items:
            # Use actual usage data if available, otherwise estimate based on stock turnover
            avg_usage = usage_data.get(item['ingredient_name'])
            
            if avg_usage is None or avg_usage == 0:
                # Estimate usage as 10% of current stock per day (conservative estimate)
                avg_usage = max(item['current_stock'] * 0.1, 1.0)
            
            forecasted_usage = avg_usage * days_ahead
            required_stock = forecasted_usage + item['minimum_stock']
            shortage = max(0, required_stock - item['current_stock'])
            
            requirements.append({
                'ingredient_name': item['ingredient_name'],
                'current_stock': float(item['current_stock']),
                'avg_daily_usage': round(float(avg_usage), 2),
                'forecasted_usage': round(float(forecasted_usage), 2),
                'required_stock': round(float(required_stock), 2),
                'shortage': round(float(shortage), 2),
                'unit': item['unit'],
                'action_needed': 'Order Required' if shortage > 0 else 'Sufficient'
            })
        
        return requirements
    
    def calculate_food_wastage(self, days=30):
        """Calculate food wastage based on expired or unused inventory"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # This is a simplified calculation
        # In a real system, you'd track expiry dates and actual wastage
        cursor.execute('''
            SELECT 
                i.ingredient_name,
                i.current_stock,
                i.cost_per_unit,
                i.unit,
                COALESCE(usage.total_used, 0) as total_used,
                COALESCE(usage.total_purchased, i.current_stock) as total_purchased
            FROM inventory i
            LEFT JOIN (
                SELECT 
                    ri.ingredient_id,
                    SUM(ri.quantity_required * oi.quantity) as total_used,
                    -- Assuming we purchased what we used plus current stock
                    SUM(ri.quantity_required * oi.quantity) + MAX(i2.current_stock) as total_purchased
                FROM recipe_ingredients ri
                JOIN order_items oi ON ri.menu_item_id = oi.menu_item_id
                JOIN orders o ON oi.order_id = o.id
                JOIN inventory i2 ON ri.ingredient_id = i2.id
                WHERE o.created_at >= date('now', '-{} days')
                GROUP BY ri.ingredient_id
            ) usage ON i.id = usage.ingredient_id
        '''.format(days))
        
        wastage_data = cursor.fetchall()
        conn.close()
        
        # Calculate wastage (simplified model)
        wastage_analysis = []
        total_wastage_cost = 0
        
        for item in wastage_data:
            # Assume 5% wastage rate for perishables (this would be configurable in real system)
            wastage_rate = 0.05 if item['ingredient_name'].lower() in ['tomatoes', 'lettuce', 'onions'] else 0.02
            estimated_wastage = item['total_purchased'] * wastage_rate
            wastage_cost = estimated_wastage * item['cost_per_unit']
            total_wastage_cost += wastage_cost
            
            wastage_analysis.append({
                'ingredient_name': item['ingredient_name'],
                'total_purchased': item['total_purchased'],
                'total_used': item['total_used'],
                'estimated_wastage': round(estimated_wastage, 2),
                'wastage_cost': round(wastage_cost, 2),
                'unit': item['unit']
            })
        
        return {
            'total_wastage_cost': round(total_wastage_cost, 2),
            'wastage_details': wastage_analysis,
            'period_days': days
        }
    
    def update_inventory_stock(self, ingredient_id, new_stock):
        """Update inventory stock levels"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE inventory 
                SET current_stock = ?, last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (new_stock, ingredient_id))
            
            conn.commit()
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"Error updating inventory: {str(e)}")
            return False
        finally:
            conn.close()
    
    def add_inventory_item(self, ingredient_data):
        """Add new inventory item"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO inventory (
                    ingredient_name, current_stock, minimum_stock, 
                    unit, cost_per_unit, supplier
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                ingredient_data['name'],
                ingredient_data['current_stock'],
                ingredient_data['minimum_stock'],
                ingredient_data['unit'],
                ingredient_data['cost_per_unit'],
                ingredient_data['supplier']
            ))
            
            conn.commit()
            return cursor.lastrowid
            
        except Exception as e:
            conn.rollback()
            print(f"Error adding inventory item: {str(e)}")
            return None
        finally:
            conn.close()
    
    def update_stock(self, stock_data):
        """Update stock for an existing item"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Get current stock first
            cursor.execute('SELECT current_stock FROM inventory WHERE ingredient_name = ?', 
                         (stock_data['item_name'],))
            result = cursor.fetchone()
            
            if not result:
                raise Exception("Item not found")
            
            current_stock = result['current_stock']
            new_stock = current_stock + float(stock_data['stock_change'])
            
            if new_stock < 0:
                raise Exception("Stock cannot be negative")
            
            cursor.execute('''
                UPDATE inventory 
                SET current_stock = ?, last_updated = CURRENT_TIMESTAMP
                WHERE ingredient_name = ?
            ''', (new_stock, stock_data['item_name']))
            
            conn.commit()
            return True
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Error updating stock: {str(e)}")
        finally:
            conn.close()
    
    def get_supplier_analysis(self):
        """Analyze supplier performance and costs"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                supplier,
                COUNT(*) as items_supplied,
                AVG(cost_per_unit) as avg_cost,
                SUM(current_stock * cost_per_unit) as total_inventory_value,
                COUNT(CASE WHEN current_stock <= minimum_stock THEN 1 END) as low_stock_items
            FROM inventory
            WHERE supplier IS NOT NULL
            GROUP BY supplier
            ORDER BY total_inventory_value DESC
        ''')
        
        suppliers = cursor.fetchall()
        conn.close()
        
        return [dict(supplier) for supplier in suppliers]