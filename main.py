import sqlite3
import time
import threading
from fastapi import FastAPI
import uvicorn

app = FastAPI()
DB_NAME = "instamart.db"

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS price_drops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT,
            old_price REAL,
            new_price REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# --- THE SCANNER (Runs every 60s) ---
def scanner_logic():
    while True:
        print("🔍 Scanning Instamart for price drops...")
        
        # MOCK DATA: In a real app, you'd use 'requests' to fetch Swiggy's API/HTML
        mock_items = [
            {"name": "Bread", "mrp": 50, "current": 40},
            {"name": "Butter", "mrp": 500, "current": 450},
            {"name": "Milk", "mrp": 30, "current": 30} # No drop here
        ]

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        for item in mock_items:
            if item['current'] < item['mrp']:
                # Save to DB if price is lower than MRP
                cursor.execute(
                    "INSERT INTO price_drops (item_name, old_price, new_price) VALUES (?, ?, ?)",
                    (item['name'], item['mrp'], item['current'])
                )
        
        conn.commit()
        conn.close()
        time.sleep(60)

# --- THE WEB API ---
@app.get("/deals")
def get_deals():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM price_drops ORDER BY timestamp DESC LIMIT 10")
    rows = cursor.fetchall()
    conn.close()
    
    return [{"id": r[0], "item": r[1], "old": r[2], "new": r[3], "time": r[4]} for r in rows]

if __name__ == "__main__":
    init_db()
    # Start the scanner thread so it doesn't block the API
    threading.Thread(target=scanner_logic, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=8000)