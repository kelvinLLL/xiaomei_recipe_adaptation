import requests
import sys

def test_endpoints():
    base_url = "http://127.0.0.1:8000"
    
    print("Testing Root Redirect...")
    try:
        r = requests.get(base_url, allow_redirects=True)
        print(f"Root status: {r.status_code}")
        if r.status_code == 200 and "XiaoMei Recipe Studio" in r.text:
            print("[OK] Static Frontend is serving.")
        else:
            print("[FAIL] Root did not return expected HTML.")
    except Exception as e:
        print(f"[FAIL] Connection failed: {e}")
        return

    print("\nTesting Parse Endpoint...")
    try:
        r = requests.post(f"{base_url}/api/parse_recipe", json={"text": "test"})
        print(f"Parse status: {r.status_code}")
        if r.status_code == 200:
            print("[OK] Parse Endpoint OK")
            print(r.json())
        else:
            print(f"[FAIL] Parse Endpoint Failed: {r.text}")
    except Exception as e:
        print(f"[FAIL] Connection failed: {e}")

if __name__ == "__main__":
    test_endpoints()
