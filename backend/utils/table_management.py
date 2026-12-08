import sqlite3
from datetime import datetime, date, timedelta
import json
from .database import get_db_connection

class TableManagement:
    def __init__(self):
        self.table_statuses = ['available', 'occupied', 'reserved', 'cleaning', 'out_of_order']
        self.table_types = ['regular', 'vip', 'outdoor', 'private_dining', 'bar']
        
    def add_table(self, table_data):
        """Add a new table to the restaurant"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Validate required fields
            required_fields = ['table_number', 'capacity', 'table_type']
            for field in required_fields:
                if field not in table_data or not table_data[field]:
                    raise ValueError(f"Missing required field: {field}")
            
            # Check if table number already exists
            cursor.execute("SELECT id FROM restaurant_tables WHERE table_number = ?", 
                         (table_data['table_number'],))
            if cursor.fetchone():
                raise ValueError(f"Table {table_data['table_number']} already exists")
            
            cursor.execute('''
                INSERT INTO restaurant_tables (
                    table_number, capacity, table_type, location, status,
                    is_active, special_features, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                table_data['table_number'],
                table_data['capacity'],
                table_data['table_type'],
                table_data.get('location', ''),
                table_data.get('status', 'available'),
                table_data.get('is_active', True),
                json.dumps(table_data.get('special_features', [])),
                table_data.get('notes', '')
            ))
            
            table_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return table_id
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error adding table: {str(e)}")
    
    def get_all_tables(self, active_only=True, include_status_info=True):
        """Get all tables with optional status information"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT rt.*, 
                   CASE WHEN rt.status = 'occupied' THEN o.customer_name ELSE NULL END as current_customer,
                   CASE WHEN rt.status = 'occupied' THEN o.order_number ELSE NULL END as current_order,
                   CASE WHEN rt.status = 'occupied' THEN o.created_at ELSE NULL END as occupied_since,
                   CASE WHEN rt.status = 'reserved' THEN r.customer_name ELSE NULL END as reserved_for,
                   CASE WHEN rt.status = 'reserved' THEN r.reservation_time ELSE NULL END as reservation_time
            FROM restaurant_tables rt
            LEFT JOIN orders o ON rt.table_number = o.table_number AND o.order_status = 'active'
            LEFT JOIN table_reservations r ON rt.id = r.table_id AND r.status = 'confirmed' 
                AND DATE(r.reservation_time) = DATE('now')
        '''
        
        if active_only:
            query += " WHERE rt.is_active = 1"
        
        query += " ORDER BY rt.table_number"
        
        cursor.execute(query)
        tables = []
        
        for row in cursor.fetchall():
            table = dict(row)
            if table['special_features']:
                try:
                    table['special_features'] = json.loads(table['special_features'])
                except:
                    table['special_features'] = []
            else:
                table['special_features'] = []
            tables.append(table)
        
        conn.close()
        return tables
    
    def get_table_by_id(self, table_id):
        """Get table details by ID"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT rt.*, 
                   CASE WHEN rt.status = 'occupied' THEN o.customer_name ELSE NULL END as current_customer,
                   CASE WHEN rt.status = 'occupied' THEN o.order_number ELSE NULL END as current_order,
                   CASE WHEN rt.status = 'occupied' THEN o.created_at ELSE NULL END as occupied_since
            FROM restaurant_tables rt
            LEFT JOIN orders o ON rt.table_number = o.table_number AND o.order_status = 'active'
            WHERE rt.id = ?
        ''', (table_id,))
        
        table = cursor.fetchone()
        conn.close()
        
        if table:
            table = dict(table)
            if table['special_features']:
                try:
                    table['special_features'] = json.loads(table['special_features'])
                except:
                    table['special_features'] = []
            else:
                table['special_features'] = []
        
        return table
    
    def get_table_by_number(self, table_number):
        """Get table details by table number"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT rt.*, 
                   CASE WHEN rt.status = 'occupied' THEN o.customer_name ELSE NULL END as current_customer,
                   CASE WHEN rt.status = 'occupied' THEN o.order_number ELSE NULL END as current_order,
                   CASE WHEN rt.status = 'occupied' THEN o.created_at ELSE NULL END as occupied_since
            FROM restaurant_tables rt
            LEFT JOIN orders o ON rt.table_number = o.table_number AND o.order_status = 'active'
            WHERE rt.table_number = ?
        ''', (table_number,))
        
        table = cursor.fetchone()
        conn.close()
        
        if table:
            table = dict(table)
            if table['special_features']:
                try:
                    table['special_features'] = json.loads(table['special_features'])
                except:
                    table['special_features'] = []
            else:
                table['special_features'] = []
        
        return table
    
    def update_table(self, table_id, update_data):
        """Update table information"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Check if table exists
            cursor.execute("SELECT id FROM restaurant_tables WHERE id = ?", (table_id,))
            if not cursor.fetchone():
                raise ValueError("Table not found")
            
            # Build update query dynamically
            allowed_fields = ['table_number', 'capacity', 'table_type', 'location', 
                            'status', 'is_active', 'special_features', 'notes']
            
            update_fields = []
            values = []
            
            for field, value in update_data.items():
                if field in allowed_fields:
                    if field == 'special_features' and isinstance(value, list):
                        value = json.dumps(value)
                    update_fields.append(f"{field} = ?")
                    values.append(value)
            
            if not update_fields:
                raise ValueError("No valid fields to update")
            
            # Add updated_at timestamp
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            values.append(table_id)
            
            query = f"UPDATE restaurant_tables SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, values)
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error updating table: {str(e)}")
    
    def update_table_status(self, table_number, new_status, notes=None):
        """Update table status"""
        try:
            if new_status not in self.table_statuses:
                raise ValueError(f"Invalid status. Must be one of: {', '.join(self.table_statuses)}")
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Check if table exists
            cursor.execute("SELECT id FROM restaurant_tables WHERE table_number = ?", (table_number,))
            table = cursor.fetchone()
            if not table:
                raise ValueError(f"Table {table_number} not found")
            
            # Update status
            cursor.execute('''
                UPDATE restaurant_tables 
                SET status = ?, notes = COALESCE(?, notes), updated_at = CURRENT_TIMESTAMP
                WHERE table_number = ?
            ''', (new_status, notes, table_number))
            
            # Log status change
            cursor.execute('''
                INSERT INTO table_status_log (
                    table_id, old_status, new_status, changed_by, notes
                ) VALUES (?, 
                    (SELECT status FROM restaurant_tables WHERE id = ? AND table_number != ?), 
                    ?, 'System', ?)
            ''', (table['id'], table['id'], table_number, new_status, notes))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error updating table status: {str(e)}")
    
    def assign_table_to_staff(self, table_number, staff_id, shift_date=None):
        """Assign table to staff member"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            if not shift_date:
                shift_date = date.today().isoformat()
            
            # Check if table exists
            cursor.execute("SELECT id FROM restaurant_tables WHERE table_number = ?", (table_number,))
            table = cursor.fetchone()
            if not table:
                raise ValueError(f"Table {table_number} not found")
            
            # Check if staff exists
            cursor.execute("SELECT staff_id FROM staff WHERE staff_id = ?", (staff_id,))
            if not cursor.fetchone():
                raise ValueError(f"Staff member {staff_id} not found")
            
            # Remove existing assignment for this table and date
            cursor.execute('''
                DELETE FROM table_assignments 
                WHERE table_id = ? AND assignment_date = ?
            ''', (table['id'], shift_date))
            
            # Create new assignment
            cursor.execute('''
                INSERT INTO table_assignments (
                    table_id, staff_id, assignment_date, assigned_by
                ) VALUES (?, ?, ?, ?)
            ''', (table['id'], staff_id, shift_date, 'System'))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error assigning table to staff: {str(e)}")
    
    def get_table_assignments(self, assignment_date=None, staff_id=None):
        """Get table assignments for a specific date or staff member"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT ta.*, rt.table_number, rt.capacity, rt.table_type, rt.location,
                   s.name as staff_name, s.role as staff_role
            FROM table_assignments ta
            JOIN restaurant_tables rt ON ta.table_id = rt.id
            JOIN staff s ON ta.staff_id = s.staff_id
            WHERE 1=1
        '''
        params = []
        
        if assignment_date:
            query += " AND ta.assignment_date = ?"
            params.append(assignment_date)
        else:
            query += " AND ta.assignment_date = DATE('now')"
        
        if staff_id:
            query += " AND ta.staff_id = ?"
            params.append(staff_id)
        
        query += " ORDER BY rt.table_number"
        
        cursor.execute(query, params)
        assignments = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return assignments
    
    def create_reservation(self, reservation_data):
        """Create a table reservation"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Validate required fields
            required_fields = ['customer_name', 'customer_phone', 'reservation_time', 'party_size']
            for field in required_fields:
                if field not in reservation_data or not reservation_data[field]:
                    raise ValueError(f"Missing required field: {field}")
            
            # Find available table for the party size and time
            table_id = reservation_data.get('table_id')
            if not table_id:
                table_id = self.find_available_table(
                    reservation_data['party_size'], 
                    reservation_data['reservation_time']
                )
                if not table_id:
                    raise ValueError("No available table found for the requested time and party size")
            
            # Generate reservation ID
            reservation_id = self.generate_reservation_id()
            
            cursor.execute('''
                INSERT INTO table_reservations (
                    reservation_id, table_id, customer_name, customer_phone, customer_email,
                    reservation_time, party_size, special_requests, status, created_by
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                reservation_id,
                table_id,
                reservation_data['customer_name'],
                reservation_data['customer_phone'],
                reservation_data.get('customer_email', ''),
                reservation_data['reservation_time'],
                reservation_data['party_size'],
                reservation_data.get('special_requests', ''),
                'confirmed',
                reservation_data.get('created_by', 'System')
            ))
            
            # Update table status to reserved if reservation is within next 2 hours
            reservation_time = datetime.fromisoformat(reservation_data['reservation_time'])
            if reservation_time <= datetime.now() + timedelta(hours=2):
                cursor.execute('''
                    UPDATE restaurant_tables 
                    SET status = 'reserved' 
                    WHERE id = ?
                ''', (table_id,))
            
            conn.commit()
            conn.close()
            
            return reservation_id
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error creating reservation: {str(e)}")
    
    def find_available_table(self, party_size, reservation_time):
        """Find an available table for the given party size and time"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Look for tables with capacity >= party_size that are not reserved at that time
        cursor.execute('''
            SELECT rt.id
            FROM restaurant_tables rt
            WHERE rt.capacity >= ? 
            AND rt.is_active = 1
            AND rt.status IN ('available', 'cleaning')
            AND rt.id NOT IN (
                SELECT tr.table_id 
                FROM table_reservations tr 
                WHERE tr.status = 'confirmed'
                AND datetime(tr.reservation_time) BETWEEN 
                    datetime(?, '-2 hours') AND datetime(?, '+2 hours')
            )
            ORDER BY rt.capacity ASC
            LIMIT 1
        ''', (party_size, reservation_time, reservation_time))
        
        result = cursor.fetchone()
        conn.close()
        
        return result['id'] if result else None
    
    def generate_reservation_id(self):
        """Generate unique reservation ID"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get the last reservation ID number
        cursor.execute("SELECT reservation_id FROM table_reservations ORDER BY id DESC LIMIT 1")
        last_reservation = cursor.fetchone()
        
        if last_reservation:
            last_num = int(last_reservation['reservation_id'][3:])  # Extract number from RES001
            new_num = last_num + 1
        else:
            new_num = 1
        
        conn.close()
        return f"RES{new_num:03d}"
    
    def get_reservations(self, date_filter=None, status=None):
        """Get reservations with optional filters"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT tr.*, rt.table_number, rt.capacity, rt.table_type, rt.location
            FROM table_reservations tr
            JOIN restaurant_tables rt ON tr.table_id = rt.id
            WHERE 1=1
        '''
        params = []
        
        if date_filter:
            query += " AND DATE(tr.reservation_time) = ?"
            params.append(date_filter)
        
        if status:
            query += " AND tr.status = ?"
            params.append(status)
        
        query += " ORDER BY tr.reservation_time"
        
        cursor.execute(query, params)
        reservations = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return reservations
    
    def update_reservation_status(self, reservation_id, new_status, notes=None):
        """Update reservation status"""
        try:
            valid_statuses = ['confirmed', 'cancelled', 'completed', 'no_show']
            if new_status not in valid_statuses:
                raise ValueError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Get reservation details
            cursor.execute('''
                SELECT tr.*, rt.table_number 
                FROM table_reservations tr
                JOIN restaurant_tables rt ON tr.table_id = rt.id
                WHERE tr.reservation_id = ?
            ''', (reservation_id,))
            
            reservation = cursor.fetchone()
            if not reservation:
                raise ValueError("Reservation not found")
            
            # Update reservation status
            cursor.execute('''
                UPDATE table_reservations 
                SET status = ?, notes = COALESCE(?, notes), updated_at = CURRENT_TIMESTAMP
                WHERE reservation_id = ?
            ''', (new_status, notes, reservation_id))
            
            # Update table status based on reservation status
            if new_status in ['cancelled', 'completed', 'no_show']:
                cursor.execute('''
                    UPDATE restaurant_tables 
                    SET status = 'available' 
                    WHERE id = ? AND status = 'reserved'
                ''', (reservation['table_id'],))
            elif new_status == 'confirmed':
                # Check if reservation is within next 2 hours
                reservation_time = datetime.fromisoformat(reservation['reservation_time'])
                if reservation_time <= datetime.now() + timedelta(hours=2):
                    cursor.execute('''
                        UPDATE restaurant_tables 
                        SET status = 'reserved' 
                        WHERE id = ?
                    ''', (reservation['table_id'],))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error updating reservation status: {str(e)}")
    
    def get_table_statistics(self):
        """Get table utilization and statistics"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        # Total tables by status
        cursor.execute('''
            SELECT status, COUNT(*) as count
            FROM restaurant_tables
            WHERE is_active = 1
            GROUP BY status
        ''')
        
        status_counts = {row['status']: row['count'] for row in cursor.fetchall()}
        stats['status_distribution'] = status_counts
        
        # Total capacity
        cursor.execute('''
            SELECT 
                COUNT(*) as total_tables,
                SUM(capacity) as total_capacity,
                AVG(capacity) as avg_capacity
            FROM restaurant_tables
            WHERE is_active = 1
        ''')
        
        capacity_stats = dict(cursor.fetchone())
        stats.update(capacity_stats)
        
        # Today's reservations
        cursor.execute('''
            SELECT COUNT(*) as today_reservations
            FROM table_reservations
            WHERE DATE(reservation_time) = DATE('now')
            AND status = 'confirmed'
        ''')
        
        stats['today_reservations'] = cursor.fetchone()['today_reservations']
        
        # Utilization rate (occupied + reserved / total)
        total_tables = stats.get('total_tables', 0)
        occupied = status_counts.get('occupied', 0)
        reserved = status_counts.get('reserved', 0)
        
        if total_tables > 0:
            stats['utilization_rate'] = round(((occupied + reserved) / total_tables) * 100, 2)
        else:
            stats['utilization_rate'] = 0
        
        # Table turnover (orders per table today)
        cursor.execute('''
            SELECT 
                AVG(orders_per_table) as avg_turnover
            FROM (
                SELECT table_number, COUNT(*) as orders_per_table
                FROM orders
                WHERE DATE(created_at) = DATE('now')
                AND table_number IS NOT NULL
                GROUP BY table_number
            )
        ''')
        
        turnover_result = cursor.fetchone()
        stats['avg_turnover'] = round(turnover_result['avg_turnover'] or 0, 2)
        
        conn.close()
        return stats
    
    def get_table_history(self, table_number, days=7):
        """Get table usage history"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get orders for this table
        cursor.execute('''
            SELECT 
                order_number,
                customer_name,
                created_at,
                total_amount,
                order_status
            FROM orders
            WHERE table_number = ?
            AND created_at >= datetime('now', '-{} days')
            ORDER BY created_at DESC
        '''.format(days), (table_number,))
        
        orders = [dict(row) for row in cursor.fetchall()]
        
        # Get reservations for this table
        cursor.execute('''
            SELECT tr.*, rt.table_number
            FROM table_reservations tr
            JOIN restaurant_tables rt ON tr.table_id = rt.id
            WHERE rt.table_number = ?
            AND tr.reservation_time >= datetime('now', '-{} days')
            ORDER BY tr.reservation_time DESC
        '''.format(days), (table_number,))
        
        reservations = [dict(row) for row in cursor.fetchall()]
        
        # Get status changes
        cursor.execute('''
            SELECT tsl.*, rt.table_number
            FROM table_status_log tsl
            JOIN restaurant_tables rt ON tsl.table_id = rt.id
            WHERE rt.table_number = ?
            AND tsl.changed_at >= datetime('now', '-{} days')
            ORDER BY tsl.changed_at DESC
        '''.format(days), (table_number,))
        
        status_changes = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'orders': orders,
            'reservations': reservations,
            'status_changes': status_changes
        }
    
    def delete_table(self, table_id):
        """Soft delete a table (mark as inactive)"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Check if table exists
            cursor.execute("SELECT id, status FROM restaurant_tables WHERE id = ?", (table_id,))
            table = cursor.fetchone()
            if not table:
                raise ValueError("Table not found")
            
            # Check if table is currently occupied or reserved
            if table['status'] in ['occupied', 'reserved']:
                raise ValueError("Cannot delete table that is currently occupied or reserved")
            
            # Mark as inactive instead of deleting
            cursor.execute('''
                UPDATE restaurant_tables 
                SET is_active = 0, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (table_id,))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error deleting table: {str(e)}")