from src.core.db_manager import DatabaseManager
import os

def run_lab():
    print("💾 LAB 05: SECURE DB ABSTRACTION")
    print("================================")
    
    # 1. Initialize
    db_path = r"c:\Hipnosis\storage\test_lab05.db"
    # Clean up prev run
    if os.path.exists(db_path):
        os.remove(db_path)
        
    db = DatabaseManager(db_path)
    print(f"   Connecting to {db_path}...")
    db.connect(key="architectural_secret_key")
    print("   [OK] Connection & Schema Init")
    
    # 2. Create User
    print("\n   Creating User 'Test Subject 1'...")
    user_id = db.create_user("Test Subject 1", ["anxiety", "insomnia"])
    print(f"   [OK] Created User ID: {user_id}")
    
    # 3. Retrieve User
    print("\n   Retrieving User...")
    u = db.get_user(user_id)
    print(f"   [OK] Retrieved: {u['name']} | Flags: {u['clinical_flags']}")
    
    # 4. Log Session
    print("\n   Logging Session...")
    sess_id = db.log_session(user_id, "/storage/sessions/s1.wav", {"duration": 300, "type": "theta"})
    print(f"   [OK] Session Logged ID: {sess_id}")
    
    db.close()
    
    # Cleanup
    # os.remove(db_path) 
    print("\n✅ DB ABSTRACTION LAYER FUNCTIONAL")

if __name__ == "__main__":
    run_lab()
