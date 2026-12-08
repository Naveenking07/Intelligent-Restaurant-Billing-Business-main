import sqlite3
from datetime import datetime, date, timedelta
import uuid
import hashlib
from .database import get_db_connection

class StaffManagement:
    def __init__(self):
        self.roles = {
            'Manager': ['all_access', 'staff_management', 'reports', 'billing', 'inventory'],
            'Cashier': ['billing', 'orders', 'customer_info'],
            'Waiter': ['orders', 'table_management', 'customer_service'],
            'Kitchen Staff': ['orders', 'inventory', 'food_preparation'],
            'Admin': ['all_access', 'system_settings', 'user_management']
        }
    
    def generate_staff_id(self):
        """Generate unique staff ID"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get the last staff ID number
        cursor.execute("SELECT staff_id FROM staff ORDER BY id DESC LIMIT 1")
        last_staff = cursor.fetchone()
        
        if last_staff:
            last_num = int(last_staff['staff_id'][3:])  # Extract number from STF001
            new_num = last_num + 1
        else:
            new_num = 1
        
        conn.close()
        return f"STF{new_num:03d}"
    
    def add_staff(self, staff_data):
        """Add new staff member"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Generate staff ID if not provided
            if 'staff_id' not in staff_data or not staff_data['staff_id']:
                staff_data['staff_id'] = self.generate_staff_id()
            
            # Validate role
            if staff_data['role'] not in self.roles:
                raise ValueError(f"Invalid role: {staff_data['role']}")
            
            cursor.execute('''
                INSERT INTO staff (
                    staff_id, name, role, phone, email, address, 
                    hire_date, salary, shift_preference
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                staff_data['staff_id'],
                staff_data['name'],
                staff_data['role'],
                staff_data['phone'],
                staff_data.get('email', ''),
                staff_data.get('address', ''),
                staff_data.get('hire_date', date.today().isoformat()),
                staff_data.get('salary', 0),
                staff_data.get('shift_preference', 'Morning Shift')
            ))
            
            conn.commit()
            staff_id = staff_data['staff_id']
            
            # Create initial performance record
            self.create_performance_record(staff_id, date.today())
            
            conn.close()
            return staff_id
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error adding staff: {str(e)}")
    
    def get_all_staff(self, active_only=True):
        """Get all staff members"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM staff"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY name"
        
        cursor.execute(query)
        staff_list = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return staff_list
    
    def get_staff_by_id(self, staff_id):
        """Get staff member by ID"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM staff WHERE staff_id = ?", (staff_id,))
        staff = cursor.fetchone()
        conn.close()
        
        return dict(staff) if staff else None
    
    def update_staff(self, staff_id, update_data):
        """Update staff information"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Build update query dynamically
            update_fields = []
            values = []
            
            allowed_fields = ['name', 'role', 'phone', 'email', 'address', 'salary', 'shift_preference', 'is_active']
            
            for field, value in update_data.items():
                if field in allowed_fields:
                    update_fields.append(f"{field} = ?")
                    values.append(value)
            
            if not update_fields:
                raise ValueError("No valid fields to update")
            
            # Add updated_at timestamp
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            values.append(staff_id)
            
            query = f"UPDATE staff SET {', '.join(update_fields)} WHERE staff_id = ?"
            cursor.execute(query, values)
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error updating staff: {str(e)}")
    
    def deactivate_staff(self, staff_id):
        """Deactivate staff member"""
        return self.update_staff(staff_id, {'is_active': 0})
    
    def activate_staff(self, staff_id):
        """Activate staff member"""
        return self.update_staff(staff_id, {'is_active': 1})
    
    def record_attendance(self, staff_id, clock_in=True, notes=""):
        """Record staff attendance (clock in/out)"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            today = date.today()
            now = datetime.now()
            
            if clock_in:
                # Check if already clocked in today
                cursor.execute('''
                    SELECT * FROM staff_attendance 
                    WHERE staff_id = ? AND date = ? AND clock_out_time IS NULL
                ''', (staff_id, today))
                
                if cursor.fetchone():
                    raise ValueError("Staff already clocked in today")
                
                # Record clock in
                cursor.execute('''
                    INSERT INTO staff_attendance (staff_id, date, clock_in_time, notes)
                    VALUES (?, ?, ?, ?)
                ''', (staff_id, today, now, notes))
                
            else:
                # Clock out - find today's attendance record
                cursor.execute('''
                    SELECT * FROM staff_attendance 
                    WHERE staff_id = ? AND date = ? AND clock_out_time IS NULL
                ''', (staff_id, today))
                
                attendance = cursor.fetchone()
                if not attendance:
                    # Auto clock-in if not found (user-friendly feature)
                    # Assume they clocked in at start of shift (9 AM)
                    morning_time = datetime.combine(today, datetime.min.time().replace(hour=9))
                    cursor.execute('''
                        INSERT INTO staff_attendance (staff_id, date, clock_in_time, notes)
                        VALUES (?, ?, ?, ?)
                    ''', (staff_id, today, morning_time, "Auto clock-in"))
                    conn.commit()
                    
                    # Now get the record
                    cursor.execute('''
                        SELECT * FROM staff_attendance 
                        WHERE staff_id = ? AND date = ? AND clock_out_time IS NULL
                    ''', (staff_id, today))
                    attendance = cursor.fetchone()
                
                # Calculate total hours
                clock_in_time = datetime.fromisoformat(attendance['clock_in_time'])
                total_hours = (now - clock_in_time).total_seconds() / 3600
                
                # Update with clock out time
                cursor.execute('''
                    UPDATE staff_attendance 
                    SET clock_out_time = ?, total_hours = ?, notes = ?
                    WHERE id = ?
                ''', (now, total_hours, notes if notes else attendance['notes'], attendance['id']))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error recording attendance: {str(e)}")
    
    def get_attendance_report(self, staff_id=None, start_date=None, end_date=None):
        """Get attendance report"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT sa.*, s.name, s.role 
            FROM staff_attendance sa
            JOIN staff s ON sa.staff_id = s.staff_id
            WHERE 1=1
        '''
        params = []
        
        if staff_id:
            query += " AND sa.staff_id = ?"
            params.append(staff_id)
        
        if start_date:
            query += " AND sa.date >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND sa.date <= ?"
            params.append(end_date)
        
        query += " ORDER BY sa.date DESC, s.name"
        
        cursor.execute(query, params)
        attendance = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return attendance
    
    def assign_task(self, staff_id, task_type, description, priority="medium", assigned_by="System"):
        """Assign task to staff member"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO staff_tasks (
                    staff_id, task_type, task_description, priority, assigned_by
                ) VALUES (?, ?, ?, ?, ?)
            ''', (staff_id, task_type, description, priority, assigned_by))
            
            conn.commit()
            task_id = cursor.lastrowid
            conn.close()
            
            return task_id
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error assigning task: {str(e)}")
    
    def complete_task(self, task_id, staff_id):
        """Mark task as completed"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE staff_tasks 
                SET status = 'completed', completed_at = CURRENT_TIMESTAMP
                WHERE id = ? AND staff_id = ?
            ''', (task_id, staff_id))
            
            if cursor.rowcount == 0:
                raise ValueError("Task not found or not assigned to this staff member")
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error completing task: {str(e)}")
    
    def get_staff_tasks(self, staff_id, status=None):
        """Get tasks for staff member"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM staff_tasks WHERE staff_id = ?"
        params = [staff_id]
        
        if status:
            query += " AND status = ?"
            params.append(status)
        
        query += " ORDER BY assigned_at DESC"
        
        cursor.execute(query, params)
        tasks = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return tasks
    
    def create_performance_record(self, staff_id, record_date):
        """Create daily performance record"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Check if record already exists
            cursor.execute('''
                SELECT id FROM staff_performance 
                WHERE staff_id = ? AND date = ?
            ''', (staff_id, record_date))
            
            if cursor.fetchone():
                return  # Record already exists
            
            cursor.execute('''
                INSERT INTO staff_performance (staff_id, date)
                VALUES (?, ?)
            ''', (staff_id, record_date))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            print(f"Error creating performance record: {str(e)}")
    
    def update_performance_metrics(self, staff_id, metrics):
        """Update performance metrics for staff"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            today = date.today()
            
            # Ensure performance record exists
            self.create_performance_record(staff_id, today)
            
            # Build update query
            update_fields = []
            values = []
            
            allowed_metrics = [
                'orders_handled', 'bills_generated', 'tables_served', 
                'customer_rating', 'service_time_avg', 'tasks_completed'
            ]
            
            for metric, value in metrics.items():
                if metric in allowed_metrics:
                    update_fields.append(f"{metric} = ?")
                    values.append(value)
            
            if update_fields:
                values.extend([staff_id, today])
                query = f'''
                    UPDATE staff_performance 
                    SET {', '.join(update_fields)}
                    WHERE staff_id = ? AND date = ?
                '''
                cursor.execute(query, values)
                
                # Calculate performance score
                self.calculate_performance_score(staff_id, today)
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error updating performance metrics: {str(e)}")
    
    def calculate_performance_score(self, staff_id, record_date):
        """Calculate performance score based on metrics"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM staff_performance 
                WHERE staff_id = ? AND date = ?
            ''', (staff_id, record_date))
            
            performance = cursor.fetchone()
            if not performance:
                return
            
            # Simple scoring algorithm (can be customized)
            score = 0
            
            # Orders handled (max 30 points)
            score += min(performance['orders_handled'] * 2, 30)
            
            # Bills generated (max 25 points)
            score += min(performance['bills_generated'] * 2.5, 25)
            
            # Customer rating (max 25 points)
            score += performance['customer_rating'] * 5
            
            # Service efficiency (max 20 points)
            if performance['service_time_avg'] > 0:
                # Lower service time = higher score
                efficiency_score = max(20 - performance['service_time_avg'], 0)
                score += min(efficiency_score, 20)
            
            # Update performance score
            cursor.execute('''
                UPDATE staff_performance 
                SET performance_score = ?
                WHERE staff_id = ? AND date = ?
            ''', (score, staff_id, record_date))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            print(f"Error calculating performance score: {str(e)}")
    
    def get_performance_report(self, staff_id=None, start_date=None, end_date=None):
        """Get performance report"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT sp.*, s.name, s.role 
            FROM staff_performance sp
            JOIN staff s ON sp.staff_id = s.staff_id
            WHERE 1=1
        '''
        params = []
        
        if staff_id:
            query += " AND sp.staff_id = ?"
            params.append(staff_id)
        
        if start_date:
            query += " AND sp.date >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND sp.date <= ?"
            params.append(end_date)
        
        query += " ORDER BY sp.date DESC, sp.performance_score DESC"
        
        cursor.execute(query, params)
        performance = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return performance
    
    def get_staff_by_role(self, role):
        """Get staff members by role"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM staff 
            WHERE role = ? AND is_active = 1
            ORDER BY name
        ''', (role,))
        
        staff_list = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return staff_list
    
    def get_available_staff(self, shift_date, shift_id):
        """Get available staff for a specific shift"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.* FROM staff s
            WHERE s.is_active = 1
            AND s.staff_id NOT IN (
                SELECT ss.staff_id FROM staff_schedule ss
                WHERE ss.scheduled_date = ? AND ss.shift_id = ?
            )
            ORDER BY s.name
        ''', (shift_date, shift_id))
        
        available_staff = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return available_staff
    
    def schedule_staff(self, staff_id, shift_id, scheduled_date, assigned_tables=None, assigned_counter=None):
        """Schedule staff for a shift"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO staff_schedule (
                    staff_id, shift_id, scheduled_date, assigned_tables, assigned_counter
                ) VALUES (?, ?, ?, ?, ?)
            ''', (staff_id, shift_id, scheduled_date, assigned_tables, assigned_counter))
            
            conn.commit()
            schedule_id = cursor.lastrowid
            conn.close()
            
            return schedule_id
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error scheduling staff: {str(e)}")
    
    def get_schedule(self, start_date=None, end_date=None, staff_id=None):
        """Get staff schedule"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT ss.*, s.name, s.role, sh.shift_name, sh.start_time, sh.end_time
            FROM staff_schedule ss
            JOIN staff s ON ss.staff_id = s.staff_id
            JOIN staff_shifts sh ON ss.shift_id = sh.id
            WHERE 1=1
        '''
        params = []
        
        if start_date:
            query += " AND ss.scheduled_date >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND ss.scheduled_date <= ?"
            params.append(end_date)
        
        if staff_id:
            query += " AND ss.staff_id = ?"
            params.append(staff_id)
        
        query += " ORDER BY ss.scheduled_date, sh.start_time, s.name"
        
        cursor.execute(query, params)
        schedule = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return schedule
    
    def get_shifts(self):
        """Get all available shifts"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM staff_shifts WHERE is_active = 1 ORDER BY start_time")
        shifts = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return shifts
    
    def get_dashboard_stats(self):
        """Get staff management dashboard statistics"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        # Total active staff
        cursor.execute("SELECT COUNT(*) as count FROM staff WHERE is_active = 1")
        stats['total_staff'] = cursor.fetchone()['count']
        
        # Staff by role
        cursor.execute('''
            SELECT role, COUNT(*) as count 
            FROM staff WHERE is_active = 1 
            GROUP BY role
        ''')
        stats['staff_by_role'] = {row['role']: row['count'] for row in cursor.fetchall()}
        
        # Today's attendance
        today = date.today()
        cursor.execute('''
            SELECT COUNT(*) as count 
            FROM staff_attendance 
            WHERE date = ? AND clock_in_time IS NOT NULL
        ''', (today,))
        stats['present_today'] = cursor.fetchone()['count']
        
        # Pending tasks
        cursor.execute("SELECT COUNT(*) as count FROM staff_tasks WHERE status = 'pending'")
        stats['pending_tasks'] = cursor.fetchone()['count']
        
        # Average performance score (last 7 days)
        week_ago = (date.today() - timedelta(days=7)).isoformat()
        cursor.execute('''
            SELECT AVG(performance_score) as avg_score 
            FROM staff_performance 
            WHERE date >= ?
        ''', (week_ago,))
        result = cursor.fetchone()
        stats['avg_performance'] = round(result['avg_score'] or 0, 2)
        
        conn.close()
        return stats