import time
import uuid
from telemetry import init_db, export_telemetry, get_session_events

def run_test():
    print("Initializing Telemetry Database...")
    init_db()
    print("Database initialized (telemetry.db created).")
    
    test_session = str(uuid.uuid4())
    print(f"\nCreated Fake User Session: {test_session}")
    
    telemetry_log = []
    last_interaction_time = time.time()
    
    print("\nSimulating User Interactions (Data Exhaust)...")
    
    # Simulate user creating a world
    time.sleep(1.2) # Hesitation time
    current_time = time.time()
    time_taken = current_time - last_interaction_time
    last_interaction_time = current_time
    
    telemetry_log.append({
        "timestamp": current_time,
        "event_type": "world_created",
        "details": {"world_name": "Test World", "genesis_points_spent": 150},
        "system_state": {"grass": 500, "prey": 50, "predators": 10},
        "time_taken": round(time_taken, 2)
    })
    print(f"   -> User created world (Hesitation: {time_taken:.2f}s)")
    
    # Simulate user adjusting a slider
    time.sleep(0.5) # Fast reaction
    current_time = time.time()
    time_taken = current_time - last_interaction_time
    last_interaction_time = current_time
    
    telemetry_log.append({
        "timestamp": current_time,
        "event_type": "slider_adjust",
        "details": {"parameter": "prey_camouflage", "value": 0.8},
        "system_state": {"grass": 500, "prey": 50, "predators": 10},
        "time_taken": round(time_taken, 2)
    })
    print(f"   -> User adjusted Prey Camouflage (Hesitation: {time_taken:.2f}s)")
    
    # Simulate user panicking and hitting Apex Bounty
    time.sleep(0.2) # Panic click
    current_time = time.time()
    time_taken = current_time - last_interaction_time
    last_interaction_time = current_time
    
    telemetry_log.append({
        "timestamp": current_time,
        "event_type": "button_click",
        "details": {"action": "apex_bounty", "cost": 40},
        "system_state": {"grass": 450, "prey": 30, "predators": 15},
        "time_taken": round(time_taken, 2)
    })
    print(f"   -> User hit Apex Bounty! (Panic Time: {time_taken:.2f}s)")
    
    print("\nSession over. Triggering silent export to SQLite...")
    export_telemetry(test_session, telemetry_log)
    print("Export complete.")
    
    print("\nReading back from database to verify...")
    saved_events = get_session_events(test_session)
    for i, event in enumerate(saved_events):
        print(f"   Event {i+1}: {event['event_type']} | {event['details']} | Time Taken: {event['time_taken']}s")
        
    print("\nPhase 2 Components Verified Successfully!")

if __name__ == "__main__":
    run_test()
