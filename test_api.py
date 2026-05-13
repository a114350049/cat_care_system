"""
Cat Care System - API Self-Test Script
Run: py test_api.py
"""
# -*- coding: utf-8 -*-

import requests
import sys
from datetime import date, datetime

BASE_URL = "http://localhost:5000/api/v1"

results = []

def check(name, condition, detail=""):
    status = "[PASS]" if condition else "[FAIL]"
    results.append((condition, name, detail))
    suffix = f" ({detail})" if detail else ""
    print(f"  {status} {name}{suffix}")
    return condition

def section(title):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print(f"{'='*55}")

def api(method, path, token=None, **kwargs):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        resp = requests.request(
            method, f"{BASE_URL}{path}",
            headers=headers, timeout=10, **kwargs
        )
        return resp
    except requests.exceptions.ConnectionError:
        return None

# ──────────────────────────────────────────────
# 1. Backend Health Check
# ──────────────────────────────────────────────
section("1. Backend Health Check")

resp = api("GET", "/health")
if resp is None:
    print("\n[ERROR] Backend is not running!")
    print("  Please run: cd backend && py run.py")
    sys.exit(1)

check("Backend reachable", resp is not None, f"status={resp.status_code}")
check("Status is healthy", resp.json().get("status") == "healthy")

# ──────────────────────────────────────────────
# 2. User Authentication
# ──────────────────────────────────────────────
section("2. User Authentication")

TS = datetime.now().strftime('%H%M%S')
TEST_USER  = f"tester_{TS}"
TEST_EMAIL = f"tester_{TS}@test.com"
TEST_PASS  = "Test1234!"

# 2-1 Register
resp = api("POST", "/auth/register", json={
    "username": TEST_USER,
    "email": TEST_EMAIL,
    "password": TEST_PASS
})
check("Register new user", resp.status_code == 201, f"status={resp.status_code}")
check("Response success=true", resp.json().get("success") is True)
check("Response contains user data", "id" in resp.json().get("data", {}))

# 2-2 Duplicate register should fail
resp2 = api("POST", "/auth/register", json={
    "username": TEST_USER, "email": TEST_EMAIL, "password": TEST_PASS
})
check("Duplicate register -> 400", resp2.status_code == 400, f"status={resp2.status_code}")

# 2-3 Login
resp = api("POST", "/auth/login", json={"username": TEST_USER, "password": TEST_PASS})
check("Login success", resp.status_code == 200, f"status={resp.status_code}")
check("Response contains token", "token" in resp.json().get("data", {}))
TOKEN = resp.json().get("data", {}).get("token", "")

# 2-4 Wrong password should fail
resp = api("POST", "/auth/login", json={"username": TEST_USER, "password": "wrongpass"})
check("Wrong password -> 401", resp.status_code == 401, f"status={resp.status_code}")

# 2-5 No token should fail
resp = api("GET", "/cats")
check("No token -> 401", resp.status_code == 401, f"status={resp.status_code}")

# ──────────────────────────────────────────────
# 3. Cat CRUD
# ──────────────────────────────────────────────
section("3. Cat CRUD")

# 3-1 Create cat
resp = api("POST", "/cats", token=TOKEN, json={
    "name": "Test Kitty",
    "breed": "Mixed (Mixed breed)",
    "gender": "M",
    "birth_date": "2022-03-15",
    "weight": 4.5,
    "color": "Orange",
    "health_conditions": "Neutered"
})
check("Create cat", resp.status_code == 201, f"status={resp.status_code}")
check("Response contains cat id", "id" in resp.json().get("data", {}))
CAT_ID = resp.json().get("data", {}).get("id")

# 3-2 List cats
resp = api("GET", "/cats", token=TOKEN)
check("List cats", resp.status_code == 200, f"status={resp.status_code}")
check("List contains new cat", any(c.get("id") == CAT_ID for c in resp.json().get("data", [])))

# 3-3 Get single cat
resp = api("GET", f"/cats/{CAT_ID}", token=TOKEN)
check("Get single cat", resp.status_code == 200, f"status={resp.status_code}")
check("Name is correct", resp.json().get("data", {}).get("name") == "Test Kitty")

# 3-4 Update cat
resp = api("PUT", f"/cats/{CAT_ID}", token=TOKEN, json={"weight": 5.0, "color": "Orange-White"})
check("Update cat", resp.status_code == 200, f"status={resp.status_code}")
check("Weight updated", resp.json().get("data", {}).get("weight") == 5.0)

# 3-5 Empty name should fail
resp = api("POST", "/cats", token=TOKEN, json={"name": ""})
check("Empty name -> 400", resp.status_code == 400, f"status={resp.status_code}")

# ──────────────────────────────────────────────
# 4. Feeding Records
# ──────────────────────────────────────────────
section("4. Feeding Records")

TODAY = date.today().strftime("%Y-%m-%d")

# 4-1 Add feeding record 1
resp = api("POST", "/feeding-records", token=TOKEN, json={
    "cat_id": CAT_ID,
    "feeding_date": TODAY,
    "feeding_time": "08:00:00",
    "food_type": "wet",
    "amount_grams": 80,
    "food_brand": "Hills",
    "notes": "Breakfast"
})
check("Add feeding record (breakfast)", resp.status_code == 201, f"status={resp.status_code}")
check("Response contains record id", "id" in resp.json().get("data", {}))
RECORD_ID = resp.json().get("data", {}).get("id")

# 4-2 Add feeding record 2
resp = api("POST", "/feeding-records", token=TOKEN, json={
    "cat_id": CAT_ID,
    "feeding_date": TODAY,
    "feeding_time": "18:00:00",
    "food_type": "dry",
    "amount_grams": 60,
    "notes": "Dinner"
})
check("Add feeding record (dinner)", resp.status_code == 201, f"status={resp.status_code}")

# 4-3 Query feeding records
resp = api("GET", "/feeding-records", token=TOKEN, params={"cat_id": CAT_ID})
check("Query feeding records", resp.status_code == 200, f"status={resp.status_code}")
check("Record count >= 2", len(resp.json().get("data", [])) >= 2,
      f"count={len(resp.json().get('data', []))}")

# 4-4 Date filter query
resp = api("GET", "/feeding-records", token=TOKEN, params={
    "cat_id": CAT_ID, "start_date": TODAY, "end_date": TODAY
})
check("Date filter query", resp.status_code == 200, f"status={resp.status_code}")

# 4-5 Amount over limit should fail
resp = api("POST", "/feeding-records", token=TOKEN, json={
    "cat_id": CAT_ID,
    "feeding_date": TODAY,
    "feeding_time": "12:00:00",
    "food_type": "wet",
    "amount_grams": 9999
})
check("Amount over limit -> 400", resp.status_code == 400, f"status={resp.status_code}")

# ──────────────────────────────────────────────
# 5. Health Metrics & Assessment
# ──────────────────────────────────────────────
section("5. Health Metrics & Assessment")

# 5-1 Get health metrics
resp = api("GET", f"/health/metrics/{CAT_ID}", token=TOKEN, params={"date": TODAY})
check("Get health metrics", resp.status_code == 200, f"status={resp.status_code}")
metrics = resp.json().get("data", {})
check("Daily intake has value", metrics.get("daily_intake_grams") is not None,
      f"intake={metrics.get('daily_intake_grams')}g")
check("Feeding frequency = 2", metrics.get("feeding_frequency") == 2,
      f"frequency={metrics.get('feeding_frequency')}")

# 5-2 Get health assessment
resp = api("GET", f"/health/assessment/{CAT_ID}", token=TOKEN, params={"date": TODAY})
check("Get health assessment", resp.status_code == 200, f"status={resp.status_code}")
assessment = resp.json().get("data", {})
check("Assessment has risk level", assessment.get("risk_level") is not None,
      f"level={assessment.get('risk_level')}")
check("Assessment has recommendations", assessment.get("recommendations") is not None)

# 5-3 Get health trend
resp = api("GET", f"/health/trend/{CAT_ID}", token=TOKEN, params={"days": 7})
check("Get health trend (7 days)", resp.status_code == 200, f"status={resp.status_code}")

# ──────────────────────────────────────────────
# 6. Daily Commentary
# ──────────────────────────────────────────────
section("6. Daily Commentary")

# 6-1 Generate commentary
resp = api("POST", f"/daily-commentaries/{CAT_ID}/generate", token=TOKEN)
check("Generate daily commentary", resp.status_code in [200, 201],
      f"status={resp.status_code}")
commentary = resp.json().get("data", {})
check("Commentary has content", bool(commentary.get("full_commentary")),
      f"len={len(commentary.get('full_commentary',''))} chars")
COMMENTARY_ID = commentary.get("id")

# 6-2 Get today's commentary
resp = api("GET", f"/daily-commentaries/{CAT_ID}/today", token=TOKEN)
check("Get today's commentary", resp.status_code == 200, f"status={resp.status_code}")

# 6-3 Get commentary history
resp = api("GET", f"/daily-commentaries/{CAT_ID}", token=TOKEN, params={"days": 7})
check("Get commentary history", resp.status_code == 200, f"status={resp.status_code}")
check("History has >= 1 record", len(resp.json().get("data", [])) >= 1,
      f"count={len(resp.json().get('data',[]))}")

# 6-4 Regenerate same day
resp = api("POST", f"/daily-commentaries/{CAT_ID}/generate", token=TOKEN)
check("Regenerate same day is handled", resp.status_code in [200, 201, 400],
      f"status={resp.status_code}")

# ──────────────────────────────────────────────
# 7. Delete Operations
# ──────────────────────────────────────────────
section("7. Delete Operations")

# 7-1 Delete feeding record
resp = api("DELETE", f"/feeding-records/{RECORD_ID}", token=TOKEN)
check("Delete feeding record", resp.status_code in [200, 204], f"status={resp.status_code}")

# 7-2 Delete non-existent record -> 404
resp = api("DELETE", "/feeding-records/99999", token=TOKEN)
check("Delete non-existent -> 404", resp.status_code == 404, f"status={resp.status_code}")

# 7-3 Delete cat (soft delete)
resp = api("DELETE", f"/cats/{CAT_ID}", token=TOKEN)
check("Delete cat (soft)", resp.status_code in [200, 204], f"status={resp.status_code}")

# 7-4 Deleted cat should not appear in list
resp = api("GET", "/cats", token=TOKEN)
check("Deleted cat not in list",
      not any(c.get("id") == CAT_ID for c in resp.json().get("data", [])))

# ──────────────────────────────────────────────
# 8. Cross-User Data Isolation
# ──────────────────────────────────────────────
section("8. Cross-User Data Isolation (Security)")

TS2 = datetime.now().strftime('%H%M%S') + "2"
USER2 = f"tester2_{TS2}"
api("POST", "/auth/register", json={
    "username": USER2, "email": f"{USER2}@test.com", "password": TEST_PASS
})
resp = api("POST", "/auth/login", json={"username": USER2, "password": TEST_PASS})
TOKEN2 = resp.json().get("data", {}).get("token", "")

# User 2 creates their own cat
resp = api("POST", "/cats", token=TOKEN2, json={"name": "User2 Cat", "gender": "F"})
CAT2_ID = resp.json().get("data", {}).get("id")

# User 1 tries to access User 2's cat
resp = api("GET", f"/cats/{CAT2_ID}", token=TOKEN)
check("User1 cannot access User2's cat -> 403",
      resp.status_code == 403, f"status={resp.status_code}")

# User 1 tries to delete User 2's cat
resp = api("DELETE", f"/cats/{CAT2_ID}", token=TOKEN)
check("User1 cannot delete User2's cat -> 403",
      resp.status_code == 403, f"status={resp.status_code}")

# User 1 tries to add feeding for User 2's cat
resp = api("POST", "/feeding-records", token=TOKEN, json={
    "cat_id": CAT2_ID,
    "feeding_date": TODAY,
    "feeding_time": "09:00:00",
    "food_type": "wet",
    "amount_grams": 50
})
check("User1 cannot feed User2's cat -> 403",
      resp.status_code == 403, f"status={resp.status_code}")

# ──────────────────────────────────────────────
# Summary
# ──────────────────────────────────────────────
passed = sum(1 for ok, _, _ in results if ok)
failed = sum(1 for ok, _, _ in results if not ok)
total  = len(results)

print(f"\n{'='*55}")
print(f"  TEST SUMMARY")
print(f"{'='*55}")
print(f"  Total : {total}")
print(f"  PASS  : {passed}")
print(f"  FAIL  : {failed}")
print(f"  Rate  : {passed/total*100:.1f}%")

if failed > 0:
    print(f"\n  Failed tests:")
    for ok, name, detail in results:
        if not ok:
            print(f"    [FAIL] {name}" + (f" ({detail})" if detail else ""))

print()
sys.exit(0 if failed == 0 else 1)
