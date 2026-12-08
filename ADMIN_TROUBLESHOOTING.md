# 🔧 Admin Panel Troubleshooting Guide

## ✅ Quick Checklist

Before troubleshooting, verify:
- [ ] Server is running on port 5000
- [ ] You're accessing http://127.0.0.1:5000/admin
- [ ] Browser is Chrome, Firefox, or Edge (latest version)
- [ ] No browser extensions blocking scripts

## Common Issues & Solutions

### 1. Charts Not Visible

**Symptoms**: Empty white boxes where charts should be

**Solutions**:
```
A. Hard Refresh
   - Press Ctrl+F5 (Windows) or Cmd+Shift+R (Mac)
   - This clears cache and reloads everything

B. Check Console
   - Press F12 to open Developer Tools
   - Click "Console" tab
   - Look for red error messages
   - If you see "Chart is not defined", Chart.js didn't load

C. Verify Chart.js
   - In Console, type: typeof Chart
   - Should return "function"
   - If "undefined", Chart.js failed to load

D. Check Network
   - In Developer Tools, click "Network" tab
   - Refresh page
   - Look for "chart.js" in the list
   - Should show status 200 (green)
```

### 2. No Data Showing

**Symptoms**: Stats show 0, tables are empty

**Solutions**:
```
A. Check Database
   - Ensure database has data
   - Run: python add_sample_data.py
   - This adds 50 sample orders

B. Check API Responses
   - Open Developer Tools (F12)
   - Go to Network tab
   - Refresh page
   - Click on API calls (like /api/reports/sales)
   - Check "Response" tab
   - Should see JSON data

C. Verify Server
   - Check terminal/command prompt
   - Should see "Running on http://127.0.0.1:5000"
   - No error messages
```

### 3. Page Loads Slowly

**Symptoms**: Takes long time to show data

**Solutions**:
```
A. Database Size
   - Large database = slower queries
   - Normal for 1000+ orders

B. Network Tab
   - Check which API calls are slow
   - Most should complete in < 1 second

C. Reduce Auto-Refresh
   - Edit admin_panel.html
   - Find: setInterval(loadAllData, 60000)
   - Change 60000 to 120000 (2 minutes)
```

### 4. Styling Looks Broken

**Symptoms**: Layout is messy, colors wrong

**Solutions**:
```
A. Clear Browser Cache
   - Settings → Privacy → Clear browsing data
   - Select "Cached images and files"
   - Clear data

B. Check CSS Loading
   - F12 → Network tab
   - Look for style.css
   - Should load successfully (status 200)

C. Disable Browser Extensions
   - Ad blockers can break styling
   - Try in Incognito/Private mode
```

### 5. Refresh Button Not Working

**Symptoms**: Clicking refresh does nothing

**Solutions**:
```
A. Check Console for Errors
   - F12 → Console
   - Click refresh button
   - Look for error messages

B. JavaScript Enabled
   - Ensure JavaScript is enabled in browser
   - Settings → Site settings → JavaScript → Allowed

C. Try Manual Refresh
   - Just press F5 or Ctrl+R
   - Should reload entire page
```

## Advanced Debugging

### Check API Endpoints Manually

Open these URLs in browser to test:

1. **Sales Data**:
   ```
   http://127.0.0.1:5000/api/reports/sales?period=today
   ```
   Should return JSON with orders

2. **Chart Data**:
   ```
   http://127.0.0.1:5000/api/reports/chart_data?type=sales&period=daily
   ```
   Should return JSON with dates and amounts

3. **Staff Data**:
   ```
   http://127.0.0.1:5000/api/staff
   ```
   Should return JSON with staff list

4. **Inventory Alerts**:
   ```
   http://127.0.0.1:5000/api/low_stock_alerts
   ```
   Should return JSON array

### Console Commands for Testing

Open browser console (F12) and try:

```javascript
// Test if Chart.js is loaded
console.log(typeof Chart);
// Should print: "function"

// Test if jQuery is loaded (if used)
console.log(typeof $);
// Should print: "function"

// Manually trigger data load
loadAllData();
// Should fetch and display data

// Check if charts exist
console.log(salesChart, itemsChart);
// Should show chart objects
```

### Server-Side Debugging

In terminal/command prompt:

```bash
# Check if server is running
# Should see output like:
# * Running on http://127.0.0.1:5000

# Check for errors
# Look for lines starting with "Error:" or "Exception:"

# Restart server if needed
# Press Ctrl+C to stop
# Then run: python backend/app.py
```

## Still Having Issues?

### Collect This Information:

1. **Browser & Version**:
   - Chrome 120, Firefox 121, etc.

2. **Console Errors**:
   - Copy any red error messages from F12 Console

3. **Network Errors**:
   - Check F12 Network tab for failed requests (red)

4. **Server Logs**:
   - Copy last 20 lines from terminal

5. **What You See**:
   - Take a screenshot of the admin panel

### Quick Fixes to Try:

```
1. Restart Everything
   - Close browser completely
   - Stop server (Ctrl+C)
   - Start server: python backend/app.py
   - Open fresh browser window
   - Go to http://127.0.0.1:5000/admin

2. Try Different Browser
   - If using Chrome, try Firefox
   - If using Firefox, try Chrome

3. Check Firewall
   - Ensure port 5000 is not blocked
   - Try http://localhost:5000/admin instead

4. Verify Python Packages
   - Run: pip list
   - Ensure Flask, SQLAlchemy installed

5. Re-initialize Database
   - Run: python backend/init_db.py
   - Run: python add_sample_data.py
```

## Success Indicators

You'll know everything is working when you see:

✅ Page loads in < 3 seconds
✅ All 4 stat cards show numbers (not 0)
✅ Recent orders table has rows
✅ Two charts are visible and animated
✅ 8 quick access cards are displayed
✅ System status shows "Connected" and "Running"
✅ No errors in browser console
✅ Clicking refresh button updates data

---

**If all else fails, the admin_panel.html template is working correctly. The issue is likely with data, API, or browser cache.**
