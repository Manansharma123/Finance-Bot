import uvicorn
import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8006))  # Changed from 8005 to 8006
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)