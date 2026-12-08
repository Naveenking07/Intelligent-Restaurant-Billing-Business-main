import requests
import time

print("Testing QR Menu API...")
time.sleep(1)

try:
    response = requests.get("http://localhost:5000/api/generate_menu_qr")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Success: {data.get('success')}")
        if data.get('success'):
            print(f"QR Size: {data.get('size')}")
            print(f"URL: {data.get('url')}")
            qr_data = data.get('qr_code', '')
            print(f"QR Data Length: {len(qr_data)}")
            print(f"QR Data Preview: {qr_data[:100]}...")
        else:
            print(f"Error: {data.get('error')}")
    else:
        print(f"HTTP Error: {response.text}")
        
except Exception as e:
    print(f"Request failed: {e}")