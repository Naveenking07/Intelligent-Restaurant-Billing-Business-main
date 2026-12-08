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
    """Landing page route"""
    return render_template('landing.html')

@app.route('/dashboard')
def dashboard():
    """Main dashboard route"""
    return render_template('dashboard.html')

@app.route('/test-charts')
def test_charts():
    """Test page for Chart.js"""
    return render_template('test_charts.html')

@app.route('/admin')
def admin():
    """Professional admin panel with complete analytics"""
    return render_template('admin_panel.html')

@app.route('/billing')
def billing():
    """Billing interface"""
    menu_items = get_menu_items()
    return render_template('billing.html', menu_items=menu_items)

@app.route('/billing-charts')
def billing_charts():
    """Billing with charts demo"""
    return render_template('billing_with_charts.html')

@app.route('/inventory-charts')
def inventory_charts():
    """Inventory with charts demo"""
    return render_template('inventory_with_charts.html')

@app.route('/charts-demo')
def charts_demo():
    """Charts demonstration page"""
    return render_template('charts_demo.html')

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

@app.route('/api/staff/<staff_id>/attendance', methods=['POST'])
def record_attendance(staff_id):
    """Record staff attendance"""
    try:
        data = request.json
        clock_in = data.get('clock_in', True)
        notes = data.get('notes', '')
        
        staff_manager.record_attendance(staff_id, clock_in, notes)
        action = 'Clock In' if clock_in else 'Clock Out'
        return jsonify({'success': True, 'message': f'{action} recorded successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/attendance')
def get_attendance():
    """Get attendance report"""
    try:
        staff_id = request.args.get('staff_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        attendance = staff_manager.get_attendance_report(staff_id, start_date, end_date)
        return jsonify({'success': True, 'data': attendance})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/<staff_id>/tasks', methods=['POST'])
def assign_task(staff_id):
    """Assign task to staff member"""
    try:
        data = request.json
        task_id = staff_manager.assign_task(
            staff_id,
            data['task_type'],
            data['description'],
            data.get('priority', 'medium'),
            data.get('assigned_by', 'System')
        )
        return jsonify({'success': True, 'task_id': task_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/<staff_id>/tasks')
def get_staff_tasks(staff_id):
    """Get tasks for staff member"""
    try:
        status = request.args.get('status')
        tasks = staff_manager.get_staff_tasks(staff_id, status)
        return jsonify({'success': True, 'data': tasks})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tasks/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    """Mark task as completed"""
    try:
        data = request.json
        staff_id = data['staff_id']
        staff_manager.complete_task(task_id, staff_id)
        return jsonify({'success': True, 'message': 'Task completed successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/<staff_id>/performance', methods=['POST'])
def update_performance(staff_id):
    """Update staff performance metrics"""
    try:
        metrics = request.json
        staff_manager.update_performance_metrics(staff_id, metrics)
        return jsonify({'success': True, 'message': 'Performance updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/performance')
def get_performance():
    """Get performance report"""
    try:
        staff_id = request.args.get('staff_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        performance = staff_manager.get_performance_report(staff_id, start_date, end_date)
        return jsonify({'success': True, 'data': performance})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/schedule', methods=['GET'])
def get_schedule():
    """Get staff schedule"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        staff_id = request.args.get('staff_id')
        
        schedule = staff_manager.get_schedule(start_date, end_date, staff_id)
        return jsonify({'success': True, 'data': schedule})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/schedule', methods=['POST'])
def create_schedule():
    """Create staff schedule"""
    try:
        data = request.json
        schedule_id = staff_manager.schedule_staff(
            data['staff_id'],
            data['shift_id'],
            data['scheduled_date'],
            data.get('assigned_tables'),
            data.get('assigned_counter')
        )
        return jsonify({'success': True, 'schedule_id': schedule_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/shifts')
def get_shifts():
    """Get all shifts"""
    try:
        shifts = staff_manager.get_shifts()
        return jsonify({'success': True, 'data': shifts})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/roles/<role>')
def get_staff_by_role(role):
    """Get staff members by role"""
    try:
        staff_list = staff_manager.get_staff_by_role(role)
        return jsonify({'success': True, 'data': staff_list})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/staff/available')
def get_available_staff():
    """Get available staff for scheduling"""
    try:
        shift_date = request.args.get('shift_date')
        shift_id = request.args.get('shift_id')
        
        if not shift_date or not shift_id:
            return jsonify({'success': False, 'error': 'shift_date and shift_id are required'})
        
        available_staff = staff_manager.get_available_staff(shift_date, int(shift_id))
        return jsonify({'success': True, 'data': available_staff})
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

@app.route('/api/feedback/<feedback_id>', methods=['GET'])
def get_feedback_details(feedback_id):
    """Get feedback details by ID"""
    try:
        feedback = feedback_manager.get_feedback_by_id(feedback_id)
        if feedback:
            return jsonify({'success': True, 'data': feedback})
        else:
            return jsonify({'success': False, 'error': 'Feedback not found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/feedback/<feedback_id>/respond', methods=['POST'])
def respond_to_feedback(feedback_id):
    """Respond to customer feedback"""
    try:
        data = request.json
        response_text = data.get('response_text', '')
        responded_by = data.get('responded_by', 'Management')
        is_public = data.get('is_public', False)
        
        if not response_text:
            return jsonify({'success': False, 'error': 'Response text is required'})
        
        feedback_manager.respond_to_feedback(feedback_id, response_text, responded_by, is_public)
        return jsonify({'success': True, 'message': 'Response sent successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/feedback/categories')
def get_feedback_categories():
    """Get all feedback categories"""
    try:
        categories = feedback_manager.get_feedback_categories()
        return jsonify({'success': True, 'data': categories})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/feedback/statistics')
def get_feedback_statistics():
    """Get feedback statistics"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        stats = feedback_manager.get_feedback_statistics(start_date, end_date)
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/feedback/trending-issues')
def get_trending_issues():
    """Get trending issues from feedback"""
    try:
        days = request.args.get('days', 7, type=int)
        issues = feedback_manager.get_trending_issues(days)
        return jsonify({'success': True, 'data': issues})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/feedback/staff-feedback')
def get_staff_feedback():
    """Get feedback related to staff"""
    try:
        staff_member = request.args.get('staff_member')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        staff_feedback = feedback_manager.get_staff_feedback(staff_member, start_date, end_date)
        return jsonify({'success': True, 'data': staff_feedback})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/feedback/trends')
def get_feedback_trends():
    """Get feedback trends over time"""
    try:
        days = request.args.get('days', 30, type=int)
        trends = feedback_manager.get_feedback_trends(days)
        return jsonify({'success': True, 'data': trends})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/feedback/export')
def export_feedback():
    """Export feedback data"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        format_type = request.args.get('format', 'json')
        
        exported_data = feedback_manager.export_feedback_data(start_date, end_date, format_type)
        
        if format_type == 'csv':
            response = app.response_class(
                exported_data,
                mimetype='text/csv',
                headers={'Content-Disposition': 'attachment; filename=feedback_export.csv'}
            )
            return response
        else:
            return jsonify({'success': True, 'data': exported_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/reports/sales')
def get_sales_report():
    """Get sales report data"""
    try:
        period = request.args.get('period', 'today')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Build date filter based on period
        date_filter = ""
        if period == 'today':
            date_filter = "WHERE DATE(o.created_at) = DATE('now')"
        elif period == 'week':
            date_filter = "WHERE o.created_at >= DATE('now', '-7 days')"
        elif period == 'month':
            date_filter = "WHERE o.created_at >= DATE('now', '-1 month')"
        elif period == 'quarter':
            date_filter = "WHERE o.created_at >= DATE('now', '-3 months')"
        elif period == 'year':
            date_filter = "WHERE o.created_at >= DATE('now', '-1 year')"
        elif period == 'custom' and start_date and end_date:
            date_filter = f"WHERE DATE(o.created_at) BETWEEN '{start_date}' AND '{end_date}'"
        
        # Get sales data
        cursor.execute(f'''
            SELECT 
                DATE(o.created_at) as date,
                o.order_number,
                COALESCE(o.customer_name, 'Walk-in Customer') as customer,
                COUNT(oi.id) as items,
                o.total_amount,
                o.payment_method,
                o.order_status
            FROM orders o
            LEFT JOIN order_items oi ON o.id = oi.order_id
            {date_filter}
            GROUP BY o.id
            ORDER BY o.created_at DESC
        ''')
        
        sales_data = [dict(row) for row in cursor.fetchall()]
        
        # Get summary statistics
        cursor.execute(f'''
            SELECT 
                COUNT(*) as total_orders,
                COALESCE(SUM(total_amount), 0) as total_revenue,
                COALESCE(AVG(total_amount), 0) as avg_order_value
            FROM orders o
            {date_filter}
        ''')
        
        summary = dict(cursor.fetchone())
        conn.close()
        
        return jsonify({
            'success': True,
            'data': sales_data,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/reports/inventory')
def get_inventory_report():
    """Get inventory report data"""
    try:
        inventory_data = inventory_manager.get_inventory_status()
        
        # Calculate summary
        total_value = sum(item['current_stock'] * item['cost_per_unit'] for item in inventory_data)
        low_stock_count = sum(1 for item in inventory_data if item['current_stock'] <= item['minimum_stock'])
        critical_count = sum(1 for item in inventory_data if item['current_stock'] <= item['minimum_stock'] * 0.5)
        
        summary = {
            'total_items': len(inventory_data),
            'total_value': total_value,
            'low_stock_count': low_stock_count,
            'critical_count': critical_count
        }
        
        return jsonify({
            'success': True,
            'data': inventory_data,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/reports/financial')
def get_financial_report():
    """Get financial report data"""
    try:
        period = request.args.get('period', 'month')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Build date filter
        date_filter = ""
        if period == 'today':
            date_filter = "WHERE DATE(o.created_at) = DATE('now')"
        elif period == 'week':
            date_filter = "WHERE o.created_at >= DATE('now', '-7 days')"
        elif period == 'month':
            date_filter = "WHERE o.created_at >= DATE('now', '-1 month')"
        elif period == 'quarter':
            date_filter = "WHERE o.created_at >= DATE('now', '-3 months')"
        elif period == 'year':
            date_filter = "WHERE o.created_at >= DATE('now', '-1 year')"
        
        # Get financial data by category
        cursor.execute(f'''
            SELECT 
                m.category,
                SUM(oi.total_price) as revenue,
                SUM(oi.quantity * m.cost_price) as cost,
                SUM(oi.total_price) - SUM(oi.quantity * m.cost_price) as profit,
                CASE 
                    WHEN SUM(oi.total_price) > 0 
                    THEN ((SUM(oi.total_price) - SUM(oi.quantity * m.cost_price)) / SUM(oi.total_price)) * 100
                    ELSE 0 
                END as margin_percent
            FROM order_items oi
            JOIN menu_items m ON oi.menu_item_id = m.id
            JOIN orders o ON oi.order_id = o.id
            {date_filter}
            GROUP BY m.category
            ORDER BY revenue DESC
        ''')
        
        financial_data = [dict(row) for row in cursor.fetchall()]
        
        # Calculate totals
        total_revenue = sum(item['revenue'] for item in financial_data)
        total_cost = sum(item['cost'] for item in financial_data)
        total_profit = total_revenue - total_cost
        overall_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
        
        summary = {
            'total_revenue': total_revenue,
            'total_cost': total_cost,
            'total_profit': total_profit,
            'overall_margin': overall_margin
        }
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': financial_data,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/reports/customers')
def get_customer_report():
    """Get customer analysis report"""
    try:
        period = request.args.get('period', 'month')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Build date filter
        date_filter = ""
        if period == 'today':
            date_filter = "WHERE DATE(o.created_at) = DATE('now')"
        elif period == 'week':
            date_filter = "WHERE o.created_at >= DATE('now', '-7 days')"
        elif period == 'month':
            date_filter = "WHERE o.created_at >= DATE('now', '-1 month')"
        elif period == 'quarter':
            date_filter = "WHERE o.created_at >= DATE('now', '-3 months')"
        elif period == 'year':
            date_filter = "WHERE o.created_at >= DATE('now', '-1 year')"
        
        # Get customer data
        cursor.execute(f'''
            SELECT 
                COALESCE(o.customer_name, 'Walk-in Customer') as customer_name,
                COALESCE(o.customer_phone, 'N/A') as customer_phone,
                COUNT(*) as total_orders,
                SUM(o.total_amount) as total_spent,
                AVG(o.total_amount) as avg_order_value,
                MAX(DATE(o.created_at)) as last_visit
            FROM orders o
            {date_filter}
            GROUP BY o.customer_name, o.customer_phone
            HAVING COUNT(*) > 0
            ORDER BY total_spent DESC
            LIMIT 50
        ''')
        
        customer_data = [dict(row) for row in cursor.fetchall()]
        
        # Calculate summary
        total_customers = len(customer_data)
        total_spent = sum(item['total_spent'] for item in customer_data)
        avg_customer_value = total_spent / total_customers if total_customers > 0 else 0
        
        summary = {
            'total_customers': total_customers,
            'total_spent': total_spent,
            'avg_customer_value': avg_customer_value
        }
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': customer_data,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/reports/chart_data')
def get_chart_data():
    """Get data for charts"""
    try:
        chart_type = request.args.get('type', 'sales')
        period = request.args.get('period', 'daily')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if chart_type == 'sales':
            if period == 'daily':
                cursor.execute('''
                    SELECT 
                        DATE(created_at) as date,
                        SUM(total_amount) as amount
                    FROM orders 
                    WHERE created_at >= DATE('now', '-7 days')
                    GROUP BY DATE(created_at)
                    ORDER BY date
                ''')
            elif period == 'weekly':
                cursor.execute('''
                    SELECT 
                        strftime('%Y-W%W', created_at) as week,
                        SUM(total_amount) as amount
                    FROM orders 
                    WHERE created_at >= DATE('now', '-4 weeks')
                    GROUP BY strftime('%Y-W%W', created_at)
                    ORDER BY week
                ''')
            elif period == 'monthly':
                cursor.execute('''
                    SELECT 
                        strftime('%Y-%m', created_at) as month,
                        SUM(total_amount) as amount
                    FROM orders 
                    WHERE created_at >= DATE('now', '-6 months')
                    GROUP BY strftime('%Y-%m', created_at)
                    ORDER BY month
                ''')
        
        elif chart_type == 'items':
            cursor.execute('''
                SELECT 
                    m.name,
                    SUM(oi.quantity) as quantity
                FROM order_items oi
                JOIN menu_items m ON oi.menu_item_id = m.id
                JOIN orders o ON oi.order_id = o.id
                WHERE o.created_at >= DATE('now', '-1 month')
                GROUP BY m.id, m.name
                ORDER BY quantity DESC
                LIMIT 5
            ''')
        
        chart_data = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({
            'success': True,
            'data': chart_data
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/reports/generate_pdf')
def generate_pdf_report():
    """Generate PDF report"""
    try:
        report_type = request.args.get('type', 'sales')
        period = request.args.get('period', 'today')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Fetch data based on report type
        if report_type == 'sales':
            # Get sales data
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Build date filter
            date_filter = ""
            if period == 'today':
                date_filter = "WHERE DATE(o.created_at) = DATE('now')"
            elif period == 'week':
                date_filter = "WHERE o.created_at >= DATE('now', '-7 days')"
            elif period == 'month':
                date_filter = "WHERE o.created_at >= DATE('now', '-1 month')"
            elif period == 'quarter':
                date_filter = "WHERE o.created_at >= DATE('now', '-3 months')"
            elif period == 'year':
                date_filter = "WHERE o.created_at >= DATE('now', '-1 year')"
            elif period == 'custom' and start_date and end_date:
                date_filter = f"WHERE DATE(o.created_at) BETWEEN '{start_date}' AND '{end_date}'"
            
            # Get sales data
            cursor.execute(f'''
                SELECT 
                    DATE(o.created_at) as date,
                    o.order_number,
                    COALESCE(o.customer_name, 'Walk-in Customer') as customer,
                    COUNT(oi.id) as items,
                    o.total_amount,
                    o.payment_method,
                    o.order_status
                FROM orders o
                LEFT JOIN order_items oi ON o.id = oi.order_id
                {date_filter}
                GROUP BY o.id
                ORDER BY o.created_at DESC
            ''')
            
            data = [dict(row) for row in cursor.fetchall()]
            
            # Get summary
            cursor.execute(f'''
                SELECT 
                    COUNT(*) as total_orders,
                    COALESCE(SUM(total_amount), 0) as total_revenue,
                    COALESCE(AVG(total_amount), 0) as avg_order_value
                FROM orders o
                {date_filter}
            ''')
            
            summary = dict(cursor.fetchone())
            conn.close()
            
            # Generate PDF
            buffer, filename = pdf_generator.generate_sales_report(data, summary, period)
            
        elif report_type == 'inventory':
            # Get inventory data
            data = inventory_manager.get_inventory_status()
            
            # Calculate summary
            total_value = sum(item['current_stock'] * item['cost_per_unit'] for item in data)
            low_stock_count = sum(1 for item in data if item['current_stock'] <= item['minimum_stock'])
            critical_count = sum(1 for item in data if item['current_stock'] <= item['minimum_stock'] * 0.5)
            
            summary = {
                'total_items': len(data),
                'total_value': total_value,
                'low_stock_count': low_stock_count,
                'critical_count': critical_count
            }
            
            # Generate PDF
            buffer, filename = pdf_generator.generate_inventory_report(data, summary)
            
        elif report_type == 'financial':
            # Get financial data
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Build date filter
            date_filter = ""
            if period == 'today':
                date_filter = "WHERE DATE(o.created_at) = DATE('now')"
            elif period == 'week':
                date_filter = "WHERE o.created_at >= DATE('now', '-7 days')"
            elif period == 'month':
                date_filter = "WHERE o.created_at >= DATE('now', '-1 month')"
            elif period == 'quarter':
                date_filter = "WHERE o.created_at >= DATE('now', '-3 months')"
            elif period == 'year':
                date_filter = "WHERE o.created_at >= DATE('now', '-1 year')"
            elif period == 'custom' and start_date and end_date:
                date_filter = f"WHERE DATE(o.created_at) BETWEEN '{start_date}' AND '{end_date}'"
            
            # Get financial data by category
            cursor.execute(f'''
                SELECT 
                    m.category,
                    SUM(oi.total_price) as revenue,
                    SUM(oi.quantity * m.cost_price) as cost,
                    SUM(oi.total_price) - SUM(oi.quantity * m.cost_price) as profit,
                    CASE 
                        WHEN SUM(oi.total_price) > 0 
                        THEN ((SUM(oi.total_price) - SUM(oi.quantity * m.cost_price)) / SUM(oi.total_price)) * 100
                        ELSE 0 
                    END as margin_percent
                FROM order_items oi
                JOIN menu_items m ON oi.menu_item_id = m.id
                JOIN orders o ON oi.order_id = o.id
                {date_filter}
                GROUP BY m.category
                ORDER BY revenue DESC
            ''')
            
            data = [dict(row) for row in cursor.fetchall()]
            
            # Calculate totals
            total_revenue = sum(item['revenue'] for item in data)
            total_cost = sum(item['cost'] for item in data)
            total_profit = total_revenue - total_cost
            overall_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
            
            summary = {
                'total_revenue': total_revenue,
                'total_cost': total_cost,
                'total_profit': total_profit,
                'overall_margin': overall_margin
            }
            
            conn.close()
            
            # Generate PDF
            buffer, filename = pdf_generator.generate_financial_report(data, summary, period)
            
        elif report_type == 'customers':
            # Get customer data
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Build date filter
            date_filter = ""
            if period == 'today':
                date_filter = "WHERE DATE(o.created_at) = DATE('now')"
            elif period == 'week':
                date_filter = "WHERE o.created_at >= DATE('now', '-7 days')"
            elif period == 'month':
                date_filter = "WHERE o.created_at >= DATE('now', '-1 month')"
            elif period == 'quarter':
                date_filter = "WHERE o.created_at >= DATE('now', '-3 months')"
            elif period == 'year':
                date_filter = "WHERE o.created_at >= DATE('now', '-1 year')"
            elif period == 'custom' and start_date and end_date:
                date_filter = f"WHERE DATE(o.created_at) BETWEEN '{start_date}' AND '{end_date}'"
            
            # Get customer data
            cursor.execute(f'''
                SELECT 
                    COALESCE(o.customer_name, 'Walk-in Customer') as customer_name,
                    COALESCE(o.customer_phone, 'N/A') as customer_phone,
                    COUNT(*) as total_orders,
                    SUM(o.total_amount) as total_spent,
                    AVG(o.total_amount) as avg_order_value,
                    MAX(DATE(o.created_at)) as last_visit
                FROM orders o
                {date_filter}
                GROUP BY o.customer_name, o.customer_phone
                HAVING COUNT(*) > 0
                ORDER BY total_spent DESC
                LIMIT 50
            ''')
            
            data = [dict(row) for row in cursor.fetchall()]
            
            # Calculate summary
            total_customers = len(data)
            total_spent = sum(item['total_spent'] for item in data)
            avg_customer_value = total_spent / total_customers if total_customers > 0 else 0
            
            summary = {
                'total_customers': total_customers,
                'total_spent': total_spent,
                'avg_customer_value': avg_customer_value
            }
            
            conn.close()
            
            # Generate PDF
            buffer, filename = pdf_generator.generate_customer_report(data, summary, period)
            
        elif report_type == 'tables':
            # Get table analytics data
            from utils.table_management import TableManagement
            table_manager = TableManagement()
            
            # Get table statistics
            stats = table_manager.get_table_statistics()
            
            # Get all tables data
            tables_data = table_manager.get_all_tables()
            
            # Generate PDF
            buffer, filename = pdf_generator.generate_table_analytics_report(stats, tables_data, period)
            
        else:
            return jsonify({'success': False, 'error': 'Invalid report type'})
        
        # Return PDF file
        return send_file(
            buffer,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
        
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
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        tables = table_manager.get_all_tables(active_only)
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

@app.route('/api/tables/<int:table_id>', methods=['GET'])
def get_table_details(table_id):
    """Get table details by ID"""
    try:
        table = table_manager.get_table_by_id(table_id)
        if table:
            return jsonify({'success': True, 'data': table})
        else:
            return jsonify({'success': False, 'error': 'Table not found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/<int:table_id>', methods=['PUT'])
def update_table(table_id):
    """Update table information"""
    try:
        update_data = request.json
        table_manager.update_table(table_id, update_data)
        return jsonify({'success': True, 'message': 'Table updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/<int:table_id>', methods=['DELETE'])
def delete_table(table_id):
    """Delete (deactivate) table"""
    try:
        table_manager.delete_table(table_id)
        return jsonify({'success': True, 'message': 'Table deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/number/<int:table_number>', methods=['GET'])
def get_table_by_number(table_number):
    """Get table details by table number"""
    try:
        table = table_manager.get_table_by_number(table_number)
        if table:
            return jsonify({'success': True, 'data': table})
        else:
            return jsonify({'success': False, 'error': 'Table not found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/<int:table_number>/status', methods=['PUT'])
def update_table_status(table_number):
    """Update table status"""
    try:
        data = request.json
        new_status = data.get('status')
        notes = data.get('notes')
        
        if not new_status:
            return jsonify({'success': False, 'error': 'Status is required'})
        
        table_manager.update_table_status(table_number, new_status, notes)
        return jsonify({'success': True, 'message': 'Table status updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/<int:table_number>/assign', methods=['POST'])
def assign_table_to_staff(table_number):
    """Assign table to staff member"""
    try:
        data = request.json
        staff_id = data.get('staff_id')
        shift_date = data.get('shift_date')
        
        if not staff_id:
            return jsonify({'success': False, 'error': 'Staff ID is required'})
        
        table_manager.assign_table_to_staff(table_number, staff_id, shift_date)
        return jsonify({'success': True, 'message': 'Table assigned successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/assignments')
def get_table_assignments():
    """Get table assignments"""
    try:
        assignment_date = request.args.get('assignment_date')
        staff_id = request.args.get('staff_id')
        
        assignments = table_manager.get_table_assignments(assignment_date, staff_id)
        return jsonify({'success': True, 'data': assignments})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/<int:table_number>/history')
def get_table_history(table_number):
    """Get table usage history"""
    try:
        days = request.args.get('days', 7, type=int)
        history = table_manager.get_table_history(table_number, days)
        return jsonify({'success': True, 'data': history})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/statistics')
def get_table_statistics():
    """Get table statistics"""
    try:
        stats = table_manager.get_table_statistics()
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# Table Reservations Routes

@app.route('/api/reservations', methods=['GET'])
def get_reservations():
    """Get table reservations"""
    try:
        date_filter = request.args.get('date')
        status = request.args.get('status')
        
        reservations = table_manager.get_reservations(date_filter, status)
        return jsonify({'success': True, 'data': reservations})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/reservations', methods=['POST'])
def create_reservation():
    """Create table reservation"""
    try:
        reservation_data = request.json
        reservation_id = table_manager.create_reservation(reservation_data)
        return jsonify({'success': True, 'reservation_id': reservation_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/reservations/<reservation_id>/status', methods=['PUT'])
def update_reservation_status(reservation_id):
    """Update reservation status"""
    try:
        data = request.json
        new_status = data.get('status')
        notes = data.get('notes')
        
        if not new_status:
            return jsonify({'success': False, 'error': 'Status is required'})
        
        table_manager.update_reservation_status(reservation_id, new_status, notes)
        return jsonify({'success': True, 'message': 'Reservation status updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/tables/available')
def get_available_tables():
    """Get available tables for reservation"""
    try:
        party_size = request.args.get('party_size', type=int)
        reservation_time = request.args.get('reservation_time')
        
        if not party_size or not reservation_time:
            return jsonify({'success': False, 'error': 'party_size and reservation_time are required'})
        
        table_id = table_manager.find_available_table(party_size, reservation_time)
        if table_id:
            table = table_manager.get_table_by_id(table_id)
            return jsonify({'success': True, 'data': table})
        else:
            return jsonify({'success': False, 'error': 'No available table found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/reports/export_csv')
def export_csv_report():
    """Export report as CSV"""
    try:
        from datetime import datetime
        report_type = request.args.get('type', 'tables')
        period = request.args.get('period', 'today')
        
        if report_type == 'tables':
            from utils.table_management import TableManagement
            import csv
            from io import StringIO
            
            table_manager = TableManagement()
            
            # Get table statistics and data
            stats = table_manager.get_table_statistics()
            tables_data = table_manager.get_all_tables()
            
            # Create CSV content
            output = StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow(['Table Analytics Report - ' + period.title()])
            writer.writerow(['Generated on:', datetime.now().strftime('%B %d, %Y at %I:%M %p')])
            writer.writerow([])  # Empty row
            
            # Write summary statistics
            writer.writerow(['Summary Statistics'])
            writer.writerow(['Metric', 'Value'])
            writer.writerow(['Total Tables', stats.get('total_tables', 0)])
            writer.writerow(['Total Capacity', f"{stats.get('total_capacity', 0)} seats"])
            writer.writerow(['Current Utilization', f"{stats.get('utilization_rate', 0):.1f}%"])
            writer.writerow(['Average Capacity', f"{stats.get('avg_capacity', 0):.1f} seats"])
            writer.writerow(['Today\'s Reservations', stats.get('today_reservations', 0)])
            writer.writerow(['Average Turnover', f"{stats.get('avg_turnover', 0):.1f} orders/table/day"])
            writer.writerow([])  # Empty row
            
            # Write status distribution
            if stats.get('status_distribution'):
                writer.writerow(['Status Distribution'])
                writer.writerow(['Status', 'Count', 'Percentage'])
                total_tables = stats.get('total_tables', 1)
                for status, count in stats.get('status_distribution', {}).items():
                    percentage = (count / total_tables) * 100 if total_tables > 0 else 0
                    writer.writerow([
                        status.replace('_', ' ').title(),
                        count,
                        f"{percentage:.1f}%"
                    ])
                writer.writerow([])  # Empty row
            
            # Write detailed table information
            if tables_data:
                writer.writerow(['Detailed Table Information'])
                writer.writerow(['Table Number', 'Type', 'Capacity', 'Status', 'Location', 'Special Features', 'Notes'])
                
                for table in tables_data:
                    features = ', '.join(table.get('special_features', [])) if table.get('special_features') else 'None'
                    writer.writerow([
                        table.get('table_number', ''),
                        table.get('table_type', '').replace('_', ' ').title(),
                        f"{table.get('capacity', 0)} seats",
                        table.get('status', '').replace('_', ' ').title(),
                        table.get('location', 'N/A'),
                        features,
                        table.get('notes', '')
                    ])
            
            # Create response
            output.seek(0)
            filename = f"table_analytics_{period}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename={filename}'}
            )
        
        else:
            return jsonify({'success': False, 'error': 'Invalid report type for CSV export'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/test/table_analytics')
def test_table_analytics():
    """Test route to verify table analytics functionality"""
    try:
        from utils.table_management import TableManagement
        table_manager = TableManagement()
        
        # Test getting statistics
        stats = table_manager.get_table_statistics()
        tables_data = table_manager.get_all_tables()
        
        return jsonify({
            'success': True,
            'stats': stats,
            'tables_count': len(tables_data),
            'message': 'Table analytics data retrieved successfully'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Error testing table analytics'
        })

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)