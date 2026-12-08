from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file, Response
from datetime import datetime, timedelta
import sqlite3
import json
import io
from utils.database import init_db, get_db_connection
from utils.analytics import BusinessAnalytics
from utils.billing import BillingSystem
from utils.inventory import InventoryManager
from utils.pdf_generator import PDFReportGenerator
from utils.staff_management import StaffManagement
from utils.customer_feedback import CustomerFeedbackManager
from utils.table_management import TableManagement

app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.secret_key = 'restaurant_billing_secret_key'

# Initialize components
analytics = BusinessAnalytics()
billing_system = BillingSystem()
inventory_manager = InventoryManager()
pdf_generator = PDFReportGenerator()
staff_manager = StaffManagement()
feedback_manager = CustomerFeedbackManager()
table_manager = TableManagement()

def get_menu_items():
    """Helper function to get menu items"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM menu_items')
    items = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return items

@app.route('/')
def index():
    """Main dashboard route"""
    return render_template('dashboard.html')

@app.route('/billing')
def billing():
    """Billing interface"""
    menu_items = get_menu_items()
    return render_template('billing.html', menu_items=menu_items)

@app.route('/api/generate_bill', methods=['POST'])
def generate_bill():
    """Generate bill API endpoint"""
    try:
        order_data = request.json
        bill = billing_system.generate_bill(order_data)
        return jsonify({'success': True, 'bill': bill})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/analytics')
def analytics_dashboard():
    """Analytics dashboard"""
    analytics_data = analytics.get_dashboard_data()
    return render_template('analytics.html', data=analytics_data)

@app.route('/api/sales_data')
def get_sales_data():
    """API endpoint for sales analytics"""
    period = request.args.get('period', 'daily')
    data = analytics.get_sales_data(period)
    return jsonify(data)

@app.route('/inventory')
def inventory():
    """Inventory management interface"""
    inventory_data = inventory_manager.get_inventory_status()
    return render_template('inventory.html', inventory=inventory_data)

@app.route('/api/low_stock_alerts')
def low_stock_alerts():
    """Get low stock alerts"""
    alerts = inventory_manager.get_low_stock_alerts()
    return jsonify(alerts)

@app.route('/api/inventory/add', methods=['POST'])
def add_inventory_item():
    """Add new inventory item"""
    try:
        data = request.json
        result = inventory_manager.add_inventory_item(data)
        return jsonify({'success': True, 'message': 'Item added successfully', 'id': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/inventory/forecast')
def generate_inventory_forecast():
    """Generate inventory forecast"""
    try:
        days_ahead = request.args.get('days', 7, type=int)
        forecast_data = inventory_manager.forecast_ingredient_requirements(days_ahead)
        
        return jsonify({
            'success': True,
            'data': forecast_data,
            'days_ahead': days_ahead
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/inventory/update_stock', methods=['POST'])
def update_inventory_stock():
    """Update inventory stock"""
    try:
        data = request.json
        inventory_manager.update_stock(data)
        return jsonify({'success': True, 'message': 'Stock updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/reports')
def reports():
    """Reports interface"""
    return render_template('reports.html')

# Staff Management Routes

@app.route('/staff')
def staff_management():
    """Staff management dashboard"""
    stats = staff_manager.get_dashboard_stats()
    return render_template('staff.html', stats=stats)

@app.route('/api/staff', methods=['GET'])
def get_staff():
    """Get all staff members"""
    try:
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        staff_list = staff_manager.get_all_staff(active_only)
        return jsonify({'success': True, 'data': staff_list})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff', methods=['POST'])
def add_staff():
    """Add new staff member"""
    try:
        staff_data = request.json
        staff_id = staff_manager.add_staff(staff_data)
        return jsonify({'success': True, 'staff_id': staff_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/<staff_id>', methods=['GET'])
def get_staff_details(staff_id):
    """Get staff member details"""
    try:
        staff = staff_manager.get_staff_by_id(staff_id)
        if staff:
            return jsonify({'success': True, 'data': staff})
        else:
            return jsonify({'success': False, 'error': 'Staff member not found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/<staff_id>', methods=['PUT'])
def update_staff(staff_id):
    """Update staff member"""
    try:
        update_data = request.json
        staff_manager.update_staff(staff_id, update_data)
        return jsonify({'success': True, 'message': 'Staff updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/<staff_id>/deactivate', methods=['POST'])
def deactivate_staff(staff_id):
    """Deactivate staff member"""
    try:
        staff_manager.deactivate_staff(staff_id)
        return jsonify({'success': True, 'message': 'Staff deactivated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/<staff_id>/activate', methods=['POST'])
def activate_staff(staff_id):
    """Activate staff member"""
    try:
        staff_manager.activate_staff(staff_id)
        return jsonify({'success': True, 'message': 'Staff activated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# Customer Feedback Routes

@app.route('/feedback')
def customer_feedback():
    """Customer feedback dashboard"""
    summary = feedback_manager.get_dashboard_summary()
    return render_template('feedback.html', summary=summary)

@app.route('/feedback/submit')
def feedback_form():
    """Customer feedback submission form"""
    categories = feedback_manager.get_feedback_categories()
    return render_template('feedback_form.html', categories=categories)

@app.route('/api/feedback', methods=['GET'])
def get_feedback():
    """Get all feedback with filters"""
    try:
        status = request.args.get('status')
        category_id = request.args.get('category_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = request.args.get('limit', type=int)
        
        feedback_list = feedback_manager.get_all_feedback(
            status=status, 
            category_id=category_id, 
            start_date=start_date, 
            end_date=end_date,
            limit=limit
        )
        return jsonify({'success': True, 'data': feedback_list})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """Submit new customer feedback"""
    try:
        feedback_data = request.json
        feedback_id = feedback_manager.submit_feedback(feedback_data)
        return jsonify({'success': True, 'feedback_id': feedback_id, 'message': 'Thank you for your feedback!'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# Table Management Routes

@app.route('/tables')
def table_management():
    """Table management dashboard"""
    stats = table_manager.get_table_statistics()
    return render_template('tables.html', stats=stats)

@app.route('/api/tables', methods=['GET'])
def get_tables():
    """Get all tables"""
    try:
        tables = table_manager.get_all_tables()
        return jsonify({'success': True, 'data': tables})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables', methods=['POST'])
def add_table():
    """Add new table"""
    try:
        table_data = request.json
        table_id = table_manager.add_table(table_data)
        return jsonify({'success': True, 'table_id': table_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/<table_id>', methods=['PUT'])
def update_table(table_id):
    """Update table information"""
    try:
        table_data = request.json
        table_manager.update_table(table_id, table_data)
        return jsonify({'success': True, 'message': 'Table updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/<table_id>/status', methods=['PUT'])
def update_table_status(table_id):
    """Update table status"""
    try:
        data = request.json
        new_status = data.get('status')
        table_manager.update_table_status(table_id, new_status)
        return jsonify({'success': True, 'message': 'Table status updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)