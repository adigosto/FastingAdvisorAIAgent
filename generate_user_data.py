import json
import random
from datetime import datetime, timedelta

MEMORY_FILE = 'c:\\Users\\User\\Desktop\\fasting_advisor\\memory.json'

def generate_data():
    with open(MEMORY_FILE, 'r') as f:
        data = json.load(f)

    # User's reference entry (the last one)
    ref_entry = data[-1]
    
    # Start date: Today (User's system time is 2026-01-07)
    start_date = datetime(2026, 1, 7) 

    new_entries = []
    
    # Base values from reference
    base_weight = ref_entry.get('weight', 111.0)
    base_cal = ref_entry.get('calories', 2550.0)
    base_fast = ref_entry.get('fastingHours', 18.0)
    
    print(f"Generating 20 entries based on Weight: {base_weight}, Cals: {base_cal}, Fasting: {base_fast}")

    for i in range(20):
        # Date increment
        current_date_obj = start_date + timedelta(days=i)
        # Convert to millisecond timestamp
        timestamp = int(current_date_obj.timestamp() * 1000)

        # Generate slight variations
        # Weight: +/- 0.3 kg variation, trending slightly down
        weight_variation = random.uniform(-0.2, 0.1) 
        new_weight = round(base_weight + weight_variation - (i * 0.05), 2) # Slight downward trend
        
        # Calories: +/- 100
        new_cals = round(base_cal + random.uniform(-100, 100), 0)
        
        # Fasting: +/- 1 hour
        new_fast = round(base_fast + random.uniform(-0.5, 0.5), 1)

        entry = {
            "date": timestamp,
            "fastingHours": new_fast,
            "calories": new_cals,
            "weight": new_weight,
            "sleepQuality": ref_entry.get('sleepQuality', 7) + random.randint(-1, 1),
            "hungerMorning": max(1, min(10, ref_entry.get('hungerMorning', 5) + random.randint(-1, 1))),
            "hungerEvening": max(1, min(10, ref_entry.get('hungerEvening', 5) + random.randint(-1, 1))),
            "energyLevel": max(1, min(10, ref_entry.get('energyLevel', 5) + random.randint(-1, 1))),
            "trainingIntensity": ref_entry.get('trainingIntensity', 0), # Keep same
            "weightChange": round(weight_variation, 2),
            "reward": ref_entry.get('reward', 10.0), # Simplify reward logic for now
            "context": "generated_continuation"
        }
        
        # Clamp 1-10 scales
        entry['sleepQuality'] = max(1, min(10, entry['sleepQuality']))

        new_entries.append(entry)

    # Append to data
    data.extend(new_entries)

    with open(MEMORY_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"Successfully added {len(new_entries)} entries to {MEMORY_FILE}")

if __name__ == "__main__":
    generate_data()
