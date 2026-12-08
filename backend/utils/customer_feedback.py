import sqlite3
from datetime import datetime, date, timedelta
import uuid
import json
from .database import get_db_connection

class CustomerFeedbackManager:
    def __init__(self):
        self.rating_labels = {
            1: 'Very Poor',
            2: 'Poor', 
            3: 'Average',
            4: 'Good',
            5: 'Excellent'
        }
        
        self.visit_frequency_options = [
            'first_time', 'rarely', 'monthly', 'weekly', 'daily'
        ]
    
    def generate_feedback_id(self):
        """Generate unique feedback ID"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get the last feedback ID number
        cursor.execute("SELECT feedback_id FROM customer_feedback ORDER BY id DESC LIMIT 1")
        last_feedback = cursor.fetchone()
        
        if last_feedback:
            last_num = int(last_feedback['feedback_id'][2:])  # Extract number from FB001
            new_num = last_num + 1
        else:
            new_num = 1
        
        conn.close()
        return f"FB{new_num:03d}"
    
    def submit_feedback(self, feedback_data):
        """Submit new customer feedback"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Generate feedback ID if not provided
            if 'feedback_id' not in feedback_data or not feedback_data['feedback_id']:
                feedback_data['feedback_id'] = self.generate_feedback_id()
            
            # Validate ratings
            required_ratings = ['overall_rating']
            for rating in required_ratings:
                if rating not in feedback_data or not (1 <= feedback_data[rating] <= 5):
                    raise ValueError(f"Invalid {rating}. Must be between 1 and 5.")
            
            cursor.execute('''
                INSERT INTO customer_feedback (
                    feedback_id, order_id, customer_name, customer_phone, customer_email,
                    visit_date, overall_rating, food_rating, service_rating, ambiance_rating,
                    value_rating, category_id, feedback_text, suggestions, would_recommend,
                    visit_frequency, staff_member, table_number, is_anonymous
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                feedback_data['feedback_id'],
                feedback_data.get('order_id'),
                feedback_data.get('customer_name', ''),
                feedback_data.get('customer_phone', ''),
                feedback_data.get('customer_email', ''),
                feedback_data.get('visit_date', date.today().isoformat()),
                feedback_data['overall_rating'],
                feedback_data.get('food_rating'),
                feedback_data.get('service_rating'),
                feedback_data.get('ambiance_rating'),
                feedback_data.get('value_rating'),
                feedback_data.get('category_id'),
                feedback_data.get('feedback_text', ''),
                feedback_data.get('suggestions', ''),
                feedback_data.get('would_recommend'),
                feedback_data.get('visit_frequency', 'first_time'),
                feedback_data.get('staff_member', ''),
                feedback_data.get('table_number'),
                feedback_data.get('is_anonymous', False)
            ))
            
            conn.commit()
            feedback_id = feedback_data['feedback_id']
            
            # Update analytics
            self.update_daily_analytics(date.today())
            
            conn.close()
            return feedback_id
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error submitting feedback: {str(e)}")
    
    def get_all_feedback(self, status=None, category_id=None, start_date=None, end_date=None, limit=None):
        """Get all customer feedback with filters"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT cf.*, fc.category_name, fc.icon
            FROM customer_feedback cf
            LEFT JOIN feedback_categories fc ON cf.category_id = fc.id
            WHERE 1=1
        '''
        params = []
        
        if status:
            query += " AND cf.status = ?"
            params.append(status)
        
        if category_id:
            query += " AND cf.category_id = ?"
            params.append(category_id)
        
        if start_date:
            query += " AND cf.visit_date >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND cf.visit_date <= ?"
            params.append(end_date)
        
        query += " ORDER BY cf.created_at DESC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        cursor.execute(query, params)
        feedback_list = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return feedback_list
    
    def get_feedback_by_id(self, feedback_id):
        """Get feedback by ID"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT cf.*, fc.category_name, fc.icon
            FROM customer_feedback cf
            LEFT JOIN feedback_categories fc ON cf.category_id = fc.id
            WHERE cf.feedback_id = ?
        ''', (feedback_id,))
        
        feedback = cursor.fetchone()
        conn.close()
        
        return dict(feedback) if feedback else None
    
    def respond_to_feedback(self, feedback_id, response_text, responded_by, is_public=False):
        """Respond to customer feedback"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Add response
            cursor.execute('''
                INSERT INTO feedback_responses (
                    feedback_id, response_text, responded_by, is_public
                ) VALUES (?, ?, ?, ?)
            ''', (feedback_id, response_text, responded_by, is_public))
            
            # Update feedback status
            cursor.execute('''
                UPDATE customer_feedback 
                SET status = 'responded', response_text = ?, responded_by = ?, responded_at = CURRENT_TIMESTAMP
                WHERE feedback_id = ?
            ''', (response_text, responded_by, feedback_id))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            raise Exception(f"Error responding to feedback: {str(e)}")
    
    def get_feedback_categories(self, active_only=True):
        """Get all feedback categories"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM feedback_categories"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY category_name"
        
        cursor.execute(query)
        categories = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return categories
    
    def get_feedback_statistics(self, start_date=None, end_date=None):
        """Get feedback statistics"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Base query conditions
        date_condition = ""
        params = []
        
        if start_date:
            date_condition += " AND visit_date >= ?"
            params.append(start_date)
        
        if end_date:
            date_condition += " AND visit_date <= ?"
            params.append(end_date)
        
        stats = {}
        
        # Total feedback count
        cursor.execute(f"SELECT COUNT(*) as count FROM customer_feedback WHERE 1=1{date_condition}", params)
        stats['total_feedback'] = cursor.fetchone()['count']
        
        # Average ratings
        cursor.execute(f'''
            SELECT 
                AVG(overall_rating) as avg_overall,
                AVG(food_rating) as avg_food,
                AVG(service_rating) as avg_service,
                AVG(ambiance_rating) as avg_ambiance,
                AVG(value_rating) as avg_value
            FROM customer_feedback 
            WHERE overall_rating IS NOT NULL{date_condition}
        ''', params)
        
        avg_ratings = cursor.fetchone()
        stats['average_ratings'] = {
            'overall': round(avg_ratings['avg_overall'] or 0, 2),
            'food': round(avg_ratings['avg_food'] or 0, 2),
            'service': round(avg_ratings['avg_service'] or 0, 2),
            'ambiance': round(avg_ratings['avg_ambiance'] or 0, 2),
            'value': round(avg_ratings['avg_value'] or 0, 2)
        }
        
        # Rating distribution
        cursor.execute(f'''
            SELECT overall_rating, COUNT(*) as count
            FROM customer_feedback 
            WHERE overall_rating IS NOT NULL{date_condition}
            GROUP BY overall_rating
            ORDER BY overall_rating
        ''', params)
        
        rating_dist = {str(i): 0 for i in range(1, 6)}
        for row in cursor.fetchall():
            rating_dist[str(row['overall_rating'])] = row['count']
        stats['rating_distribution'] = rating_dist
        
        # Sentiment analysis
        cursor.execute(f'''
            SELECT 
                SUM(CASE WHEN overall_rating >= 4 THEN 1 ELSE 0 END) as positive,
                SUM(CASE WHEN overall_rating = 3 THEN 1 ELSE 0 END) as neutral,
                SUM(CASE WHEN overall_rating <= 2 THEN 1 ELSE 0 END) as negative
            FROM customer_feedback 
            WHERE overall_rating IS NOT NULL{date_condition}
        ''', params)
        
        sentiment = cursor.fetchone()
        stats['sentiment'] = {
            'positive': sentiment['positive'] or 0,
            'neutral': sentiment['neutral'] or 0,
            'negative': sentiment['negative'] or 0
        }
        
        # Category breakdown
        cursor.execute(f'''
            SELECT fc.category_name, COUNT(*) as count
            FROM customer_feedback cf
            JOIN feedback_categories fc ON cf.category_id = fc.id
            WHERE 1=1{date_condition}
            GROUP BY fc.category_name
            ORDER BY count DESC
        ''', params)
        
        stats['category_breakdown'] = {row['category_name']: row['count'] for row in cursor.fetchall()}
        
        # Response rate
        cursor.execute(f'''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 'responded' THEN 1 ELSE 0 END) as responded
            FROM customer_feedback 
            WHERE 1=1{date_condition}
        ''', params)
        
        response_data = cursor.fetchone()
        total = response_data['total'] or 0
        responded = response_data['responded'] or 0
        stats['response_rate'] = round((responded / total * 100) if total > 0 else 0, 2)
        
        # NPS Score (Net Promoter Score)
        cursor.execute(f'''
            SELECT 
                SUM(CASE WHEN overall_rating >= 4 THEN 1 ELSE 0 END) as promoters,
                SUM(CASE WHEN overall_rating <= 2 THEN 1 ELSE 0 END) as detractors,
                COUNT(*) as total
            FROM customer_feedback 
            WHERE overall_rating IS NOT NULL{date_condition}
        ''', params)
        
        nps_data = cursor.fetchone()
        if nps_data['total'] > 0:
            promoters = (nps_data['promoters'] or 0) / nps_data['total'] * 100
            detractors = (nps_data['detractors'] or 0) / nps_data['total'] * 100
            stats['nps_score'] = round(promoters - detractors, 2)
        else:
            stats['nps_score'] = 0
        
        # Recent feedback
        cursor.execute(f'''
            SELECT cf.*, fc.category_name
            FROM customer_feedback cf
            LEFT JOIN feedback_categories fc ON cf.category_id = fc.id
            WHERE 1=1{date_condition}
            ORDER BY cf.created_at DESC
            LIMIT 5
        ''', params)
        
        stats['recent_feedback'] = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return stats
    
    def get_trending_issues(self, days=7):
        """Get trending issues from feedback"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        start_date = (date.today() - timedelta(days=days)).isoformat()
        
        cursor.execute('''
            SELECT 
                fc.category_name,
                fc.icon,
                COUNT(*) as count,
                AVG(cf.overall_rating) as avg_rating
            FROM customer_feedback cf
            JOIN feedback_categories fc ON cf.category_id = fc.id
            WHERE cf.visit_date >= ? AND cf.overall_rating <= 3
            GROUP BY fc.category_name, fc.icon
            ORDER BY count DESC, avg_rating ASC
            LIMIT 5
        ''', (start_date,))
        
        trending_issues = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return trending_issues
    
    def get_staff_feedback(self, staff_member=None, start_date=None, end_date=None):
        """Get feedback related to specific staff or all staff"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                staff_member,
                COUNT(*) as total_mentions,
                AVG(overall_rating) as avg_rating,
                AVG(service_rating) as avg_service_rating,
                SUM(CASE WHEN overall_rating >= 4 THEN 1 ELSE 0 END) as positive_mentions,
                SUM(CASE WHEN overall_rating <= 2 THEN 1 ELSE 0 END) as negative_mentions
            FROM customer_feedback
            WHERE staff_member IS NOT NULL AND staff_member != ''
        '''
        params = []
        
        if staff_member:
            query += " AND staff_member = ?"
            params.append(staff_member)
        
        if start_date:
            query += " AND visit_date >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND visit_date <= ?"
            params.append(end_date)
        
        query += " GROUP BY staff_member ORDER BY avg_rating DESC"
        
        cursor.execute(query, params)
        staff_feedback = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return staff_feedback
    
    def update_daily_analytics(self, analytics_date):
        """Update daily analytics for feedback"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Check if analytics record exists for the date
            cursor.execute('''
                SELECT id FROM feedback_analytics WHERE date = ?
            ''', (analytics_date,))
            
            existing = cursor.fetchone()
            
            # Calculate analytics for the date
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_feedback,
                    AVG(overall_rating) as avg_overall,
                    AVG(food_rating) as avg_food,
                    AVG(service_rating) as avg_service,
                    AVG(ambiance_rating) as avg_ambiance,
                    AVG(value_rating) as avg_value,
                    SUM(CASE WHEN overall_rating >= 4 THEN 1 ELSE 0 END) as positive,
                    SUM(CASE WHEN overall_rating = 3 THEN 1 ELSE 0 END) as neutral,
                    SUM(CASE WHEN overall_rating <= 2 THEN 1 ELSE 0 END) as negative,
                    SUM(CASE WHEN status = 'responded' THEN 1 ELSE 0 END) as responded
                FROM customer_feedback
                WHERE visit_date = ?
            ''', (analytics_date,))
            
            analytics_data = cursor.fetchone()
            
            total_feedback = analytics_data['total_feedback'] or 0
            response_rate = (analytics_data['responded'] / total_feedback * 100) if total_feedback > 0 else 0
            
            # Calculate NPS
            if total_feedback > 0:
                promoters = (analytics_data['positive'] or 0) / total_feedback * 100
                detractors = (analytics_data['negative'] or 0) / total_feedback * 100
                nps_score = promoters - detractors
            else:
                nps_score = 0
            
            if existing:
                # Update existing record
                cursor.execute('''
                    UPDATE feedback_analytics SET
                        total_feedback = ?, avg_overall_rating = ?, avg_food_rating = ?,
                        avg_service_rating = ?, avg_ambiance_rating = ?, avg_value_rating = ?,
                        positive_feedback = ?, negative_feedback = ?, neutral_feedback = ?,
                        response_rate = ?, nps_score = ?
                    WHERE date = ?
                ''', (
                    total_feedback, analytics_data['avg_overall'] or 0, analytics_data['avg_food'] or 0,
                    analytics_data['avg_service'] or 0, analytics_data['avg_ambiance'] or 0, analytics_data['avg_value'] or 0,
                    analytics_data['positive'] or 0, analytics_data['negative'] or 0, analytics_data['neutral'] or 0,
                    response_rate, nps_score, analytics_date
                ))
            else:
                # Insert new record
                cursor.execute('''
                    INSERT INTO feedback_analytics (
                        date, total_feedback, avg_overall_rating, avg_food_rating,
                        avg_service_rating, avg_ambiance_rating, avg_value_rating,
                        positive_feedback, negative_feedback, neutral_feedback,
                        response_rate, nps_score
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    analytics_date, total_feedback, analytics_data['avg_overall'] or 0, analytics_data['avg_food'] or 0,
                    analytics_data['avg_service'] or 0, analytics_data['avg_ambiance'] or 0, analytics_data['avg_value'] or 0,
                    analytics_data['positive'] or 0, analytics_data['negative'] or 0, analytics_data['neutral'] or 0,
                    response_rate, nps_score
                ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            if conn:
                conn.rollback()
                conn.close()
            print(f"Error updating daily analytics: {str(e)}")
    
    def get_feedback_trends(self, days=30):
        """Get feedback trends over time"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        start_date = (date.today() - timedelta(days=days)).isoformat()
        
        cursor.execute('''
            SELECT 
                date,
                total_feedback,
                avg_overall_rating,
                positive_feedback,
                negative_feedback,
                nps_score
            FROM feedback_analytics
            WHERE date >= ?
            ORDER BY date
        ''', (start_date,))
        
        trends = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return trends
    
    def export_feedback_data(self, start_date=None, end_date=None, format='json'):
        """Export feedback data for analysis"""
        feedback_data = self.get_all_feedback(start_date=start_date, end_date=end_date)
        
        if format == 'json':
            return json.dumps(feedback_data, indent=2, default=str)
        elif format == 'csv':
            # Convert to CSV format
            if not feedback_data:
                return ""
            
            import csv
            import io
            
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=feedback_data[0].keys())
            writer.writeheader()
            writer.writerows(feedback_data)
            
            return output.getvalue()
        
        return feedback_data
    
    def get_dashboard_summary(self):
        """Get summary data for feedback dashboard"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        summary = {}
        
        # Today's feedback
        today = date.today().isoformat()
        cursor.execute("SELECT COUNT(*) as count FROM customer_feedback WHERE visit_date = ?", (today,))
        summary['today_feedback'] = cursor.fetchone()['count']
        
        # This week's feedback
        week_ago = (date.today() - timedelta(days=7)).isoformat()
        cursor.execute("SELECT COUNT(*) as count FROM customer_feedback WHERE visit_date >= ?", (week_ago,))
        summary['week_feedback'] = cursor.fetchone()['count']
        
        # Average rating this month
        month_ago = (date.today() - timedelta(days=30)).isoformat()
        cursor.execute('''
            SELECT AVG(overall_rating) as avg_rating 
            FROM customer_feedback 
            WHERE visit_date >= ? AND overall_rating IS NOT NULL
        ''', (month_ago,))
        result = cursor.fetchone()
        summary['month_avg_rating'] = round(result['avg_rating'] or 0, 2)
        
        # Pending responses
        cursor.execute("SELECT COUNT(*) as count FROM customer_feedback WHERE status = 'new'")
        summary['pending_responses'] = cursor.fetchone()['count']
        
        # Response rate this month
        cursor.execute('''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 'responded' THEN 1 ELSE 0 END) as responded
            FROM customer_feedback 
            WHERE visit_date >= ?
        ''', (month_ago,))
        
        response_data = cursor.fetchone()
        total = response_data['total'] or 0
        responded = response_data['responded'] or 0
        summary['response_rate'] = round((responded / total * 100) if total > 0 else 0, 2)
        
        conn.close()
        return summary