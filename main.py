from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, field_validator, computed_field, Field, EmailStr
from fastapi.middleware.cors import CORSMiddleware
import json

app = FastAPI()

#CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_headers=["*"],
    allow_methods=["*"]
)

"""
HTTP Method:
1. GET -> to just show or display any message on the website or the page
or on the applicatioon.
"""


@app.get('/') #Endpoint -> where on the URL the below message must be displayed.
def greet():
    return {"Hello and Welcome to Sheryians AI School"}


@app.get('/hello')
def hello():
    return {"This is Hello Page"}

#Helper Function 1.
def load_data():
    with open("students.json","r") as file:
        return json.load(file)

#Helper Function 2.
def save_data(data):
    with open("students.json", "w") as file:
        json.dump(data, file, indent=4) #indent=4 keeps the file readable

@app.get('/student')
def student():
    return load_data()

@app.get("/student/{student_id}")
def get_id(student_id:str = Path(..., description="The Id of the student", examples=["S001"])): # ... = compulsory
    data = load_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"Student with ID '{student_id}' not found"
        )
    return data[student_id]


#Querry Parameters

"""
http://127.0.0.1:8000/filter?course=Python
? -> after this our query is present
course=Python -> this is the key-value pair
"""


@app.get('/filter')
def filter_student(
    course : str = Query(None, description="show only srudents in this course", examples=["Python"])):
    data = load_data()

    if course is None:
        return data

    filtered = {}
    for student_id, info in data.items():
        if info["course"].lower() == course.lower():
            filtered[student_id] = info

    return filtered

SORT_FIELDS = ["marks", "age", "name"]
SORT_ORDER  = ["asc", "desc"]

@app.get('/sort')
def sort_students(
    sort_by : str = Query(None, description="Sort by marks, name, age",
    examples=["marks"]),
    order : str = Query("asc", description="asc or desc", examples=["asc", "desc"])
):
    #If the given sort_by input dosn't belongs to any (marks, age, name) we will raise an error.
    if sort_by not in SORT_FIELDS:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid sort_by '{sort_by}, Choose from {SORT_FIELDS}"
        )
    #If the given order input dosn't belongs to any (asc, desc) we will raise an error.
    if order not in SORT_ORDER:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid order '{order}. Choose from {SORT_ORDER}"
        )


    data = load_data()

     #step-1 Turn the dictionary into a list, putting the ID inside each student
    student = []
    for student_id , info in data.items():
        info['id'] = student_id
        student.append(info)

    #Step-2 Sort the list by the choosen field
    reverse = (order=="desc")
    sorted_students = sorted(student, key=lambda s: s[sort_by],reverse=reverse)

    return sorted_students

"""
Request Body

Post -> data comes in the body (a json object sent with the request)

when a function argument is a Pydentic model, 
fastApi read it from the body and validates automatically,
Bad Data -> 422
"""
class Student(BaseModel):
    id : str = Field(..., examples=["S001"])
    name : str = Field(..., min_length=2, max_length=50)
    age : int = Field(...,gt = 0, le = 100)
    course : str = Field(...,max_length=50)
    marks : int = Field(..., ge=0, le = 100)
    email : EmailStr


    # Coustome Rule : Name must contain only letters and spaces
    @field_validator("name")
    @classmethod
    def check_name (cls, value):
        if not value.replace(" ","").isalpha():
            raise ValueError("Name must contain only letters and spaces")
        return value.title()
    
    @computed_field
    @property
    def grade(self) -> str:
        if self.marks >= 90:
            return "A+"
        elif self.marks >= 80:
            return "A"
        elif self.marks >= 70:
            return "B"
        elif self.marks >=60:
            return "C"
        else:
            return "F"

        
@app.post('/create', status_code=201)
def create_Student(student: Student):
    data = load_data()

    if student.id in data :
        raise HTTPException(status_code=400, detail="Student id already exist")
    
    data[student.id] = student.model_dump(exclude ={"id","grade"})
    save_data(data)

    return {"message":"Student created Successfully",
            "student":student}

class StudentUpdate(BaseModel):
    name : str    | None = Field(None, min_length=2,max_length=50)
    age : int     |     None = Field(None, gt=0, lt= 100)
    course : str  | None = Field(None, max_length=50)
    marks : int   | None =Field(None, ge=0, le=100)
    email : EmailStr |None = None

@app.put("/update/{student_id}")
def update_student(
    student_update: StudentUpdate,
    student_id: str = Path(...,description="The id of the student",example=["S001"])):

    data = load_data()

    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"Student with id '{student_id}' not found"
        )

    # Step-1: The student as it is write now.
    existing = data[student_id]
 #   existing = {
 #       "name" : "Aarav Sharma",
  #      "age" : 20,
   #     "email" : "aaravsharma@example.com",
    #    "course" : "Python",
     #   "marks" : 92
    #}
    # Step-2: Only the fields the client actually sent
    update = student_update.model_dump(exclude_unset=True)
  # """ update = {
   #      "name" : "Aarav Sharma",
    #     "age" : 25,
     #    "email" : "aaravsharma@example.com",
      #   "course" : "FastApi",
       #  "marks" : 150
    #}"""

    # Step-3: Copy the new value on the top of old one
    for key , value in update.items():
        existing[key] = value # existing[age] = 25

        # Step-4: Check the final student again
        student = Student(id=student_id, **existing)
        data[student_id] = student.model_dump(exclude={"id","grade"})
        save_data(data)

        return  {"Message": "Student updated succefully","student":student}


# Delete 
@app.delete('/delete/{student_id}')
def delete_student(
        student_id: str = Path(...,description="The id of the student",example=["S001"])
        ):
    data = load_data()

    if student_id not in data:
        raise HTTPException(
            status_code =404,
            details=f"Student with id '{student_id}' not found"
        )
    del data[student_id]
    save_data(data)

    return {"message" : f"Student '{student_id}' deleted successfully"}
  