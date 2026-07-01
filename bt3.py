from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Hệ thống Quản lý Phòng học và Lịch đặt phòng")

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

current_room_id = 3
current_booking_id = 1


class RoomCreate(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: str = Field(..., pattern="^(AVAILABLE|IN_USE|MAINTENANCE)$")

class RoomUpdate(BaseModel):
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: str = Field(..., pattern="^(AVAILABLE|IN_USE|MAINTENANCE)$")

class BookingCreate(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(..., gt=0)
    date: str = Field(..., min_length=1)
    slot: str = Field(..., pattern="^(MORNING|AFTERNOON|EVENING)$")


@app.get("/rooms", tags=["Rooms"])
def get_rooms(
    keyword: str | None = None,
    status: str | None = None,
    min_capacity: int | None = None
):
    filtered_rooms = rooms
    
    if keyword:
        keyword_lower = keyword.lower()
        filtered_rooms = [
            r for r in filtered_rooms
            if keyword_lower in r["code"].lower() or keyword_lower in r["name"].lower()
        ]
        
    if status:
        filtered_rooms = [r for r in filtered_rooms if r["status"] == status]
        
    if min_capacity is not None:
        filtered_rooms = [r for r in filtered_rooms if r["capacity"] >= min_capacity]
        
    return filtered_rooms


@app.get("/rooms/{room_id}", tags=["Rooms"])
def get_room_detail(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            return room
    raise HTTPException(status_code=404, detail="Room not found")


@app.post("/rooms", status_code=201, tags=["Rooms"])
def create_room(room_data: RoomCreate):
    global current_room_id
    
    for room in rooms:
        if room["code"] == room_data.code:
            raise HTTPException(status_code=400, detail="Room code already exists")
            
    current_room_id += 1
    new_room = {
        "id": current_room_id,
        "code": room_data.code,
        "name": room_data.name,
        "capacity": room_data.capacity,
        "status": room_data.status
    }
    rooms.append(new_room)
    return new_room


@app.put("/rooms/{room_id}", tags=["Rooms"])
def update_room(room_id: int, room_data: RoomUpdate):
    for room in rooms:
        if room["id"] == room_id:
            room["name"] = room_data.name
            room["capacity"] = room_data.capacity
            room["status"] = room_data.status
            return room
            
    raise HTTPException(status_code=404, detail="Room not found")


@app.delete("/rooms/{room_id}", tags=["Rooms"])
def delete_room(room_id: int):
    for index, room in enumerate(rooms):
        if room["id"] == room_id:
            deleted_room = rooms.pop(index)
            return {"message": f"Deleted room {deleted_room['name']} thành công"}
            
    raise HTTPException(status_code=404, detail="Room not found")


@app.get("/room-bookings", tags=["Bookings"])
def get_bookings():
    return room_bookings


@app.post("/room-bookings", status_code=201, tags=["Bookings"])
def create_booking(booking_data: BookingCreate):
    global current_booking_id
    
    target_room = None
    for room in rooms:
        if room["id"] == booking_data.room_id:
            target_room = room
            break
            
    if not target_room:
        raise HTTPException(status_code=404, detail="Room not found")
        
    if target_room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Room is not available for booking (e.g., MAINTENANCE or IN_USE)")
        
    if booking_data.student_count > target_room["capacity"]:
        raise HTTPException(
            status_code=400, 
            detail=f"Student count exceeds room capacity. Max capacity is {target_room['capacity']}"
        )
        
    for booking in room_bookings:
        if (booking["room_id"] == booking_data.room_id and 
            booking["date"] == booking_data.date and 
            booking["slot"] == booking_data.slot):
            raise HTTPException(status_code=400, detail="This room is already booked for this date and slot")
            
    current_booking_id += 1
    new_booking = {
        "id": current_booking_id,
        "room_id": booking_data.room_id,
        "class_name": booking_data.class_name,
        "student_count": booking_data.student_count,
        "date": booking_data.date,
        "slot": booking_data.slot
    }
    room_bookings.append(new_booking)
    return new_booking