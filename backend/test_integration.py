"""Integration test: Auth module <-> Vehicle module data flow and access control."""
import uvicorn, threading, time, struct, zlib, requests, os

def run_server():
    uvicorn.run("app.main:app", host="0.0.0.0", port=8001, log_level="error")

t = threading.Thread(target=run_server, daemon=True)
t.start()
time.sleep(2)

BASE = "http://localhost:8001"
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

# ===== Group 1: Auth -> Vehicle data flow =====
print("=" * 60)
print("TEST GROUP 1: Auth -> Vehicle data flow")
print("=" * 60)

r = requests.post(f"{BASE}/api/auth/login", json={"user_id": "admin", "password": "admin123"})
test("1.1 Admin login", r.status_code == 200)
admin_token = r.json()["access_token"]

r = requests.post(f"{BASE}/api/auth/register",
    json={"user_id": "integ_driver", "username": "Integration User", "password": "pass123", "role": "driver"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("1.2 Admin creates driver user", r.status_code in (201, 400), f"status={r.status_code}")

r = requests.post(f"{BASE}/api/auth/login", json={"user_id": "integ_driver", "password": "pass123"})
test("1.3 Driver login", r.status_code == 200)
driver_token = r.json()["access_token"]
refresh_tok = r.json()["refresh_token"]

r = requests.get(f"{BASE}/api/auth/me", headers={"Authorization": f"Bearer {driver_token}"})
test("1.4 Token resolves to correct user",
     r.status_code == 200 and r.json()["user_id"] == "integ_driver",
     f"user_id={r.json().get('user_id')}")

# ===== Group 2: Vehicle registration with token =====
print("\n" + "=" * 60)
print("TEST GROUP 2: Vehicle registration + token auth")
print("=" * 60)

r = requests.post(f"{BASE}/api/vehicles/register",
    data={"plate_number": "X001", "vehicle_type": "a", "battery_type": "b", "is_lithium": "false"},
    files={"photo": ("t.png", img, "image/png")})
test("2.1 No token -> rejected (401)", r.status_code == 401, f"status={r.status_code}")

r = requests.post(f"{BASE}/api/vehicles/register",
    data={"plate_number": "X001", "vehicle_type": "a", "battery_type": "b", "is_lithium": "false"},
    files={"photo": ("t.png", img, "image/png")},
    headers={"Authorization": "Bearer invalid_xyz"})
test("2.2 Invalid token -> rejected (401)", r.status_code == 401, f"status={r.status_code}")

r = requests.post(f"{BASE}/api/vehicles/register",
    data={"plate_number": "integ_plate_001", "vehicle_type": "electric_bike", "battery_type": "lithium", "is_lithium": "true"},
    files={"photo": ("bike.png", img, "image/png")},
    headers={"Authorization": f"Bearer {driver_token}"})
test("2.3 Valid token -> vehicle registered (201)", r.status_code == 201, f"status={r.status_code}")
vehicle = r.json() if r.status_code == 201 else {}

test("2.4 owner_id matches logged-in user",
     vehicle.get("owner_id") == "integ_driver",
     f"owner_id={vehicle.get('owner_id')}")

test("2.5 QR code auto-generated",
     bool(vehicle.get("qr_code_url")) and bool(vehicle.get("qr_code_data")))

test("2.6 Initial status is pending",
     vehicle.get("status") == "待审核",
     f"status={vehicle.get('status')}")

# ===== Group 3: Data isolation =====
print("\n" + "=" * 60)
print("TEST GROUP 3: User data isolation")
print("=" * 60)

requests.post(f"{BASE}/api/auth/register",
    json={"user_id": "integ_driver2", "username": "User B", "password": "pass123", "role": "driver"},
    headers={"Authorization": f"Bearer {admin_token}"})
r = requests.post(f"{BASE}/api/auth/login", json={"user_id": "integ_driver2", "password": "pass123"})
driver2_token = r.json()["access_token"]

r = requests.get(f"{BASE}/api/vehicles/my", headers={"Authorization": f"Bearer {driver2_token}"})
test("3.1 User B cannot see User A vehicles",
     r.status_code == 200 and r.json()["total"] == 0,
     f"total={r.json().get('total')}")

vid = vehicle.get("id", 1)
r = requests.get(f"{BASE}/api/vehicles/detail/{vid}", headers={"Authorization": f"Bearer {driver2_token}"})
test("3.2 User B cannot access User A vehicle detail",
     r.status_code == 403, f"status={r.status_code}")

r = requests.get(f"{BASE}/api/vehicles/admin/all", headers={"Authorization": f"Bearer {admin_token}"})
test("3.3 Admin can see all vehicles",
     r.status_code == 200 and r.json()["total"] >= 1,
     f"total={r.json().get('total')}")

r = requests.get(f"{BASE}/api/vehicles/admin/all", headers={"Authorization": f"Bearer {driver_token}"})
test("3.4 Driver cannot access admin endpoint",
     r.status_code == 403, f"status={r.status_code}")

# ===== Group 4: Audit flow =====
print("\n" + "=" * 60)
print("TEST GROUP 4: Audit status flow")
print("=" * 60)

r = requests.put(f"{BASE}/api/vehicles/admin/{vid}/audit",
    json={"status": "已通过"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("4.1 Admin approves vehicle",
     r.status_code == 200 and r.json()["status"] == "已通过",
     f"new_status={r.json().get('status')}")

r = requests.get(f"{BASE}/api/vehicles/detail/{vid}", headers={"Authorization": f"Bearer {driver_token}"})
test("4.2 Driver sees updated status",
     r.status_code == 200 and r.json()["status"] == "已通过",
     f"status={r.json().get('status')}")

r = requests.put(f"{BASE}/api/vehicles/admin/{vid}/audit",
    json={"status": "invalid"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("4.3 Invalid audit status rejected",
     r.status_code == 400, f"status={r.status_code}")

r = requests.put(f"{BASE}/api/vehicles/admin/{vid}/audit",
    json={"status": "已通过"},
    headers={"Authorization": f"Bearer {driver_token}"})
test("4.4 Driver cannot audit",
     r.status_code == 403, f"status={r.status_code}")

# ===== Group 5: Static files =====
print("\n" + "=" * 60)
print("TEST GROUP 5: Static file serving (QR/Photo)")
print("=" * 60)

qr_url = vehicle.get("qr_code_url", "")
r = requests.get(f"{BASE}{qr_url}")
test("5.1 QR code image accessible",
     r.status_code == 200 and "image" in r.headers.get("content-type", ""),
     f"content-type={r.headers.get('content-type','')}")

photo_url = vehicle.get("photo_url", "")
r = requests.get(f"{BASE}{photo_url}")
test("5.2 Photo accessible",
     r.status_code == 200 and "image" in r.headers.get("content-type", ""),
     f"content-type={r.headers.get('content-type','')}")

# ===== Group 6: Token refresh continuity =====
print("\n" + "=" * 60)
print("TEST GROUP 6: Token refresh -> vehicle access continuity")
print("=" * 60)

r = requests.post(f"{BASE}/api/auth/refresh", json={"refresh_token": refresh_tok})
test("6.1 Token refresh succeeds", r.status_code == 200)
new_token = r.json()["access_token"]

r = requests.get(f"{BASE}/api/vehicles/my", headers={"Authorization": f"Bearer {new_token}"})
test("6.2 Refreshed token accesses vehicle API",
     r.status_code == 200 and r.json()["total"] >= 1,
     f"status={r.status_code}, total={r.json().get('total')}")

# ===== Group 7: Edge cases =====
print("\n" + "=" * 60)
print("TEST GROUP 7: Edge cases")
print("=" * 60)

r = requests.post(f"{BASE}/api/vehicles/register",
    data={"plate_number": "integ_plate_001", "vehicle_type": "x", "battery_type": "y", "is_lithium": "false"},
    files={"photo": ("t.png", img, "image/png")},
    headers={"Authorization": f"Bearer {driver_token}"})
test("7.1 Duplicate plate number rejected",
     r.status_code == 400, f"status={r.status_code}")

r = requests.get(f"{BASE}/api/vehicles/detail/99999", headers={"Authorization": f"Bearer {driver_token}"})
test("7.2 Non-existent vehicle returns 404",
     r.status_code == 404, f"status={r.status_code}")

r = requests.put(f"{BASE}/api/vehicles/admin/99999/audit",
    json={"status": "已通过"},
    headers={"Authorization": f"Bearer {admin_token}"})
test("7.3 Audit non-existent vehicle returns 404",
     r.status_code == 404, f"status={r.status_code}")

# ===== Summary =====
print("\n" + "=" * 60)
total = len(results)
passed = sum(1 for r in results if r["passed"])
failed = total - passed
print(f"TOTAL: {total} | PASSED: {passed} | FAILED: {failed}")
if failed:
    print("\nFAILED TESTS:")
    for r in results:
        if not r["passed"]:
            print(f"  [FAIL] {r['name']} -- {r['detail']}")
else:
    print("\nALL TESTS PASSED!")
print("=" * 60)
