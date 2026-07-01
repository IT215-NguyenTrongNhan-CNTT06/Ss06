from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Hệ thống Quản lý Học viên")

# 1. Dữ liệu mẫu ban đầu
students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

current_id = 3


# 2. Pydantic Models để Validation dữ liệu
class StudentCreate(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)

class StudentUpdate(BaseModel):
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)


# 3. Các Endpoint API

# [GET] Lấy danh sách + Tìm kiếm & Lọc học viên (Đã bỏ Optional và Query)
@app.get("/students", tags=["Students"])
def get_students(
    keyword: str | None = None,
    min_age: int | None = None,
    max_age: int | None = None
):
    filtered_students = students
    
    # Lọc theo keyword
    if keyword:
        keyword_lower = keyword.lower()
        filtered_students = [
            s for s in filtered_students
            if keyword_lower in s["name"].lower() or 
               keyword_lower in s["code"].lower() or 
               keyword_lower in s["email"].lower()
        ]
        
    # Lọc theo min_age
    if min_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] >= min_age]
        
    # Lọc theo max_age
    if max_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] <= max_age]
        
    return filtered_students


# [GET] Lấy chi tiết một học viên
@app.get("/students/{student_id}", tags=["Students"])
def get_student_detail(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student
    raise HTTPException(status_code=404, detail="Student not found")


# [POST] Thêm mới học viên
@app.post("/students", status_code=201, tags=["Students"])
def create_student(student_data: StudentCreate):
    global current_id
    
    for student in students:
        if student["code"] == student_data.code:
            raise HTTPException(status_code=400, detail="Student code already exists")
            
    current_id += 1
    new_student = {
        "id": current_id,
        "code": student_data.code,
        "name": student_data.name,
        "email": student_data.email,
        "age": student_data.age
    }
    students.append(new_student)
    return new_student


# [PUT] Cập nhật thông tin học viên
@app.put("/students/{student_id}", tags=["Students"])
def update_student(student_id: int, student_data: StudentUpdate):
    for student in students:
        if student["id"] == student_id:
            student["name"] = student_data.name
            student["email"] = student_data.email
            student["age"] = student_data.age
            return student
            
    raise HTTPException(status_code=404, detail="Student not found")


# [DELETE] Xóa học viên
@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(student_id: int):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            deleted_student = students.pop(index)
            return {"message": f"Deleted student {deleted_student['name']} thành công"}
            
    raise HTTPException(status_code=404, detail="Student not found")