import os
from pathlib import Path
import json

from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response

from service import BookingError, BookingService, Booking

CONFIG_DEFAULT = Path(__file__).parent / "examples" / "config.json"

def load_config_path() -> Path:
    return Path(os.environ.get("APP_CONFIG") or CONFIG_DEFAULT)

def load_rooms() -> list[str]:
    path = load_config_path()
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["rooms"]

app = FastAPI(title="Meeting double room")
service = BookingService(load_rooms())


@app.post("/bookings", status_code=201)
def create_booking(bk: Booking) -> dict[str, str]:
    try:
        service.create_booking(bk.id, bk.room, bk.start, bk.end)
    except BookingError as e:
        return JSONResponse(status_code=e.status_code, content={"detail": e.info})
    return {"id": bk.id}


@app.delete("/bookings/{booking_id}", status_code=204)
def cancel_booking(booking_id: str) -> Response:
    try:
        service.cancel_booking(booking_id)
    except BookingError as e:
        return JSONResponse(status_code=e.status_code, content={"detail": e.info})
    return Response(status_code=204)


@app.get("/state")
def get_state() -> dict[str, list[str]]:
    return {"active_ids": service.active_ids}
