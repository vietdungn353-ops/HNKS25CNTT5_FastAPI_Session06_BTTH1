from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic",
        "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic",
        "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]


class CreateCourse(BaseModel):
    id: int
    code: str
    name: str = Field(...)
    duration: int = Field(..., gt=0)
    fee: int = Field(..., ge=0)


@app.post("/courses")
def add_course(new_course: CreateCourse):
    for cou in courses:
        if cou["code"] == new_course.code:
            raise HTTPException(
                status_code=409,
                detail="code already exists"
            )
    courses.append(new_course.model_dump())
    return new_course


@app.get("/courses/{course_id}")
def show_detail(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )


@app.put("/courses/{course_id}")
def update_course(course_id: int, course: CreateCourse):
    for cou in courses:
        if cou["id"] != course_id and cou["code"] == course.code:
            raise HTTPException(
                status_code=409,
                detail="Course code already exists"
            )
    for cou in courses:
        if cou["id"] == course_id:
            cou["code"] = course.code
            cou["name"] = course.name
            cou["duration"] = course.duration
            cou["fee"] = course.fee
            return cou
    raise HTTPException(
        status_code=404,
        detail=f"Mã {course_id} không tồn tại"
    )


@app.get("/courses")
def search_course(
    keyword: str | None = None,
    min_fee: int | None = None,
    max_fee: int | None = None
):
    list_empty = courses
    if keyword:
        list_empty = [
            c for c in courses if keyword.lower() in c["code"].lower() or keyword.lower() in c["name"].lower()
        ]
    if min_fee:
        list_empty = [
            c for c in list_empty if c["fee"] >= min_fee
        ]
    if max_fee:
        list_empty = [
            c for c in list_empty if c["fee"] <= max_fee
        ]
    return list_empty


@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    for cou in courses:
        if cou["id"] == course_id:
            courses.remove(cou)
            return courses
    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )
