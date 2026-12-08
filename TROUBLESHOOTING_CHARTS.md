# Troubleshooting Charts Display Issue

## Issue
Charts are showing empty containers but not rendering the actual visualizations.

## What I've Done

### 1. ✅ Added Sample Data
- Added 50 sample orders to the database
- Orders span the last 7 days
- Include various payment methods (Cash, Card, UPI, Wallet)
- Different times throughout the day (9 AM - 10 PM)

### 2. ✅ Fixed Initialization Timing
- Updated all analytics scripts to wait 2 seconds after page load
- Ensures DOM is fully ready and Chart.js is loaded

### 3. ✅ Verified Chart.js is Loaded
- Chart.js CDN is included in base.html
- Version: Latest from CDN

## How to Test

### Step 1: Clear Browser Cache
1. Press `Ctrl + Shift + Delete`
2. Clear cached images and files
3. Close and reopen browser

### Step 2: Check Browser Console
1. Open browser (Chrome/Edge/Firefox)
2. Press `F12` to open Developer Tools
3. Go to "Console" tab
4. Navigate to: http://127.0.0.1:5000/billing
5. Wait 2-3 seconds
6. Look for any errors in red

### Step 3: Check Network Tab
1. In Developer Tools, go to "Network" tab
2. Refresh the page
3. Look for:
   - `chart.js` - should load successfully (status 200)
   - API calls to `/api/reports/sales` - should return data
   - API calls to `/api/reports/chart_data` - should return data

### Step 4: Manual Test
Open browser console and run:
```javascript
// Test if Chart.js is loaded
console.log(typeof Chart);  // Should print "function"

// Test if canvas elements exist
console.log(document.getElementById('billing-payment-chart'));  // Should show canvas element

// Manually trigger analytics
if (typeof initBillingAnalytics === 'function') {
    initBillingAnalytics();
}
```

## Common Issues & Solutions

### Issue 1: Chart.js Not Loading
**Symptom:** Console shows "Chart is not defined"
**Solution:** 
- Check internet connection
- Try different CDN: `https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js`

### Issue 2: No Data from API
**Symptom:** Charts show but are empty
**Solution:**
- Run `python add_sample_data.py` again
- Check API endpoints manually:
  - http://127.0.0.1:5000/api/reports/sales?period=today
  - http://127.0.0.1:5000/api/reports/chart_data?type=items

### Issue 3: Canvas Not Found
**Symptom:** Console shows "Cannot read property 'getContext' of null"
**Solution:**
- Scroll down on the page to ensure analytics section is loaded
- Check if analytics section HTML is present in page source

### Issue 4: JavaScript Errors
**Symptom:** Red errors in console
**Solution:**
- Note the error message
- Check if it's related to:
  - Missing API endpoint
  - Data format mismatch
  - Chart configuration error

## Quick Fix: Force Reload Charts

Add this to browser console on any page:
```javascript
// Force reload all charts
setTimeout(function() {
    if (typeof initBillingAnalytics === 'function') initBillingAnalytics();
    if (typeof initInventoryAnalytics === 'function') initInventoryAnalytics();
    if (typeof initStaffAnalytics === 'function') initStaffAnalytics();
    if (typeof initFeedbackAnalytics === 'function') initFeedbackAnalytics();
}, 3000);
```

## Verify Data Exists

Run this in Python to check if data was added:
```python
import sqlite3
conn = sqlite3.connect('backend/database/restaurant.db')
cursor = conn.cursor()

# Check orders
cursor.execute('SELECT COUNT(*) FROM orders')
print(f"Total orders: {cursor.fetchone()[0]}")

# Check recent orders
cursor.execute('SELECT order_number, total_amount, payment_method, created_at FROM orders ORDER BY created_at DESC LIMIT 5')
for row in cursor.fetchall():
    print(row)

conn.close()
```

## Expected Behavior

When working correctly:
1. Page loads
2. After 2 seconds, you see console messages like:
   - "Loading billing analytics..."
   - API calls in Network tab
3. Charts animate into view
4. Hovering over charts shows tooltips with data

## Next Steps if Still Not Working

1. **Take a screenshot** of:
   - The page showing empty chart containers
   - Browser console (F12 → Console tab)
   - Network tab showing API calls

2. **Check these specific things:**
   - Is Chart.js loaded? (Check Network tab)
   - Are API endpoints returning data? (Check Network tab → Response)
   - Are there JavaScript errors? (Check Console tab)

3. **Try a different browser:**
   - Chrome
   - Firefox
   - Edge

4. **Restart everything:**
   ```
   # Stop server
   # Clear browser cache completely
   # Restart server
   # Open browser in incognito/private mode
   # Navigate to page
   ```

## Contact Information

If charts still don't show after trying all above:
1. Share screenshot of browser console
2. Share screenshot of Network tab
3. Share any error messages
4. Mention which browser and version you're using
