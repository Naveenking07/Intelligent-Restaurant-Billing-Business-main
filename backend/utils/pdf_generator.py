import io
import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from io import BytesIO
import base64

class PDFReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,  # Center alignment
            textColor=colors.HexColor('#2c3e50')
        )
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.HexColor('#34495e')
        )
        self.normal_style = self.styles['Normal']
    
    def generate_sales_report(self, data, summary, period, filename=None):
        """Generate sales report PDF"""
        if not filename:
            filename = f"sales_report_{period}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        # Create PDF document
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        # Build story (content)
        story = []
        
        # Title
        story.append(Paragraph("Sales Report", self.title_style))
        story.append(Paragraph(f"Period: {period.title()}", self.normal_style))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", self.normal_style))
        story.append(Spacer(1, 20))
        
        # Summary section
        story.append(Paragraph("Executive Summary", self.heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Revenue', f"₹{float(summary.get('total_revenue', 0)):,.2f}"],
            ['Total Orders', str(summary.get('total_orders', 0))],
            ['Average Order Value', f"₹{float(summary.get('avg_order_value', 0)):,.2f}"],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Sales chart
        if data:
            chart_image = self._create_sales_chart(data, period)
            if chart_image:
                story.append(Paragraph("Sales Trend", self.heading_style))
                story.append(chart_image)
                story.append(Spacer(1, 20))
        
        # Detailed sales table
        story.append(Paragraph("Detailed Sales Data", self.heading_style))
        
        if data:
            # Prepare table data
            table_data = [['Date', 'Order #', 'Customer', 'Items', 'Amount', 'Payment', 'Status']]
            
            for order in data[:20]:  # Limit to first 20 orders for PDF
                table_data.append([
                    str(order.get('date', '')),
                    str(order.get('order_number', '')),
                    str(order.get('customer', 'Walk-in'))[:15],  # Truncate long names
                    str(order.get('items', 0)),
                    f"₹{float(order.get('total_amount', 0)):,.2f}",
                    str(order.get('payment_method', 'Cash')),
                    str(order.get('order_status', 'Completed'))
                ])
            
            # Create table
            sales_table = Table(table_data, colWidths=[0.8*inch, 0.8*inch, 1.2*inch, 0.6*inch, 1*inch, 0.8*inch, 0.8*inch])
            sales_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(sales_table)
        else:
            story.append(Paragraph("No sales data available for the selected period.", self.normal_style))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer, filename
    
    def generate_inventory_report(self, data, summary, filename=None):
        """Generate inventory report PDF"""
        if not filename:
            filename = f"inventory_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        story = []
        
        # Title
        story.append(Paragraph("Inventory Report", self.title_style))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", self.normal_style))
        story.append(Spacer(1, 20))
        
        # Summary
        story.append(Paragraph("Inventory Summary", self.heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Items', str(summary.get('total_items', 0))],
            ['Total Value', f"₹{float(summary.get('total_value', 0)):,.2f}"],
            ['Low Stock Items', str(summary.get('low_stock_count', 0))],
            ['Critical Stock Items', str(summary.get('critical_count', 0))],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Stock status chart
        if data:
            chart_image = self._create_inventory_chart(data)
            if chart_image:
                story.append(Paragraph("Stock Status Distribution", self.heading_style))
                story.append(chart_image)
                story.append(Spacer(1, 20))
        
        # Detailed inventory table
        story.append(Paragraph("Detailed Inventory", self.heading_style))
        
        if data:
            table_data = [['Item', 'Current Stock', 'Min Stock', 'Status', 'Value', 'Supplier']]
            
            for item in data:
                # Determine status
                current_stock = float(item.get('current_stock', 0))
                min_stock = float(item.get('minimum_stock', 0))
                
                if current_stock <= min_stock * 0.5:
                    status = 'Critical'
                elif current_stock <= min_stock:
                    status = 'Low'
                else:
                    status = 'Good'
                
                value = current_stock * float(item.get('cost_per_unit', 0))
                
                table_data.append([
                    str(item.get('ingredient_name', ''))[:15],
                    f"{current_stock} {item.get('unit', '')}",
                    f"{min_stock} {item.get('unit', '')}",
                    status,
                    f"₹{value:,.2f}",
                    str(item.get('supplier', ''))[:12]
                ])
            
            inventory_table = Table(table_data, colWidths=[1.2*inch, 1*inch, 1*inch, 0.8*inch, 1*inch, 1*inch])
            inventory_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(inventory_table)
        else:
            story.append(Paragraph("No inventory data available.", self.normal_style))
        
        doc.build(story)
        buffer.seek(0)
        return buffer, filename
    
    def generate_financial_report(self, data, summary, period, filename=None):
        """Generate financial report PDF"""
        if not filename:
            filename = f"financial_report_{period}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        story = []
        
        # Title
        story.append(Paragraph("Financial Report", self.title_style))
        story.append(Paragraph(f"Period: {period.title()}", self.normal_style))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", self.normal_style))
        story.append(Spacer(1, 20))
        
        # Summary
        story.append(Paragraph("Financial Summary", self.heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Revenue', f"₹{float(summary.get('total_revenue', 0)):,.2f}"],
            ['Total Cost', f"₹{float(summary.get('total_cost', 0)):,.2f}"],
            ['Total Profit', f"₹{float(summary.get('total_profit', 0)):,.2f}"],
            ['Overall Margin', f"{float(summary.get('overall_margin', 0)):.1f}%"],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f39c12')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Profit margin chart
        if data:
            chart_image = self._create_financial_chart(data)
            if chart_image:
                story.append(Paragraph("Profit by Category", self.heading_style))
                story.append(chart_image)
                story.append(Spacer(1, 20))
        
        # Detailed financial table
        story.append(Paragraph("Category-wise Financial Analysis", self.heading_style))
        
        if data:
            table_data = [['Category', 'Revenue', 'Cost', 'Profit', 'Margin %']]
            
            for item in data:
                table_data.append([
                    str(item.get('category', '')),
                    f"₹{float(item.get('revenue', 0)):,.2f}",
                    f"₹{float(item.get('cost', 0)):,.2f}",
                    f"₹{float(item.get('profit', 0)):,.2f}",
                    f"{float(item.get('margin_percent', 0)):.1f}%"
                ])
            
            financial_table = Table(table_data, colWidths=[1.5*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1*inch])
            financial_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1abc9c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(financial_table)
        else:
            story.append(Paragraph("No financial data available for the selected period.", self.normal_style))
        
        doc.build(story)
        buffer.seek(0)
        return buffer, filename
    
    def _create_sales_chart(self, data, period):
        """Create sales trend chart using matplotlib"""
        try:
            # Prepare data for chart
            dates = []
            amounts = []
            
            # Group data by date and sum amounts
            date_amounts = {}
            for order in data:
                date = order.get('date', '')
                amount = float(order.get('total_amount', 0))
                if date in date_amounts:
                    date_amounts[date] += amount
                else:
                    date_amounts[date] = amount
            
            # Sort by date
            sorted_dates = sorted(date_amounts.keys())
            dates = sorted_dates
            amounts = [date_amounts[date] for date in sorted_dates]
            
            if not dates:
                return None
            
            # Create matplotlib figure
            plt.figure(figsize=(8, 4))
            plt.plot(dates, amounts, marker='o', linewidth=2, markersize=6)
            plt.title(f'Sales Trend - {period.title()}', fontsize=14, fontweight='bold')
            plt.xlabel('Date')
            plt.ylabel('Sales Amount (₹)')
            plt.xticks(rotation=45)
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            # Save to BytesIO
            img_buffer = BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            plt.close()
            
            # Create ReportLab Image
            img = Image(img_buffer, width=6*inch, height=3*inch)
            return img
            
        except Exception as e:
            print(f"Error creating sales chart: {e}")
            return None
    
    def _create_inventory_chart(self, data):
        """Create inventory status pie chart"""
        try:
            # Count items by status
            status_counts = {'Good': 0, 'Low': 0, 'Critical': 0}
            
            for item in data:
                current_stock = float(item.get('current_stock', 0))
                min_stock = float(item.get('minimum_stock', 0))
                
                if current_stock <= min_stock * 0.5:
                    status_counts['Critical'] += 1
                elif current_stock <= min_stock:
                    status_counts['Low'] += 1
                else:
                    status_counts['Good'] += 1
            
            # Filter out zero counts
            filtered_counts = {k: v for k, v in status_counts.items() if v > 0}
            
            if not filtered_counts:
                return None
            
            # Create pie chart
            plt.figure(figsize=(6, 6))
            colors_map = {'Good': '#2ecc71', 'Low': '#f39c12', 'Critical': '#e74c3c'}
            colors_list = [colors_map[status] for status in filtered_counts.keys()]
            
            plt.pie(filtered_counts.values(), labels=filtered_counts.keys(), autopct='%1.1f%%',
                   colors=colors_list, startangle=90)
            plt.title('Inventory Status Distribution', fontsize=14, fontweight='bold')
            plt.axis('equal')
            
            # Save to BytesIO
            img_buffer = BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            plt.close()
            
            # Create ReportLab Image
            img = Image(img_buffer, width=4*inch, height=4*inch)
            return img
            
        except Exception as e:
            print(f"Error creating inventory chart: {e}")
            return None
    
    def _create_financial_chart(self, data):
        """Create financial bar chart"""
        try:
            categories = []
            profits = []
            
            for item in data:
                categories.append(item.get('category', ''))
                profits.append(float(item.get('profit', 0)))
            
            if not categories:
                return None
            
            # Create bar chart
            plt.figure(figsize=(8, 5))
            bars = plt.bar(categories, profits, color=['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6'])
            plt.title('Profit by Category', fontsize=14, fontweight='bold')
            plt.xlabel('Category')
            plt.ylabel('Profit (₹)')
            plt.xticks(rotation=45)
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'₹{height:,.0f}', ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Save to BytesIO
            img_buffer = BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            plt.close()
            
            # Create ReportLab Image
            img = Image(img_buffer, width=6*inch, height=3.5*inch)
            return img
            
        except Exception as e:
            print(f"Error creating financial chart: {e}")
            return None
    
    def _create_customer_chart(self, data):
        """Create customer spending bar chart"""
        try:
            # Get top 10 customers
            top_customers = data[:10]
            names = []
            spending = []
            
            for customer in top_customers:
                name = customer.get('customer_name', 'Unknown')
                if len(name) > 15:
                    name = name[:12] + '...'
                names.append(name)
                spending.append(float(customer.get('total_spent', 0)))
            
            if not names:
                return None
            
            # Create bar chart
            plt.figure(figsize=(10, 6))
            bars = plt.bar(names, spending, color=['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6', 
                                                  '#1abc9c', '#34495e', '#e67e22', '#95a5a6', '#d35400'])
            plt.title('Top Customers by Spending', fontsize=14, fontweight='bold')
            plt.xlabel('Customer')
            plt.ylabel('Total Spent (₹)')
            plt.xticks(rotation=45, ha='right')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'₹{height:,.0f}', ha='center', va='bottom', fontsize=8)
            
            plt.tight_layout()
            
            # Save to BytesIO
            img_buffer = BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            plt.close()
            
            # Create ReportLab Image
            img = Image(img_buffer, width=7*inch, height=4*inch)
            return img
            
        except Exception as e:
            print(f"Error creating customer chart: {e}")
            return None
    
    def generate_customer_report(self, data, summary, period, filename=None):
        """Generate customer analysis report PDF"""
        if not filename:
            filename = f"customer_report_{period}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        story = []
        
        # Title
        story.append(Paragraph("Customer Analysis Report", self.title_style))
        story.append(Paragraph(f"Period: {period.title()}", self.normal_style))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", self.normal_style))
        story.append(Spacer(1, 20))
        
        # Summary
        story.append(Paragraph("Customer Summary", self.heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Customers', str(summary.get('total_customers', 0))],
            ['Total Spent', f"₹{float(summary.get('total_spent', 0)):,.2f}"],
            ['Avg Customer Value', f"₹{float(summary.get('avg_customer_value', 0)):,.2f}"],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8e44ad')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Customer spending chart
        if data:
            chart_image = self._create_customer_chart(data)
            if chart_image:
                story.append(Paragraph("Top Customers by Spending", self.heading_style))
                story.append(chart_image)
                story.append(Spacer(1, 20))
        
        # Detailed customer table
        story.append(Paragraph("Customer Details", self.heading_style))
        
        if data:
            table_data = [['Customer', 'Phone', 'Orders', 'Total Spent', 'Avg Order', 'Last Visit']]
            
            for customer in data[:20]:  # Limit to top 20 customers
                table_data.append([
                    str(customer.get('customer_name', ''))[:15],
                    str(customer.get('customer_phone', 'N/A')),
                    str(customer.get('total_orders', 0)),
                    f"₹{float(customer.get('total_spent', 0)):,.2f}",
                    f"₹{float(customer.get('avg_order_value', 0)):,.2f}",
                    str(customer.get('last_visit', ''))
                ])
            
            customer_table = Table(table_data, colWidths=[1.2*inch, 1*inch, 0.8*inch, 1*inch, 1*inch, 1*inch])
            customer_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#16a085')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(customer_table)
        else:
            story.append(Paragraph("No customer data available for the selected period.", self.normal_style))
        
        doc.build(story)
        buffer.seek(0)
        return buffer, filename
    def generate_table_analytics_report(self, stats, tables_data, period, filename=None):
        """Generate table analytics report PDF"""
        if not filename:
            filename = f"table_analytics_{period}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        # Create PDF document
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        # Build story (content)
        story = []
        
        # Title
        title = f"Table Analytics Report - {period.title()}"
        story.append(Paragraph(title, self.title_style))
        story.append(Spacer(1, 20))
        
        # Report info
        report_info = f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        story.append(Paragraph(report_info, self.normal_style))
        story.append(Spacer(1, 30))
        
        # Summary statistics
        story.append(Paragraph("Table Statistics Summary", self.heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Tables', str(stats.get('total_tables', 0))],
            ['Total Capacity', f"{stats.get('total_capacity', 0)} seats"],
            ['Current Utilization', f"{stats.get('utilization_rate', 0):.1f}%"],
            ['Average Capacity', f"{stats.get('avg_capacity', 0):.1f} seats"],
            ['Today\'s Reservations', str(stats.get('today_reservations', 0))],
            ['Average Turnover', f"{stats.get('avg_turnover', 0):.1f} orders/table/day"],
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Status distribution
        if stats.get('status_distribution'):
            story.append(Paragraph("Table Status Distribution", self.heading_style))
            
            status_data = [['Status', 'Count', 'Percentage']]
            total_tables = stats.get('total_tables', 1)
            
            for status, count in stats.get('status_distribution', {}).items():
                percentage = (count / total_tables) * 100 if total_tables > 0 else 0
                status_data.append([
                    status.replace('_', ' ').title(),
                    str(count),
                    f"{percentage:.1f}%"
                ])
            
            status_table = Table(status_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
            status_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(status_table)
            story.append(Spacer(1, 20))
        
        # Table types breakdown
        if tables_data:
            story.append(Paragraph("Table Types Breakdown", self.heading_style))
            
            # Count tables by type
            type_counts = {}
            for table in tables_data:
                table_type = table.get('table_type', 'regular')
                type_counts[table_type] = type_counts.get(table_type, 0) + 1
            
            type_data = [['Table Type', 'Count', 'Total Capacity']]
            for table_type, count in type_counts.items():
                # Calculate total capacity for this type
                total_capacity = sum(
                    table.get('capacity', 0) 
                    for table in tables_data 
                    if table.get('table_type') == table_type
                )
                type_data.append([
                    table_type.replace('_', ' ').title(),
                    str(count),
                    f"{total_capacity} seats"
                ])
            
            type_table = Table(type_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
            type_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(type_table)
            story.append(Spacer(1, 20))
        
        # Detailed table information
        if tables_data:
            story.append(Paragraph("Detailed Table Information", self.heading_style))
            
            table_data = [['Table #', 'Type', 'Capacity', 'Status', 'Location', 'Features']]
            
            for table in tables_data:
                features = ', '.join(table.get('special_features', [])) if table.get('special_features') else 'None'
                if len(features) > 30:
                    features = features[:27] + '...'
                
                table_data.append([
                    str(table.get('table_number', '')),
                    table.get('table_type', '').replace('_', ' ').title(),
                    f"{table.get('capacity', 0)} seats",
                    table.get('status', '').replace('_', ' ').title(),
                    table.get('location', 'N/A'),
                    features
                ])
            
            detailed_table = Table(table_data, colWidths=[0.8*inch, 1.2*inch, 1*inch, 1*inch, 1.2*inch, 1.8*inch])
            detailed_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e67e22')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(detailed_table)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        return buffer, filename