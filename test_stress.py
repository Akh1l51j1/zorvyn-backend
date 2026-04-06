import os
import sys
import sqlite3
import requests
import time

BASE_URL = "http://localhost:8000/api"

# Pass/Fail Tracking
def print_result(step, status, details=""):
    print(f"[{status}] {step}: {details}")

def main():
    # 1. Environment & Setup Check
    db_path = "e:/projects/zorvyn/db.sqlite3"
    if not os.path.exists(db_path):
        print_result("Env_DBExists", "FAIL", "db.sqlite3 not found")
        sys.exit(1)

    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%record%';")
    tables = c.fetchall()
    if not tables:
        print_result("Env_DBRecords", "FAIL", "Could not identify record table")
        sys.exit(1)
    record_table = tables[0][0]
    c.execute(f"SELECT COUNT(*) FROM {record_table}")
    count = c.fetchone()[0]
    
    if count == 60:
        print_result("Env_DBRecords", "PASS", "Found 60 seeded records")
    else:
        print_result("Env_DBRecords", "FAIL", f"Expected 60 records, found {count}")
    
    print("Waiting for server to start...")
    for _ in range(10):
        try:
            requests.get("http://localhost:8000/")
            break
        except Exception:
            time.sleep(1)

    # 2. Authentication & Token Logic
    users = ["admin_user", "analyst_user", "viewer_user"]
    tokens = {}
    for user in users:
        resp = requests.post(f"{BASE_URL}/auth/login/", json={"username": user, "password": "password123"})
        if resp.status_code == 200 and "access" in resp.json():
            tokens[user] = resp.json()["access"]
            print_result(f"Auth_{user}", "PASS", f"Retrieved access token")
        else:
            print_result(f"Auth_{user}", "FAIL", f"Status: {resp.status_code}, Body: {resp.text}")

    if len(tokens) != 3:
        print("Tokens incomplete, cannot proceed with auth texts.")
        sys.exit(1)

    # 3. RBAC Security Audit
    admin_headers = {"Authorization": f"Bearer {tokens['admin_user']}"}
    record_payload = {"amount": 50.00, "type": "INCOME", "category": "Gift", "description": "Gift test", "date": "2023-01-01"}
    
    resp_create = requests.post(f"{BASE_URL}/records/", json=record_payload, headers=admin_headers)
    if resp_create.status_code == 201:
        record_id = resp_create.json().get("id")
        print_result("Admin_POST_Record", "PASS", f"Created record ID {record_id}")
        
        resp_delete = requests.delete(f"{BASE_URL}/records/{record_id}/", headers=admin_headers)
        if resp_delete.status_code == 204:
            print_result("Admin_DELETE_Record", "PASS", "Deleted record successfully")
        else:
            print_result("Admin_DELETE_Record", "FAIL", f"Status {resp_delete.status_code}")
    else:
        print_result("Admin_POST_Record", "FAIL", f"Status {resp_create.status_code}, Body: {resp_create.text}")

    analyst_headers = {"Authorization": f"Bearer {tokens['analyst_user']}"}
    resp_get = requests.get(f"{BASE_URL}/records/", headers=analyst_headers)
    if resp_get.status_code == 200:
        print_result("Analyst_GET_Records", "PASS", "Successfully fetched records")
        records = resp_get.json()
        if isinstance(records, dict) and 'results' in records:
            records = records['results']
            
        if len(records) > 0:
            first_id = records[0]["id"]
            resp_delete = requests.delete(f"{BASE_URL}/records/{first_id}/", headers=analyst_headers)
            if resp_delete.status_code in [403, 401]:
                print_result("Analyst_DELETE_Record", "PASS", f"Forbidden as expected ({resp_delete.status_code})")
            else:
                print_result("Analyst_DELETE_Record", "FAIL", f"Expected 403 Forbidden, got {resp_delete.status_code}")
        else:
            print_result("Analyst_DELETE_Record", "FAIL", "No records found to delete")
    else:
        print_result("Analyst_GET_Records", "FAIL", f"Status {resp_get.status_code}, Body: {resp_get.text}")

    viewer_headers = {"Authorization": f"Bearer {tokens['viewer_user']}"}
    resp_get_viewer = requests.get(f"{BASE_URL}/records/", headers=viewer_headers)
    if resp_get_viewer.status_code in [403, 401]:
        print_result("Viewer_GET_Records", "PASS", f"Forbidden as expected ({resp_get_viewer.status_code})")
    else:
        print_result("Viewer_GET_Records", "FAIL", f"Expected 403 Forbidden, got {resp_get_viewer.status_code}")

    # 4. Business Logic & Math Verification
    resp_summary = requests.get(f"{BASE_URL}/dashboard/summary/", headers=admin_headers)
    if resp_summary.status_code == 200:
        summary = resp_summary.json()
        print_result("Math_Summary_GET", "PASS", str(summary))
        
        try:
            db_conn = sqlite3.connect(db_path)
            cursor = db_conn.cursor()
            cursor.execute(f"SELECT amount, type FROM {record_table}")
            rows = cursor.fetchall()
            
            calc_income = sum(float(r[0]) for r in rows if r[1].upper() == 'INCOME')
            calc_expense = sum(float(r[0]) for r in rows if r[1].upper() == 'EXPENSE')
            calc_net = calc_income - calc_expense
            
            api_net = float(summary.get('net_balance', 0))
            if abs(calc_net - api_net) < 0.01:
                print_result("Math_Verify", "PASS", f"Calculated matches API")
            else:
                print_result("Math_Verify", "FAIL", f"Calculated {calc_net} != API {api_net}")
        except Exception as e:
            print_result("Math_Verify", "FAIL", f"Failed manual calculation from db: {e}")
    else:
        print_result("Math_Summary_GET", "FAIL", f"Status {resp_summary.status_code}, Body: {resp_summary.text}")

    resp_filter = requests.get(f"{BASE_URL}/dashboard/summary/?category=Food", headers=admin_headers)
    if resp_filter.status_code == 200:
        print_result("Math_Filter", "PASS", f"Filtered summary successful")
    else:
        print_result("Math_Filter", "FAIL", f"Status {resp_filter.status_code}")

    # 5. Data Integrity Check (POST negative amount)
    bad_payload = {"amount": -500.00, "type": "EXPENSE", "category": "Food", "description": "Test", "date": "2023-01-01"}
    resp_bad = requests.post(f"{BASE_URL}/records/", json=bad_payload, headers=admin_headers)
    if resp_bad.status_code in [400, 500]:
        print_result("Integrity_Check", "PASS", f"Rejected negative amount with {resp_bad.status_code}")
    else:
        print_result("Integrity_Check", "FAIL", f"Accepted negative amount with status {resp_bad.status_code}")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Test crashed: {e}")
