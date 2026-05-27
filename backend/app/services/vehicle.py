import os
import uuid
from pathlib import Path

import qrcode
from fastapi import UploadFile

UPLOAD_DIR = Path("uploads")
PHOTOS_DIR = UPLOAD_DIR / "photos"
QRCODES_DIR = UPLOAD_DIR / "qrcodes"

PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
QRCODES_DIR.mkdir(parents=True, exist_ok=True)


def generate_qr_code(vehicle_id: int, plate_number: str) -> tuple[str, str]:
    qr_data = f"BIKE:{vehicle_id}:{plate_number}:{uuid.uuid4().hex[:8]}"

    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(qr_data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    filename = f"qr_{vehicle_id}_{uuid.uuid4().hex[:8]}.png"
    filepath = QRCODES_DIR / filename
    img.save(str(filepath))

    return f"/uploads/qrcodes/{filename}", qr_data


async def save_vehicle_photo(file: UploadFile) -> str:
    ext = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
    filename = f"photo_{uuid.uuid4().hex}{ext}"
    filepath = PHOTOS_DIR / filename

    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    return f"/uploads/photos/{filename}"
