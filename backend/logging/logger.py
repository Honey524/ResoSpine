import datetime
import json

LOG_FILE = "backend/logging/predictions.log"

def log_prediction(data):
    entry = {
        "timestamp": str(datetime.datetime.now()),
        **data
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")
