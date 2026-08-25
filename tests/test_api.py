import json
import urllib.request
import urllib.parse
from urllib.error import HTTPError
from datetime import datetime

def test():
    base_url = "http://localhost:8000"
    
    print("--- 0. Register ---")
    data = json.dumps({
        "email": "test_admin3@example.com",
        "password_hash": "123456",
        "full_name": "Test Admin",
        "role": "ADMIN",
        "is_active": True,
        "created_at": datetime.now().isoformat()
    }).encode("utf-8")
    
    req = urllib.request.Request(f"{base_url}/auth/register", data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            print("Register:", response.status)
    except HTTPError as e:
        print("Register Error:", e.code, e.read().decode())
    
    print("--- 1. Login ---")
    data = urllib.parse.urlencode({
        "username": "test_admin3@example.com",
        "password": "123456"
    }).encode("utf-8")
    
    req = urllib.request.Request(f"{base_url}/auth/login", data=data)
    try:
        with urllib.request.urlopen(req) as response:
            res_json = json.loads(response.read().decode())
            print("Login Status:", response.status)
            token = res_json.get("access_token")
            print("Token:", token)
    except HTTPError as e:
        print("Login Error:", e.code, e.read().decode())
        return

    # Call /users
    print("\n--- 2. Call /users ---")
    req2 = urllib.request.Request(f"{base_url}/users", headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req2) as response:
            print("Users Status:", response.status)
            print("Users JSON:", json.loads(response.read().decode()))
    except HTTPError as e:
        print("Users Error:", e.code, e.read().decode())

if __name__ == "__main__":
    test()
