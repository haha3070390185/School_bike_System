"""Full closed-loop integration test: Vehicle Registration -> Admin Review -> Approve/Reject"""
import uvicorn, threading, time, struct, zlib, requests

def run_server():
    uvicorn.run("app.main:app", host="0.0.0.0", port=8002, log_level="error")

t = threading.Thread(target=run_server, daemon=True)
t.start()
time.sleep(2)

BASE = "http://localhost:8002"
results = []


def test(name, passed, detail=""):
    status = "PASS" if passed else "FAIL"
    results.append({"name": name, "passed": passed, "detail": detail})
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def make_png():
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr_data = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    ihdr_crc = zlib.crc32(b"IHDR" + ihdr_data) & 0xFFFFFFFF
    ihdr = struct.pack(">I", 13) + b"IHDR" + ihdr_data + struct.pack(">I", ihdr_crc)
    raw = zlib.compress(b"\x00\xff\x00\x00")
    idat_crc = zlib.crc32(b"IDAT" + raw) & 0xFFFFFFFF
    idat = struct.pack(">I", len(raw)) + b"IDAT" + raw + struct.pack(">I", idat_crc)
    iend_crc = zlib.crc32(b"IEND") & 0xFFFFFFFF
    iend = struct.pack(">I", 0) + b"IEND" + struct.pack(">I", iend_crc)
    return sig + ihdr + idat + iend


img = make_png()

print("=" * 60)
print("FULL CLOSED-LOOP TEST: Register -> Pending -> Approve/Reject")
print("=" * 60)

# Step 1: Admin login
r = requests.post(f"{BASE}/api/auth/login", json={"user_id": "admin", "password": "admin123"})
test("1. Admin login", r.status_code == 200)
admin_token = r.json()["access_token"]

# Step 2: Create a test driver
r = requests.post(f"{BASE}/api/auth/register",
    json={"user_id": "test_driver_001", "username": "张三", "password": "test123", "role": "driver"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("2. Create test driver (test_driver_001/test123)", r.status_code in (201, 400), f"status={r.status_code}")

# Step 3: Driver login
r = requests.post(f"{BASE}/api/auth/login", json={"user_id": "test_driver_001", "password": "test123"})
test("3. Driver login (test_driver_001/test123)", r.status_code == 200)
driver_token = r.json()["access_token"]

# Step 4: Driver registers vehicle 1
r = requests.post(f"{BASE}/api/vehicles/register",
    data={"plate_number": "TEST-A001", "vehicle_type": "电动自行车", "battery_type": "铅酸电池", "is_lithium": "false"},
    files={"photo": ("bike1.png", img, "image/png")},
    headers={"Authorization": f"Bearer {driver_token}"})
test("4. Driver registers vehicle TEST-A001", r.status_code == 201, f"status={r.status_code}")
v1 = r.json() if r.status_code == 201 else {}
v1_id = v1.get("id")
test("4a. Vehicle status is 待审核", v1.get("status") == "待审核")

# Step 5: Driver registers vehicle 2
r = requests.post(f"{BASE}/api/vehicles/register",
    data={"plate_number": "TEST-B002", "vehicle_type": "电动摩托车", "battery_type": "锂电池", "is_lithium": "true"},
    files={"photo": ("bike2.png", img, "image/png")},
    headers={"Authorization": f"Bearer {driver_token}"})
test("5. Driver registers vehicle TEST-B002", r.status_code == 201, f"status={r.status_code}")
v2 = r.json() if r.status_code == 201 else {}
v2_id = v2.get("id")

print()
print("--- Admin Review Module Tests ---")
print()

# Step 6: Admin fetches pending list
r = requests.get(f"{BASE}/api/vehicles/admin/pending",
    params={"page": 1, "page_size": 10},
    headers={"Authorization": f"Bearer {admin_token}"})
test("6. Admin gets pending list (paginated)", r.status_code == 200)
pending_data = r.json()
test("6a. Pending list has pagination fields",
     all(k in pending_data for k in ["vehicles", "total", "page", "page_size", "total_pages"]),
     f"keys={list(pending_data.keys())}")
test("6b. Pending list contains our vehicles",
     pending_data.get("total", 0) >= 2,
     f"total={pending_data.get('total')}")

# Step 7: Filter by owner_id
r = requests.get(f"{BASE}/api/vehicles/admin/pending",
    params={"page": 1, "page_size": 10, "owner_id": "test_driver_001"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("7. Filter pending by owner_id", r.status_code == 200)
filtered = r.json()
test("7a. Filtered results match owner",
     all(v["owner_id"] == "test_driver_001" for v in filtered.get("vehicles", [])),
     f"count={filtered.get('total')}")

# Step 8: Admin approves vehicle 1
r = requests.put(f"{BASE}/api/vehicles/admin/{v1_id}/audit",
    json={"status": "已通过"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("8. Admin approves vehicle TEST-A001", r.status_code == 200 and r.json()["status"] == "已通过")

# Step 9: Admin rejects vehicle 2 without reason (should fail)
r = requests.put(f"{BASE}/api/vehicles/admin/{v2_id}/audit",
    json={"status": "已驳回"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("9. Reject without reason fails (400)", r.status_code == 400, f"detail={r.json().get('detail')}")

# Step 10: Admin rejects vehicle 2 with reason
r = requests.put(f"{BASE}/api/vehicles/admin/{v2_id}/audit",
    json={"status": "已驳回", "reason": "锂电池车辆暂不允许入校"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("10. Reject with reason succeeds", r.status_code == 200 and r.json()["status"] == "已驳回")
test("10a. Reject reason saved", r.json().get("reject_reason") == "锂电池车辆暂不允许入校",
     f"reason={r.json().get('reject_reason')}")

# Step 11: Driver sees updated status
r = requests.get(f"{BASE}/api/vehicles/my", headers={"Authorization": f"Bearer {driver_token}"})
test("11. Driver sees own vehicles with updated status", r.status_code == 200)
my_vehicles = {v["plate_number"]: v for v in r.json().get("vehicles", [])}
test("11a. TEST-A001 is 已通过", my_vehicles.get("TEST-A001", {}).get("status") == "已通过")
test("11b. TEST-B002 is 已驳回", my_vehicles.get("TEST-B002", {}).get("status") == "已驳回")
test("11c. TEST-B002 has reject reason",
     my_vehicles.get("TEST-B002", {}).get("reject_reason") == "锂电池车辆暂不允许入校")

print()
print("--- Approved Vehicles Search & Export ---")
print()

# Step 12: Search approved vehicles
r = requests.get(f"{BASE}/api/vehicles/admin/approved",
    params={"page": 1, "page_size": 10, "keyword": "TEST-A001"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("12. Search approved by plate number", r.status_code == 200)
approved_data = r.json()
test("12a. Found approved vehicle TEST-A001",
     any(v["plate_number"] == "TEST-A001" for v in approved_data.get("vehicles", [])),
     f"total={approved_data.get('total')}")

# Step 13: Search by owner_id
r = requests.get(f"{BASE}/api/vehicles/admin/approved",
    params={"keyword": "test_driver_001"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("13. Search approved by owner_id", r.status_code == 200 and r.json()["total"] >= 1,
     f"total={r.json().get('total')}")

# Step 14: Export CSV
r = requests.get(f"{BASE}/api/vehicles/admin/approved/export",
    headers={"Authorization": f"Bearer {admin_token}"})
test("14. Export CSV succeeds", r.status_code == 200)
test("14a. Response is CSV", "text/csv" in r.headers.get("content-type", ""),
     f"content-type={r.headers.get('content-type')}")
test("14b. CSV contains vehicle data", "TEST-A001" in r.text)

# Step 15: Pending list no longer contains approved/rejected vehicles
r = requests.get(f"{BASE}/api/vehicles/admin/pending",
    params={"owner_id": "test_driver_001"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("15. Pending list excludes approved/rejected",
     r.status_code == 200 and r.json()["total"] == 0,
     f"pending_count={r.json().get('total')}")

print()
print("--- Permission Tests ---")
print()

# Step 16: Driver cannot access admin endpoints
r = requests.get(f"{BASE}/api/vehicles/admin/pending", headers={"Authorization": f"Bearer {driver_token}"})
test("16. Driver cannot access pending list (403)", r.status_code == 403)

r = requests.get(f"{BASE}/api/vehicles/admin/approved", headers={"Authorization": f"Bearer {driver_token}"})
test("17. Driver cannot access approved list (403)", r.status_code == 403)

r = requests.get(f"{BASE}/api/vehicles/admin/approved/export", headers={"Authorization": f"Bearer {driver_token}"})
test("18. Driver cannot export (403)", r.status_code == 403)

# ===== Summary =====
print()
print("=" * 60)
total_count = len(results)
passed_count = sum(1 for r in results if r["passed"])
failed_count = total_count - passed_count
print(f"TOTAL: {total_count} | PASSED: {passed_count} | FAILED: {failed_count}")
if failed_count:
    print("\nFAILED TESTS:")
    for r in results:
        if not r["passed"]:
            print(f"  [FAIL] {r['name']} -- {r['detail']}")
else:
    print("\nALL TESTS PASSED!")
print("=" * 60)
