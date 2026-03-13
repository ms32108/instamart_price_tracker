from fastapi import FastAPI
import uvicorn
import threading
import time

app = FastAPI()
LATEST_DEALS = []

def background_scanner():
    global LATEST_DEALS
    while True:
        print("Scanning Instamart for price drops...")
        # Call the scraper function
        # LATEST_DEALS = check_instamart_prices()
        time.sleep(60) # Scan every 1 minute

@app.get("/")
def get_deals():
    return {"status": "Live", "deals": LATEST_DEALS}

if __name__ == "__main__":
    # Start the scanner in a separate thread so it doesn't block the web server
    threading.Thread(target=background_scanner, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=8000)