import uvicorn
import os

if __name__ == "__main__":
    # Ensure dependencies are installed
    # (In production assuming they are, dev we assume venv is active)
    print("Starting Voice Analysis Module Server...")
    print("Access the test client at http://127.0.0.1:8000/static/index.html")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
