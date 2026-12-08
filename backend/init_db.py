#!/usr/bin/env python3
"""
Database Initialization Script
Intelligent Restaurant Billing & Business Optimization System
"""

import sys
import os

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.database import init_db

if __name__ == "__main__":
    print("Initializing Restaurant Billing System Database...")
    print("=" * 50)
    
    try:
        init_db()
        print("\n✅ Database initialized successfully!")
        print("\nDatabase includes:")
        print("• Menu items with sample data")
        print("• Inventory with sample ingredients")
        print("• All required tables and relationships")
        print("\nYou can now run the application with: python app.py")
        
    except Exception as e:
        print(f"\n❌ Error initializing database: {str(e)}")
        sys.exit(1)