from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from pymongo import MongoClient
from bson import ObjectId

app = FastAPI(title="Student Management API")

# ---------------- DATABASE ----------------
client = MongoClient("mongodb://localhost:27017")
db = client["school_db"]

students_col = db["students"]
academics_col = db["academics"]


# ---------------- MODELS ----------------
class Student(BaseModel):
    name: str
    age: int
    course: str
    email: EmailStr


class Academic(BaseModel):
    name: str          # student name
    student_class: str
    subject: str
    marks: int


# =================================================
# =============== STUDENT CRUD ====================
# =================================================

# -------- CREATE STUDENT --------
@app.post("/students")
def create_student(student: Student):

    try:
        name = student.name.strip()
        course = student.course.strip()
        email = student.email.strip().lower()

        if name == "":
            raise HTTPException(400, "Name cannot be empty")

        if student.age <= 0 or student.age > 100:
            raise HTTPException(400, "Age must be between 1 and 100")

        if students_col.find_one({"email": email}):
            raise HTTPException(409, "Email already exists")

        student_data = {
            "name": name,
            "age": student.age,
            "course": course,
            "email": email
        }

        result = students_col.insert_one(student_data)

        return {
            "message": "Student created successfully",
            "student": {
                "id": str(result.inserted_id),
                **student_data
            }
        }

    except HTTPException:
        # re-raise known HTTP errors
        raise

    except Exception as e:
        # catch unexpected crashes
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


# -------- READ STUDENT(S) --------
@app.get("/students")
def get_students(id: str = None):

    if id:
        try:
            student = students_col.find_one({"_id": ObjectId(id)})
        except:
            raise HTTPException(400, "Invalid student ID")

        if not student:
            raise HTTPException(404, "Student not found")

        student["id"] = str(student["_id"])
        del student["_id"]
        return student

    students = []
    for s in students_col.find():
        s["id"] = str(s["_id"])
        del s["_id"]
        students.append(s)

    if not students:
        raise HTTPException(404, "No students found")

    return students


# -------- UPDATE STUDENT --------
@app.put("/students/{id}")
def update_student(id: str, student: Student):

    try:
        obj_id = ObjectId(id)
    except:
        raise HTTPException(400, "Invalid student ID")

    existing = students_col.find_one({"_id": obj_id})
    if not existing:
        raise HTTPException(404, "Student not found")

    name = student.name.strip()
    course = student.course.strip()
    email = student.email.strip().lower()

    if name == "" or course == "":
        raise HTTPException(400, "Name and course cannot be empty")

    if email != existing["email"]:
        if students_col.find_one({"email": email}):
            raise HTTPException(409, "Email already used")

    students_col.update_one(
        {"_id": obj_id},
        {"$set": {
            "name": name,
            "age": student.age,
            "course": course,
            "email": email
        }}
    )

    return {"message": "Student updated successfully"}


# -------- DELETE STUDENT --------
@app.delete("/students/{id}")
def delete_student(id: str):

    try:
        obj_id = ObjectId(id)
    except:
        raise HTTPException(400, "Invalid student ID")

    result = students_col.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "Student not found")

    return {"message": "Student deleted successfully"}


# =================================================
# ============= ACADEMIC CRUD =====================
# =================================================

# -------- CREATE ACADEMIC DETAILS --------
@app.post("/academics")
def create_academic(academic: Academic):

    name = academic.name.strip()
    student_class = academic.student_class.strip()
    subject = academic.subject.strip()

    if name == "" or student_class == "" or subject == "":
        raise HTTPException(400, "Fields cannot be empty")

    if academic.marks < 0 or academic.marks > 100:
        raise HTTPException(400, "Marks must be between 0 and 100")

    if not students_col.find_one({"name": name}):
        raise HTTPException(404, "Student does not exist")

    academic_data = {
        "name": name,
        "class": student_class,
        "subject": subject,
        "marks": academic.marks
    }

    academics_col.insert_one(academic_data)

    return {
        "message": "Academic details added successfully",
        "academic": academic_data
    }


# -------- READ ACADEMIC DETAILS --------
@app.get("/academics")
def get_academics(name: str = None):

    if name:
        academics = list(academics_col.find({"name": name}, {"_id": 0}))
        if not academics:
            raise HTTPException(404, "No academic records found")
        return academics

    academics = []
    for a in academics_col.find():
        a["id"] = str(a["_id"])
        del a["_id"]
        academics.append(a)

    if not academics:
        raise HTTPException(404, "No academic records found")

    return academics


# -------- UPDATE ACADEMIC DETAILS --------
@app.put("/academics/{id}")
def update_academic(id: str, academic: Academic):

    try:
        obj_id = ObjectId(id)
    except:
        raise HTTPException(400, "Invalid academic ID")

    if academic.marks < 0 or academic.marks > 100:
        raise HTTPException(400, "Marks must be between 0 and 100")

    academics_col.update_one(
        {"_id": obj_id},
        {"$set": {
            "class": academic.student_class.strip(),
            "subject": academic.subject.strip(),
            "marks": academic.marks
        }}
    )

    return {"message": "Academic details updated successfully"}


# -------- DELETE ACADEMIC DETAILS --------
@app.delete("/academics/{id}")
def delete_academic(id: str):

    try:
        obj_id = ObjectId(id)
    except:
        raise HTTPException(400, "Invalid academic ID")

    result = academics_col.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "Academic record not found")

    return {"message": "Academic record deleted successfully"}
