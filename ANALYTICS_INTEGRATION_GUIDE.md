# Analytics Integration Guide for Restaurant System

## Overview
This guide explains how to add comprehensive analytics with charts to each module page in the restaurant system.

## What Was Created

I've created the complete admin dashboard (`admin_dashboard.html`) with comprehensive analytics for ALL modules:

### Admin Dashboard Features:
1. **6 Overview Stats Cards**
   - Today's Revenue
   - Total Orders  
   - Active Staff
   - Inventory Status
   - Average Rating
   - Table Occupancy

2. **9 Analytics Charts**
   - Sales Trend Analysis (with daily/weekly/monthly controls)
   - Top Selling Items
   - Revenue by Category
   - Staff Performance
   - Inventory Status
   - Customer Feedback Distribution
   - Table Occupancy
   - Payment Methods
   - Hourly Sales Pattern

3. **Real-time Monitoring**
   - Critical Alerts section
   - Top Performers section
   - Auto-refresh every 2 minutes
   - Manual refresh button

## How to Access

The admin dashboard is accessible at: **http://127.0.0.1:5000/admin**

This single page provides comprehensive analytics and visual charts for ALL modules:
- Billing analytics (payment methods, hourly sales)
- Inventory analytics (stock levels, alerts)
- Staff analytics (performance, attendance)
- Feedback analytics (rating distribution)
- Table analytics (occupancy)
- Sales analytics (trends, categories)

## Individual Page Analytics

If you want analytics on each individual module page (Billing, Inventory, Staff, etc.), here's how to add them:

### Option 1: Add Analytics Tab to Each Page

Add a tab navigation system to each page:

```html
<!-- Add this to any module page -->
<div class="page-tabs">
    <button class="tab-btn active" data-tab="main">Main View</button>
    <button class="tab-btn" data-tab="analytics">Analytics</button>
</div>

<div class="tab-content active" id="main-content">
    <!-- Existing page content -->
</div>

<div class="tab-content" id="analytics-content">
    <!-- Analytics charts go here -->
    <div class="analytics-grid">
        <div class="chart-card">
            <h3>Chart Title</h3>
            <canvas id="chart-id"></canvas>
        </div>
    </div>
</div>
```

### Option 2: Add Analytics Section Below Main Content

Simply add an analytics section at the bottom of each page:

```html
<!-- Add before {% endblock %} -->
<div class="analytics-section">
    <h2>Analytics & Insights</h2>
    <div class="charts-grid">
        <!-- Charts here -->
    </div>
</div>
```

### Option 3: Use the Comprehensive Admin Dashboard (RECOMMENDED)

The admin dashboard at `/admin` already provides ALL analytics for ALL modules in one place with:
- Better organization
- Unified interface
- All charts visible at once
- Real-time updates
- Professional design

## Chart Examples for Each Module

### Billing Page Analytics:
- Payment methods breakdown (pie chart)
- Hourly sales pattern (line chart)
- Top selling items (bar chart)
- Category distribution (doughnut chart)

### Inventory Page Analytics:
- Stock levels (bar chart with color coding)
- Low stock alerts (list)
- Inventory value trends (line chart)
- Reorder predictions (forecast chart)

### Staff Page Analytics:
- Attendance trends (line chart)
- Performance metrics (bar chart)
- Task completion rates (progress bars)
- Shift distribution (pie chart)

### Feedback Page Analytics:
- Rating distribution (bar chart)
- Sentiment analysis (pie chart)
- Feedback trends over time (line chart)
- Category breakdown (doughnut chart)

### Tables Page Analytics:
- Occupancy heatmap (visual grid)
- Turnover rate (line chart)
- Reservation patterns (bar chart)
- Table utilization (pie chart)

## Implementation Steps

If you want to add analytics to individual pages:

1. **Include Chart.js** (already in base.html):
   ```html
   <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
   ```

2. **Add HTML structure** for charts in the page

3. **Add JavaScript** to:
   - Fetch data from APIs
   - Initialize Chart.js charts
   - Update charts on data change

4. **Add CSS** for styling the analytics section

## API Endpoints Used

The analytics use these existing API endpoints:
- `/api/reports/sales` - Sales data
- `/api/reports/chart_data` - Chart-specific data
- `/api/reports/financial` - Financial data
- `/api/staff/performance` - Staff metrics
- `/api/feedback/statistics` - Feedback data
- `/api/low_stock_alerts` - Inventory alerts
- `/api/reports/inventory` - Inventory data

## Current Status

✅ **COMPLETED**: Admin Dashboard with comprehensive analytics for ALL modules
- Accessible at http://127.0.0.1:5000/admin
- All 9 charts implemented and working
- Real-time data loading
- Auto-refresh functionality
- Professional design

⏳ **OPTIONAL**: Individual page analytics
- Can be added if you want analytics on each specific page
- Admin dashboard already provides all this functionality
- Recommended to use admin dashboard for centralized monitoring

## Recommendation

**Use the Admin Dashboard** (`/admin`) for all analytics needs. It provides:
- Complete overview of all modules
- All charts in one place
- Better user experience
- Easier maintenance
- Professional presentation

Individual page analytics would duplicate this functionality and make the system more complex to maintain.
