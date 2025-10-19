import time
import pandas as pd
from datetime import datetime
import os

class RealTimeUpdater:
    def __init__(self):
        self.last_update = datetime.now()
    
    def check_for_updates(self):
        """Check if data file has been updated recently"""
        try:
            if os.path.exists('data/analyzed_leads.csv'):
                file_time = datetime.fromtimestamp(os.path.getmtime('data/analyzed_leads.csv'))
                return file_time > self.last_update
            return False
        except Exception as e:
            print(f"Update check error: {e}")
            return False
    
    def get_last_update_time(self):
        """Get human-readable last update time"""
        try:
            if os.path.exists('data/analyzed_leads.csv'):
                file_time = datetime.fromtimestamp(os.path.getmtime('data/analyzed_leads.csv'))
                return file_time.strftime("%Y-%m-%d %H:%M:%S")
        except:
            pass
        return "Never"
    
    def get_data_freshness(self):
        """Get how fresh the data is"""
        try:
            if os.path.exists('data/analyzed_leads.csv'):
                file_time = datetime.fromtimestamp(os.path.getmtime('data/analyzed_leads.csv'))
                time_diff = datetime.now() - file_time
                
                if time_diff.total_seconds() < 300:  # 5 minutes
                    return "🟢 Very Fresh"
                elif time_diff.total_seconds() < 1800:  # 30 minutes
                    return "🟡 Recent"
                elif time_diff.total_seconds() < 7200:  # 2 hours
                    return "🟠 Stale"
                else:
                    return "🔴 Outdated"
            return "⚪ No Data"
        except:
            return "⚪ Unknown"

if __name__ == "__main__":
    updater = RealTimeUpdater()
    print(f"Last update: {updater.get_last_update_time()}")
    print(f"Data freshness: {updater.get_data_freshness()}")