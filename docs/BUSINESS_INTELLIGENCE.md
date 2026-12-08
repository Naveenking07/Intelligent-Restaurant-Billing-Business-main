# Business Intelligence & Optimization Features
## Intelligent Restaurant Billing & Business Optimization System

### Overview

The Business Intelligence (BI) module transforms raw transactional data into actionable insights that help restaurant owners make informed decisions, optimize operations, and increase profitability.

### Rule-Based Intelligence System

#### 1. Sales Analysis Rules

##### Top Selling Items Identification
```python
# Rule: Identify top-selling items
def identify_top_sellers(sales_data, period_days=30):
    """
    Rule: Item is considered "Top Seller" if:
    - Quantity sold > Average quantity * 1.5 in the period
    - Appears in top 20% of all items by volume
    """
    avg_quantity = sales_data['quantity'].mean()
    threshold = avg_quantity * 1.5
    
    top_sellers = sales_data[
        sales_data['quantity'] > threshold
    ].sort_values('quantity', ascending=False)
    
    return top_sellers.head(int(len(sales_data) * 0.2))
```

##### Profit Margin Analysis
```python
# Rule: Categorize items by profit margin
def categorize_by_profit(menu_items):
    """
    Profit Margin Categories:
    - High Profit: > 60% margin
    - Medium Profit: 40-60% margin  
    - Low Profit: 20-40% margin
    - Loss Making: < 20% margin
    """
    def calculate_margin(row):
        margin = ((row['price'] - row['cost_price']) / row['price']) * 100
        if margin > 60:
            return 'High Profit'
        elif margin > 40:
            return 'Medium Profit'
        elif margin > 20:
            return 'Low Profit'
        else:
            return 'Loss Making'
    
    menu_items['profit_category'] = menu_items.apply(calculate_margin, axis=1)
    return menu_items
```

##### Peak Hours Detection
```python
# Rule: Identify peak business hours
def detect_peak_hours(order_data):
    """
    Rule: Hour is considered "Peak" if:
    - Order count > Daily average * 1.3
    - Revenue > Daily average * 1.2
    """
    hourly_stats = order_data.groupby('hour').agg({
        'order_count': 'sum',
        'revenue': 'sum'
    })
    
    daily_avg_orders = hourly_stats['order_count'].mean()
    daily_avg_revenue = hourly_stats['revenue'].mean()
    
    peak_hours = hourly_stats[
        (hourly_stats['order_count'] > daily_avg_orders * 1.3) |
        (hourly_stats['revenue'] > daily_avg_revenue * 1.2)
    ]
    
    return peak_hours.sort_values('order_count', ascending=False)
```

#### 2. Inventory Management Rules

##### Low Stock Alert System
```python
# Rule: Generate stock alerts
def generate_stock_alerts(inventory_data):
    """
    Alert Levels:
    - Critical: current_stock <= minimum_stock * 0.5
    - Low: current_stock <= minimum_stock
    - Warning: current_stock <= minimum_stock * 1.5
    """
    alerts = []
    
    for item in inventory_data:
        ratio = item['current_stock'] / item['minimum_stock']
        
        if ratio <= 0.5:
            alerts.append({
                'item': item['ingredient_name'],
                'level': 'Critical',
                'action': 'Order Immediately',
                'shortage': item['minimum_stock'] - item['current_stock']
            })
        elif ratio <= 1.0:
            alerts.append({
                'item': item['ingredient_name'],
                'level': 'Low',
                'action': 'Order Soon',
                'shortage': item['minimum_stock'] - item['current_stock']
            })
        elif ratio <= 1.5:
            alerts.append({
                'item': item['ingredient_name'],
                'level': 'Warning',
                'action': 'Monitor Closely',
                'shortage': 0
            })
    
    return sorted(alerts, key=lambda x: x['shortage'], reverse=True)
```

##### Demand Forecasting
```python
# Rule: Forecast ingredient requirements
def forecast_ingredient_demand(historical_data, days_ahead=7):
    """
    Forecasting Algorithm:
    1. Calculate moving average of last 30 days
    2. Apply seasonal factors (day of week, time of day)
    3. Add safety stock buffer
    """
    
    def calculate_seasonal_factor(day_of_week, hour):
        # Weekend factor
        weekend_factor = 1.3 if day_of_week in [5, 6] else 1.0
        
        # Peak hour factor
        if hour in [12, 13, 19, 20, 21]:  # Lunch and dinner
            hour_factor = 1.4
        elif hour in [11, 14, 18, 22]:    # Pre/post peak
            hour_factor = 1.1
        else:
            hour_factor = 0.8
        
        return weekend_factor * hour_factor
    
    # Calculate base demand (30-day moving average)
    base_demand = historical_data.rolling(window=30).mean()
    
    # Apply seasonal adjustments
    forecasted_demand = []
    for day in range(days_ahead):
        day_of_week = (datetime.now().weekday() + day) % 7
        avg_hour = 14  # Average business hour
        
        seasonal_factor = calculate_seasonal_factor(day_of_week, avg_hour)
        daily_forecast = base_demand * seasonal_factor
        forecasted_demand.append(daily_forecast)
    
    return sum(forecasted_demand)
```

##### Wastage Detection
```python
# Rule: Calculate and minimize food wastage
def calculate_wastage(inventory_data, sales_data, period_days=30):
    """
    Wastage Calculation:
    - Perishable items: 5% wastage rate
    - Non-perishable items: 2% wastage rate
    - Expired items: 100% wastage
    """
    
    perishable_items = ['tomatoes', 'lettuce', 'onions', 'milk', 'cream']
    wastage_analysis = []
    
    for item in inventory_data:
        # Determine wastage rate
        if any(p in item['ingredient_name'].lower() for p in perishable_items):
            wastage_rate = 0.05  # 5% for perishables
        else:
            wastage_rate = 0.02  # 2% for non-perishables
        
        # Calculate usage and wastage
        total_purchased = item['total_purchased']
        total_used = item['total_used']
        estimated_wastage = total_purchased * wastage_rate
        wastage_cost = estimated_wastage * item['cost_per_unit']
        
        wastage_analysis.append({
            'ingredient': item['ingredient_name'],
            'wastage_quantity': estimated_wastage,
            'wastage_cost': wastage_cost,
            'wastage_percentage': (estimated_wastage / total_purchased) * 100,
            'recommendation': get_wastage_recommendation(wastage_rate)
        })
    
    return wastage_analysis

def get_wastage_recommendation(wastage_rate):
    if wastage_rate > 0.08:
        return "Review portion sizes and ordering frequency"
    elif wastage_rate > 0.05:
        return "Monitor expiry dates more closely"
    else:
        return "Wastage within acceptable limits"
```

#### 3. Customer Analytics Rules

##### Customer Segmentation
```python
# Rule: Segment customers based on behavior
def segment_customers(customer_data):
    """
    Customer Segments:
    - VIP: total_spent >= ₹5,000 AND total_orders >= 20
    - Regular: total_spent >= ₹2,000 AND total_orders >= 10
    - Occasional: total_spent >= ₹500 AND total_orders >= 3
    - New: total_spent < ₹500 OR total_orders < 3
    """
    
    def classify_customer(row):
        spent = row['total_spent']
        orders = row['total_orders']
        
        if spent >= 5000 and orders >= 20:
            return 'VIP'
        elif spent >= 2000 and orders >= 10:
            return 'Regular'
        elif spent >= 500 and orders >= 3:
            return 'Occasional'
        else:
            return 'New'
    
    customer_data['segment'] = customer_data.apply(classify_customer, axis=1)
    return customer_data
```

##### Personalized Recommendations
```python
# Rule: Generate personalized offers
def generate_personalized_offers(customer_data, order_history):
    """
    Recommendation Rules:
    1. Frequent items: Offer discount on most ordered items
    2. Category preference: Suggest new items in preferred category
    3. Price sensitivity: Offer combo deals for price-conscious customers
    4. Visit frequency: Loyalty rewards for regular customers
    """
    
    recommendations = []
    
    for customer in customer_data:
        # Analyze order patterns
        customer_orders = order_history[
            order_history['customer_phone'] == customer['phone']
        ]
        
        # Most frequent items
        frequent_items = customer_orders.groupby('item_name').size().sort_values(ascending=False)
        
        # Preferred categories
        preferred_categories = customer_orders.groupby('category').size().sort_values(ascending=False)
        
        # Generate recommendations
        if customer['segment'] == 'VIP':
            recommendations.append({
                'customer': customer['phone'],
                'offer': f"20% off on {frequent_items.index[0]}",
                'type': 'loyalty_reward'
            })
        elif customer['segment'] == 'Regular':
            recommendations.append({
                'customer': customer['phone'],
                'offer': f"Try our new {preferred_categories.index[0]} items",
                'type': 'category_expansion'
            })
        else:
            recommendations.append({
                'customer': customer['phone'],
                'offer': "Special combo meal at ₹299",
                'type': 'value_offer'
            })
    
    return recommendations
```

### Advanced Analytics Features

#### 1. Revenue Optimization

##### Price Elasticity Analysis
```python
def analyze_price_elasticity(sales_data, price_changes):
    """
    Analyze how price changes affect demand
    Elasticity = % Change in Quantity / % Change in Price
    """
    
    elasticity_results = []
    
    for item in price_changes:
        before_sales = sales_data[
            (sales_data['item_id'] == item['id']) & 
            (sales_data['date'] < item['price_change_date'])
        ]['quantity'].mean()
        
        after_sales = sales_data[
            (sales_data['item_id'] == item['id']) & 
            (sales_data['date'] >= item['price_change_date'])
        ]['quantity'].mean()
        
        quantity_change = (after_sales - before_sales) / before_sales
        price_change = (item['new_price'] - item['old_price']) / item['old_price']
        
        elasticity = quantity_change / price_change if price_change != 0 else 0
        
        elasticity_results.append({
            'item': item['name'],
            'elasticity': elasticity,
            'recommendation': get_pricing_recommendation(elasticity)
        })
    
    return elasticity_results

def get_pricing_recommendation(elasticity):
    if elasticity < -1:
        return "Elastic demand - consider price reduction"
    elif elasticity > -1 and elasticity < 0:
        return "Inelastic demand - can increase price"
    else:
        return "Unusual demand pattern - investigate further"
```

##### Menu Engineering Matrix
```python
def menu_engineering_analysis(menu_items, sales_data):
    """
    Classify menu items using Menu Engineering Matrix:
    - Stars: High profit, High popularity
    - Plowhorses: Low profit, High popularity  
    - Puzzles: High profit, Low popularity
    - Dogs: Low profit, Low popularity
    """
    
    # Calculate metrics
    avg_profit_margin = menu_items['profit_margin'].mean()
    avg_popularity = sales_data.groupby('item_id')['quantity'].sum().mean()
    
    classification = []
    
    for item in menu_items:
        item_sales = sales_data[sales_data['item_id'] == item['id']]['quantity'].sum()
        
        high_profit = item['profit_margin'] > avg_profit_margin
        high_popularity = item_sales > avg_popularity
        
        if high_profit and high_popularity:
            category = 'Star'
            action = 'Promote heavily, maintain quality'
        elif not high_profit and high_popularity:
            category = 'Plowhorse'
            action = 'Increase price or reduce costs'
        elif high_profit and not high_popularity:
            category = 'Puzzle'
            action = 'Reposition, improve marketing'
        else:
            category = 'Dog'
            action = 'Consider removing from menu'
        
        classification.append({
            'item': item['name'],
            'category': category,
            'action': action,
            'profit_margin': item['profit_margin'],
            'popularity_score': item_sales
        })
    
    return classification
```

#### 2. Operational Efficiency

##### Staff Scheduling Optimization
```python
def optimize_staff_schedule(historical_orders, staff_data):
    """
    Optimize staff scheduling based on predicted demand
    """
    
    # Analyze hourly demand patterns
    hourly_demand = historical_orders.groupby(['day_of_week', 'hour']).agg({
        'order_count': 'mean',
        'revenue': 'mean'
    })
    
    # Calculate required staff for each hour
    staff_requirements = []
    
    for (day, hour), demand in hourly_demand.iterrows():
        # Rule: 1 staff member per 10 orders per hour
        required_staff = max(1, int(demand['order_count'] / 10))
        
        # Adjust for complexity (higher revenue = more complex orders)
        if demand['revenue'] > hourly_demand['revenue'].mean() * 1.2:
            required_staff += 1
        
        staff_requirements.append({
            'day': day,
            'hour': hour,
            'required_staff': required_staff,
            'predicted_orders': demand['order_count'],
            'predicted_revenue': demand['revenue']
        })
    
    return staff_requirements
```

##### Kitchen Efficiency Analysis
```python
def analyze_kitchen_efficiency(order_data, preparation_times):
    """
    Analyze kitchen performance and identify bottlenecks
    """
    
    efficiency_metrics = []
    
    # Group orders by time periods
    for hour in range(24):
        hour_orders = order_data[order_data['hour'] == hour]
        
        if len(hour_orders) == 0:
            continue
        
        # Calculate metrics
        avg_prep_time = hour_orders['preparation_time'].mean()
        order_volume = len(hour_orders)
        complexity_score = hour_orders['item_count'].mean()
        
        # Identify efficiency issues
        issues = []
        if avg_prep_time > preparation_times['target_time'] * 1.2:
            issues.append('Slow preparation')
        if order_volume > 20 and avg_prep_time > preparation_times['target_time']:
            issues.append('Volume bottleneck')
        
        efficiency_metrics.append({
            'hour': hour,
            'avg_prep_time': avg_prep_time,
            'order_volume': order_volume,
            'complexity_score': complexity_score,
            'efficiency_rating': calculate_efficiency_rating(avg_prep_time, order_volume),
            'issues': issues
        })
    
    return efficiency_metrics

def calculate_efficiency_rating(prep_time, volume):
    # Efficiency rating from 1-10
    base_rating = 10
    
    # Penalize slow preparation
    if prep_time > 15:  # minutes
        base_rating -= 3
    elif prep_time > 10:
        base_rating -= 1
    
    # Adjust for volume
    if volume > 30:
        base_rating -= 2
    elif volume > 20:
        base_rating -= 1
    
    return max(1, base_rating)
```

### Business Intelligence Dashboard

#### Key Performance Indicators (KPIs)

1. **Financial KPIs**
   - Daily/Weekly/Monthly Revenue
   - Average Order Value (AOV)
   - Profit Margin by Category
   - Cost of Goods Sold (COGS)

2. **Operational KPIs**
   - Order Fulfillment Time
   - Table Turnover Rate
   - Kitchen Efficiency Score
   - Staff Productivity

3. **Customer KPIs**
   - Customer Acquisition Rate
   - Customer Retention Rate
   - Customer Lifetime Value (CLV)
   - Net Promoter Score (NPS)

4. **Inventory KPIs**
   - Inventory Turnover Ratio
   - Stockout Frequency
   - Wastage Percentage
   - Supplier Performance

#### Automated Reporting

```python
def generate_daily_report(date):
    """
    Generate comprehensive daily business report
    """
    
    report = {
        'date': date,
        'sales_summary': get_sales_summary(date),
        'top_items': get_top_selling_items(date),
        'customer_insights': get_customer_insights(date),
        'inventory_alerts': get_inventory_alerts(),
        'recommendations': generate_daily_recommendations(date)
    }
    
    return report

def generate_daily_recommendations(date):
    """
    Generate actionable recommendations based on daily data
    """
    
    recommendations = []
    
    # Sales-based recommendations
    sales_data = get_sales_data(date)
    if sales_data['total_revenue'] < get_average_revenue():
        recommendations.append({
            'type': 'sales',
            'priority': 'high',
            'message': 'Revenue below average - consider promotional offers'
        })
    
    # Inventory-based recommendations
    low_stock_items = get_low_stock_items()
    if len(low_stock_items) > 0:
        recommendations.append({
            'type': 'inventory',
            'priority': 'critical',
            'message': f'{len(low_stock_items)} items need immediate restocking'
        })
    
    return recommendations
```

This comprehensive Business Intelligence system provides restaurant owners with the insights needed to optimize operations, increase profitability, and enhance customer satisfaction through data-driven decision making.