import pandas as pd
from datetime import datetime
import os

LOG_FILE = "logs/activity_log.csv"

def log_action(user, action, details):
    log = {
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "User": user,
        "Action": action,
        "Details": details
    }

    if os.path.exists(LOG_FILE):
        df = pd.read_csv(LOG_FILE)
        df = pd.concat([df, pd.DataFrame([log])], ignore_index=True)
    else:
        df = pd.DataFrame([log])

    df.to_csv(LOG_FILE, index=False)