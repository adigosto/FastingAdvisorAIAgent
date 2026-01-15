import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_analyze():
    print("Testing /api/analyze...")
    data = {
        "fastingHours": 16,
        "meals": [{"protein": 30, "carbs": 50, "fats": 20}],
        "hungerMorning": 5,
        "hungerEvening": 5,
        "energyLevel": 5,
        "trainingIntensity": 0,
        "weightChange": 0
    }
    try:
        response = requests.post(f"{BASE_URL}/analyze", json=data)
        if response.status_code == 200:
            print("SUCCESS: Analyze endpoint returned 200")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"FAILURE: Analyze endpoint returned {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"ERROR: Could not connect to server. Is it running? {e}")

def test_learn():
    print("\nTesting /api/learn...")
    data = {
        "fastingHours": 16,
        "meals": [],
        "hungerMorning": 5,
        "hungerEvening": 5,
        "energyLevel": 8,
        "trainingIntensity": 0,
        "weightChange": -0.2
    }
    try:
        response = requests.post(f"{BASE_URL}/learn", json=data)
        if response.status_code == 200:
            print("SUCCESS: Learn endpoint returned 200")
        else:
            print(f"FAILURE: Learn endpoint returned {response.status_code}")
    except Exception as e:
        print(f"ERROR: Could not connect to server. {e}")

def test_memory():
    print("\nTesting /api/memory...")
    try:
        response = requests.get(f"{BASE_URL}/memory")
        if response.status_code == 200:
            print("SUCCESS: Memory endpoint returned 200")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"FAILURE: Memory endpoint returned {response.status_code}")
    except Exception as e:
        print(f"ERROR: Could not connect to server. {e}")

if __name__ == "__main__":
    test_analyze()
    test_learn()
    test_memory()
