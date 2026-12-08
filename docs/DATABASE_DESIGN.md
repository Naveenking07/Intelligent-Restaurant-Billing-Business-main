# Database Design
## Intelligent Restaurant Billing & Business Optimization System

### Database Schema Overview

The database is designed using **normalized relational model** principles to ensure data integrity, reduce redundancy, and optimize performance.

### Entity Relationship Diagram (ERD)

```
                    ┌─────────────────┐
                    │   menu_items    │
                    ├─────────────────┤
                    │ id (PK)         │
                    │ name            │
                    │ category        │
                    │ price           │
                    │ cost_price      │
                    │ description     │
                    │ is_available    │
                    │ created_at      │
                    └─────────────────┘
                            │
                            │ 1:N
                            ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│     orders      │    │   order_items   │    │recipe_ingredients│
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ id (PK)         │◄──►│ id (PK)         │    │ id (PK)         │
│ order_number    │ 1:N│ order_id (FK)   │    │ menu_item_id(FK)│
│ customer_name   │    │ menu_item_id(FK)│    │ ingredient_id(FK)│
│ customer_phone  │    │ quantity        │    │ quantity_required│
│ table_number    │    │ unit_price      │    └─────────────────┘
│ total_amount    │    │ total_price     │            │
│ tax_amount      │    └─────────────────┘            │ N:1
│ discount_amount │                                   ▼
│ payment_method  │                        ┌─────────────────┐
│ order_status    │                        │   inventory     │
│ created_at      │                        ├─────────────────┤
└─────────────────┘                        │ id (PK)         │
         │                                 │ ingredient_name │
         │ 1:1                             │ current_stock   │
         ▼                                 │ minimum_stock   │
┌─────────────────┐                        │ unit            │
│customer_analytics│                       │ cost_per_unit   │
├─────────────────┤                        │ supplier        │
│ id (PK)         │                        │ last_updated    │
│ customer_phone  │                        └─────────────────┘
│ total_orders    │
│ total_spent     │            ┌─────────────────┐
│ favorite_items  │            │business_metrics │
│ last_visit      │            ├─────────────────┤
│ customer_segment│            │ id (PK)         │
└─────────────────┘            │ metric_date     │
                               │ total_sales     │
                               │ total_orders    │
                               │ avg_order_value │
                               │ peak_hour       │
                               │ top_selling_item│
                               │ profit_margin   │
                               │ food_wastage    │
                               └─────────────────┘
```

### Table Specifications

#### 1. menu_items
**Purpose**: Store restaurant menu information with pricing and availability

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique menu item identifier |
| name | TEXT | NOT NULL | Menu item name |
| category | TEXT | NOT NULL | Food category (Appetizer, Main Course, etc.) |
| price | REAL | NOT NULL | Selling price |
| cost_price | REAL | NOT NULL | Cost to prepare the item |
| description | TEXT | | Item description |
| is_available | BOOLEAN | DEFAULT 1 | Availability status |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Creation timestamp |

**Business Rules**:
- Price must be greater than cost_price
- Name must be unique within category
- Category must be from predefined list

**Indexes**:
```sql
CREATE INDEX idx_menu_category ON menu_items(category);
CREATE INDEX idx_menu_available ON menu_items(is_available);
```

#### 2. orders
**Purpose**: Store order header information and customer details

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique order identifier |
| order_number | TEXT | UNIQUE, NOT NULL | Human-readable order number |
| customer_name | TEXT | | Customer name (optional) |
| customer_phone | TEXT | | Customer phone (optional) |
| table_number | INTEGER | | Table number |
| total_amount | REAL | NOT NULL | Final order total |
| tax_amount | REAL | NOT NULL | Tax amount |
| discount_amount | REAL | DEFAULT 0 | Discount applied |
| payment_method | TEXT | DEFAULT 'cash' | Payment method |
| order_status | TEXT | DEFAULT 'completed' | Order status |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Order timestamp |

**Business Rules**:
- Order number format: ORD-YYYYMMDDHHMM-XXXX
- Total amount = (subtotal - discount) + tax + service_charge
- Customer phone must be valid Indian mobile number if provided

**Indexes**:
```sql
CREATE INDEX idx_orders_date ON orders(created_at);
CREATE INDEX idx_orders_customer ON orders(customer_phone);
CREATE INDEX idx_orders_status ON orders(order_status);
```

#### 3. order_items
**Purpose**: Store individual items within each order (Order Details)

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique order item identifier |
| order_id | INTEGER | NOT NULL, FOREIGN KEY | Reference to orders table |
| menu_item_id | INTEGER | NOT NULL, FOREIGN KEY | Reference to menu_items table |
| quantity | INTEGER | NOT NULL | Quantity ordered |
| unit_price | REAL | NOT NULL | Price per unit at time of order |
| total_price | REAL | NOT NULL | Total price for this item |

**Business Rules**:
- Quantity must be positive
- Unit price captured at order time (price history)
- Total price = quantity × unit_price

**Foreign Keys**:
```sql
FOREIGN KEY (order_id) REFERENCES orders(id)
FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
```

#### 4. inventory
**Purpose**: Track ingredient stock levels and supplier information

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique ingredient identifier |
| ingredient_name | TEXT | NOT NULL | Ingredient name |
| current_stock | REAL | NOT NULL | Current stock quantity |
| minimum_stock | REAL | NOT NULL | Minimum stock threshold |
| unit | TEXT | NOT NULL | Unit of measurement (kg, liters, etc.) |
| cost_per_unit | REAL | NOT NULL | Cost per unit |
| supplier | TEXT | | Supplier name |
| last_updated | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last update timestamp |

**Business Rules**:
- Current stock cannot be negative
- Minimum stock must be positive
- Alert when current_stock ≤ minimum_stock

**Indexes**:
```sql
CREATE INDEX idx_inventory_stock ON inventory(current_stock, minimum_stock);
CREATE INDEX idx_inventory_supplier ON inventory(supplier);
```

#### 5. recipe_ingredients
**Purpose**: Define ingredient requirements for menu items (Bill of Materials)

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique recipe ingredient identifier |
| menu_item_id | INTEGER | NOT NULL, FOREIGN KEY | Reference to menu_items table |
| ingredient_id | INTEGER | NOT NULL, FOREIGN KEY | Reference to inventory table |
| quantity_required | REAL | NOT NULL | Quantity needed per menu item |

**Business Rules**:
- Quantity required must be positive
- One menu item can have multiple ingredients
- One ingredient can be used in multiple menu items

**Foreign Keys**:
```sql
FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
FOREIGN KEY (ingredient_id) REFERENCES inventory(id)
```

#### 6. customer_analytics
**Purpose**: Track customer behavior and purchase history

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique customer record identifier |
| customer_phone | TEXT | | Customer phone number |
| total_orders | INTEGER | DEFAULT 0 | Total number of orders |
| total_spent | REAL | DEFAULT 0 | Total amount spent |
| favorite_items | TEXT | | JSON string of favorite items |
| last_visit | TIMESTAMP | | Last order timestamp |
| customer_segment | TEXT | | Customer segment (VIP, Regular, etc.) |

**Business Rules**:
- Customer segmentation based on total_spent
- Favorite items updated after each order
- Last visit updated automatically

#### 7. business_metrics
**Purpose**: Store daily business performance metrics

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique metric record identifier |
| metric_date | DATE | NOT NULL | Date of metrics |
| total_sales | REAL | NOT NULL | Total sales for the day |
| total_orders | INTEGER | NOT NULL | Total orders for the day |
| average_order_value | REAL | NOT NULL | Average order value |
| peak_hour | INTEGER | | Peak business hour (0-23) |
| top_selling_item | TEXT | | Best selling item name |
| profit_margin | REAL | | Overall profit margin percentage |
| food_wastage | REAL | DEFAULT 0 | Estimated food wastage cost |

### Database Relationships

#### 1. One-to-Many Relationships
- **orders → order_items**: One order can have multiple items
- **menu_items → order_items**: One menu item can appear in multiple orders
- **menu_items → recipe_ingredients**: One menu item can have multiple ingredients
- **inventory → recipe_ingredients**: One ingredient can be used in multiple recipes

#### 2. Many-to-Many Relationships
- **menu_items ↔ inventory**: Through recipe_ingredients table

### Data Integrity Constraints

#### 1. Referential Integrity
```sql
-- Ensure order items reference valid orders
FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE

-- Ensure order items reference valid menu items
FOREIGN KEY (menu_item_id) REFERENCES menu_items(id) ON DELETE RESTRICT

-- Ensure recipe ingredients reference valid items and ingredients
FOREIGN KEY (menu_item_id) REFERENCES menu_items(id) ON DELETE CASCADE
FOREIGN KEY (ingredient_id) REFERENCES inventory(id) ON DELETE RESTRICT
```

#### 2. Check Constraints
```sql
-- Ensure positive quantities and prices
CHECK (quantity > 0)
CHECK (unit_price >= 0)
CHECK (total_price >= 0)
CHECK (current_stock >= 0)
CHECK (minimum_stock > 0)
```

### Database Triggers

#### 1. Inventory Update Trigger
```sql
CREATE TRIGGER update_inventory_on_order
AFTER INSERT ON order_items
BEGIN
    UPDATE inventory 
    SET current_stock = current_stock - (
        SELECT ri.quantity_required * NEW.quantity
        FROM recipe_ingredients ri
        WHERE ri.menu_item_id = NEW.menu_item_id 
        AND ri.ingredient_id = inventory.id
    ),
    last_updated = CURRENT_TIMESTAMP
    WHERE id IN (
        SELECT ri.ingredient_id
        FROM recipe_ingredients ri
        WHERE ri.menu_item_id = NEW.menu_item_id
    );
END;
```

#### 2. Customer Analytics Update Trigger
```sql
CREATE TRIGGER update_customer_analytics
AFTER INSERT ON orders
WHEN NEW.customer_phone IS NOT NULL
BEGIN
    INSERT OR REPLACE INTO customer_analytics (
        customer_phone, total_orders, total_spent, last_visit
    )
    VALUES (
        NEW.customer_phone,
        COALESCE((SELECT total_orders FROM customer_analytics 
                 WHERE customer_phone = NEW.customer_phone), 0) + 1,
        COALESCE((SELECT total_spent FROM customer_analytics 
                 WHERE customer_phone = NEW.customer_phone), 0) + NEW.total_amount,
        NEW.created_at
    );
END;
```

### Database Views

#### 1. Order Summary View
```sql
CREATE VIEW order_summary AS
SELECT 
    o.id,
    o.order_number,
    o.customer_name,
    o.table_number,
    o.total_amount,
    o.created_at,
    COUNT(oi.id) as item_count,
    GROUP_CONCAT(mi.name, ', ') as items
FROM orders o
LEFT JOIN order_items oi ON o.id = oi.order_id
LEFT JOIN menu_items mi ON oi.menu_item_id = mi.id
GROUP BY o.id;
```

#### 2. Low Stock Alert View
```sql
CREATE VIEW low_stock_alerts AS
SELECT 
    ingredient_name,
    current_stock,
    minimum_stock,
    unit,
    supplier,
    (minimum_stock - current_stock) as shortage,
    CASE 
        WHEN current_stock <= 0 THEN 'Out of Stock'
        WHEN current_stock <= minimum_stock * 0.5 THEN 'Critical'
        WHEN current_stock <= minimum_stock THEN 'Low'
        ELSE 'Good'
    END as status
FROM inventory
WHERE current_stock <= minimum_stock
ORDER BY (current_stock / minimum_stock);
```

### Performance Optimization

#### 1. Indexing Strategy
```sql
-- Primary indexes for frequent queries
CREATE INDEX idx_orders_date_status ON orders(created_at, order_status);
CREATE INDEX idx_order_items_menu ON order_items(menu_item_id, order_id);
CREATE INDEX idx_customer_phone ON customer_analytics(customer_phone);

-- Composite indexes for analytics queries
CREATE INDEX idx_orders_date_amount ON orders(created_at, total_amount);
CREATE INDEX idx_menu_category_available ON menu_items(category, is_available);
```

#### 2. Query Optimization
- Use EXPLAIN QUERY PLAN for complex queries
- Avoid SELECT * in production queries
- Use appropriate JOINs instead of subqueries where possible
- Implement pagination for large result sets

### Data Migration Strategy

#### 1. Version Control
```sql
CREATE TABLE schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);
```

#### 2. Migration Scripts
- Incremental schema updates
- Data transformation scripts
- Rollback procedures
- Testing on copy of production data

### Backup and Recovery

#### 1. Backup Strategy
- Daily full database backup
- Transaction log backup every hour
- Point-in-time recovery capability
- Offsite backup storage

#### 2. Recovery Procedures
- Automated backup verification
- Recovery time objective: 1 hour
- Recovery point objective: 15 minutes
- Disaster recovery testing

This database design provides a robust foundation for the restaurant billing system with proper normalization, integrity constraints, and performance optimization.