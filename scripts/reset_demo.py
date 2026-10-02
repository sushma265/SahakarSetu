import os
import sqlite3
import shutil
import sys
os.environ.pop("DATABASE_URL", None)
sys.path.append(os.path.abspath('.'))

def reset_db(db_path):
    if os.path.exists(db_path):
        os.remove(db_path)
    print(f"Deleted {db_path}")

def reset():
    print("Resetting databases...")
    reset_db('services/cloud/cloud_data.db')
    reset_db('services/hub/hub_data.db')
    
    print("Re-initializing schema and seeding data...")
    from services.cloud.db import init_db as init_cloud
    from services.hub.db import init_db as init_hub
    
    init_cloud()
    init_hub()
    
    # Run the seed script
    from scripts.seed_demo import seed
    seed()
    
    print("Reset and reseed complete.")

if __name__ == "__main__":
    reset()
