from fastapi import FastAPI
from pydantic import BaseModel,Field

app = FastAPI(
title = "Manager Course",
description= "Đây là API quản ly khoa hoc",
version= "1.0.1"
)

class CourseSchema(BaseModel):
    code : str
    name : str
    duration : int
    fee: int = Field(...,ge = 2000000,le = 4000000,description="Phi phai dung ")


courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

@app.get("/courses",tags=["Courses"])
def get_course():
    return {
        "status_code": 200, 
        "message": "Lay danh sach thanh cong",
        "data": courses
    }

@app.get("/courses/{course_id}",tags=["Courses By ID"])
def get_trueCourse(course_id:int):
    for cour in courses:
        if cour.get("id") == course_id:
             return {
                "status_code": 200, 
                "message": "Lay khoa hoc thanh cong",
                "data": cour
            }
    return{
        "message": "Khong tim thay"
    }

@app.post("/courses",tags = ["Courses"])
def add_course(course:CourseSchema):
    course_id = len(courses) + 1 
    new_course = {
        "id": course_id,
        "code":course.code,
        "name":course.name,
        "duration":course.duration,
        "fee":course.fee
    }
    courses.append(new_course)
    return {
                "status_code": 200, 
                "message": "Them khoa hoc thanh cong",
                "data": courses
            }

@app.put("/courses/{course_id}",tags=["Courses"])
def upd_course(course_id:int,course:CourseSchema):
    for cour in courses:
        if cour.get("id") == course_id:
            cour["code"] = course.code
            cour["name"] = course.name
            cour["duration"] = course.duration
            cour["fee"] = course.fee
            return{
                "status_code": 200,
                "message": "Them khoa hoc thanh cong",
                "data": cour
            }
    return{
        "message": "Khong tim thay"
    }

@app.delete("/course/{course_id}",tags=["Courses"])
def del_course(course_id:int):
    for cour in courses:
        if cour.get("id") == course_id:
            courses.remove(cour)
            return{
                "status": 200,
                "message": "Da xoa khoa hoc"
            }
    return{
        "message":"Khong tim thay"
    }