import sqlite3
from datetime import datetime, timedelta
import pandas as pd
from collections import defaultdict
from .database import get_db_connection

class BusinessAnalytics:
    def __init__(self):
        pass
    
    def get_dashboard_data(self):
        """Get comprehensive dashboard analytics"""
        return {
            'sales_summary': self.get_sales_summary(),
            'top_selling_items': self.get_top_selling_items(),
            'peak_hours': self.get_peak_hours(),
            'profit_analysis': self.get_profit_analysis(),
            'customer_insights': self.get_customer_insights(),
            'inventory_alerts': self.get_inventory_alerts()
        }
    
    def get_sales_summary(self, days=30):
        """Get sales summary for specified period"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Total sales and orders
        cursor.execute('''
            SELECT 
                COUNT(*) as total_orders,
                SUM(total_amount) as total_sales,
                AVG(total_amount) as avg_order_value
            FROM orders 
            WHERE created_at >= ? AND created_at <= ?
        ''', (start_date, end_date))
        
        summary = cursor.fetchone()
        
        # Daily sales trend
        cursor.execute('''
            SELECT 
                DATE(created_at) as sale_date,
                COUNT(*) as orders,
                SUM(total_amount) as sales
            FROM orders 
            WHERE created_at >= ? AND created_at <= ?
            GROUP BY DATE(created_at)
            ORDER BY sale_date
        ''', (start_date, end_date))
        
        daily_trends = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_orders': summary['total_orders'] or 0,
            'total_sales': round(summary['total_sales'] or 0, 2),
            'avg_order_value': round(summary['avg_order_value'] or 0, 2),
            'daily_trends': [dict(row) for row in daily_trends]
        }
    
    def get_top_selling_items(self, limit=10):
        """Get top selling menu items"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                m.name,
                m.category,
                m.price,
                m.cost_price,
                SUM(oi.quantity) as total_sold,
                SUM(oi.total_price) as total_revenue,
                SUM(oi.total_price - (m.cost_price * oi.quantity)) as total_profit
            FROM order_items oi
            JOIN menu_items m ON oi.menu_item_id = m.id
            JOIN orders o ON oi.order_id = o.id
            WHERE o.created_at >= date('now', '-30 days')
            GROUP BY m.id, m.name, m.category, m.price, m.cost_price
            ORDER BY total_sold DESC
            LIMIT ?
        ''', (limit,))
        
        items = cursor.fetchall()
        conn.close()
        
        result = []
        for item in items:
            profit_margin = ((item['total_profit'] / item['total_revenue']) * 100) if item['total_revenue'] > 0 else 0
            result.append({
                'name': item['name'],
                'category': item['category'],
                'total_sold': item['total_sold'],
                'total_revenue': round(item['total_revenue'], 2),
                'total_profit': round(item['total_profit'], 2),
                'profit_margin': round(profit_margin, 2)
            })
        
        return result
    
    def get_peak_hours(self):
        """Analyze peak business hours"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                strftime('%H', created_at) as hour,
                COUNT(*) as order_count,
                SUM(total_amount) as hourly_sales
            FROM orders 
            WHERE created_at >= date('now', '-30 days')
            GROUP BY strftime('%H', created_at)
            ORDER BY order_count DESC
        ''')
        
        hourly_data = cursor.fetchall()
        conn.close()
        
        # Format hours and identify peak periods
        peak_hours = []
        for row in hourly_data:
            hour = int(row['hour'])
            time_period = f"{hour:02d}:00 - {(hour+1):02d}:00"
            peak_hours.append({
                'time_period': time_period,
                'order_count': row['order_count'],
                'hourly_sales': round(row['hourly_sales'], 2)
            })
        
        return peak_hours[:5]  # Top 5 peak hours
    
    def get_profit_analysis(self):
        """Analyze profit margins and trends"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Overall profit analysis
        cursor.execute('''
            SELECT 
                SUM(oi.total_price) as total_revenue,
                SUM(m.cost_price * oi.quantity) as total_cost,
                SUM(oi.total_price - (m.cost_price * oi.quantity)) as total_profit
            FROM order_items oi
            JOIN menu_items m ON oi.menu_item_id = m.id
            JOIN orders o ON oi.order_id = o.id
            WHERE o.created_at >= date('now', '-30 days')
        ''')
        
        profit_data = cursor.fetchone()
        
        # Category-wise profit analysis
        cursor.execute('''
            SELECT 
                m.category,
                SUM(oi.total_price) as category_revenue,
                SUM(m.cost_price * oi.quantity) as category_cost,
                SUM(oi.total_price - (m.cost_price * oi.quantity)) as category_profit
            FROM order_items oi
            JOIN menu_items m ON oi.menu_item_id = m.id
            JOIN orders o ON oi.order_id = o.id
            WHERE o.created_at >= date('now', '-30 days')
            GROUP BY m.category
            ORDER BY category_profit DESC
        ''')
        
        category_profits = cursor.fetchall()
        conn.close()
        
        # Calculate overall profit margin
        total_revenue = profit_data['total_revenue'] or 0
        total_cost = profit_data['total_cost'] or 0
        total_profit = profit_data['total_profit'] or 0
        profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
        
        # Format category data
        category_analysis = []
        for cat in category_profits:
            cat_margin = (cat['category_profit'] / cat['category_revenue'] * 100) if cat['category_revenue'] > 0 else 0
            category_analysis.append({
                'category': cat['category'],
                'revenue': round(cat['category_revenue'], 2),
                'cost': round(cat['category_cost'], 2),
                'profit': round(cat['category_profit'], 2),
                'margin': round(cat_margin, 2)
            })
        
        return {
            'total_revenue': round(total_revenue, 2),
            'total_cost': round(total_cost, 2),
            'total_profit': round(total_profit, 2),
            'profit_margin': round(profit_margin, 2),
            'category_analysis': category_analysis
        }
    
    def get_customer_insights(self):
        """Analyze customer behavior and preferences"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Customer segmentation
        cursor.execute('''
            SELECT 
                CASE 
                    WHEN total_spent >= 5000 THEN 'VIP'
                    WHEN total_spent >= 2000 THEN 'Regular'
                    WHEN total_spent >= 500 THEN 'Occasional'
                    ELSE 'New'
                END as segment,
                COUNT(*) as customer_count,
                AVG(total_spent) as avg_spent,
                AVG(total_orders) as avg_orders
            FROM customer_analytics
            GROUP BY segment
            ORDER BY avg_spent DESC
        ''')
        
        segments = cursor.fetchall()
        
        # Top customers
        cursor.execute('''
            SELECT customer_phone, total_orders, total_spent, last_visit
            FROM customer_analytics
            ORDER BY total_spent DESC
            LIMIT 10
        ''')
        
        top_customers = cursor.fetchall()
        
        # Customer preferences (most ordered items)
        cursor.execute('''
            SELECT 
                m.name,
                COUNT(*) as order_frequency
            FROM order_items oi
            JOIN menu_items m ON oi.menu_item_id = m.id
            JOIN orders o ON oi.order_id = o.id
            WHERE o.customer_phone IS NOT NULL
            GROUP BY m.name
            ORDER BY order_frequency DESC
            LIMIT 5
        ''')
        
        popular_items = cursor.fetchall()
        
        conn.close()
        
        return {
            'customer_segments': [dict(seg) for seg in segments],
            'top_customers': [dict(cust) for cust in top_customers],
            'popular_items': [dict(item) for item in popular_items]
        }
    
    def get_inventory_alerts(self):
        """Get inventory alerts and recommendations"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Low stock alerts
        cursor.execute('''
            SELECT ingredient_name, current_stock, minimum_stock, unit
            FROM inventory
            WHERE current_stock <= minimum_stock
            ORDER BY (current_stock / minimum_stock)
        ''')
        
        low_stock = cursor.fetchall()
        
        # Ingredient usage prediction
        cursor.execute('''
            SELECT 
                i.ingredient_name,
                i.current_stock,
                i.minimum_stock,
                SUM(ri.quantity_required * oi.quantity) as usage_last_30_days
            FROM inventory i
            LEFT JOIN recipe_ingredients ri ON i.id = ri.ingredient_id
            LEFT JOIN order_items oi ON ri.menu_item_id = oi.menu_item_id
            LEFT JOIN orders o ON oi.order_id = o.id
            WHERE o.created_at >= date('now', '-30 days') OR o.created_at IS NULL
            GROUP BY i.id, i.ingredient_name, i.current_stock, i.minimum_stock
            ORDER BY usage_last_30_days DESC
        ''')
        
        usage_predictions = cursor.fetchall()
        conn.close()
        
        # Calculate days until stock out
        predictions = []
        for item in usage_predictions:
            daily_usage = (item['usage_last_30_days'] or 0) / 30
            days_remaining = (item['current_stock'] / daily_usage) if daily_usage > 0 else float('inf')
            
            predictions.append({
                'ingredient_name': item['ingredient_name'],
                'current_stock': item['current_stock'],
                'daily_usage': round(daily_usage, 2),
                'days_remaining': round(days_remaining, 1) if days_remaining != float('inf') else 'N/A'
            })
        
        return {
            'low_stock_alerts': [dict(item) for item in low_stock],
            'usage_predictions': predictions[:10]
        }
    
    def get_sales_data(self, period='daily'):
        """Get sales data for charts"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if period == 'daily':
            cursor.execute('''
                SELECT 
                    DATE(created_at) as period,
                    COUNT(*) as orders,
                    SUM(total_amount) as sales
                FROM orders 
                WHERE created_at >= date('now', '-30 days')
                GROUP BY DATE(created_at)
                ORDER BY period
            ''')
        elif period == 'weekly':
            cursor.execute('''
                SELECT 
                    strftime('%Y-W%W', created_at) as period,
                    COUNT(*) as orders,
                    SUM(total_amount) as sales
                FROM orders 
                WHERE created_at >= date('now', '-12 weeks')
                GROUP BY strftime('%Y-W%W', created_at)
                ORDER BY period
            ''')
        elif period == 'monthly':
            cursor.execute('''
                SELECT 
                    strftime('%Y-%m', created_at) as period,
                    COUNT(*) as orders,
                    SUM(total_amount) as sales
                FROM orders 
                WHERE created_at >= date('now', '-12 months')
                GROUP BY strftime('%Y-%m', created_at)
                ORDER BY period
            ''')
        
        data = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in data]