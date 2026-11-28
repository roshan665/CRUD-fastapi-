"""
pydantic fundamental

"""
from pydantic import BaseModel, Field, EmailStr, field_validator, computed_field

"""class SimpleStudent(BaseModel):  #Pydantic Model.
    name : str
    age : int 
    marks : int

s = SimpleStudent(name="Arab", age=21, marks=90)
print(s.name, s.age, s.marks)
"""

"""
Field Rules
gt = greter then
ge = greter or equel
lt = less then
le = less or equel
"""

class RuleStudent(BaseModel):
    name : str = Field(..., min_length=2, max_length=50)  #... = required 
    age : int = Field(..., gt = 0, lt=100)                # 1 to  99
    marks : int  = Field(..., gt=0, le=100)               # 0 to 100
    course : str = "Python"                               # Default value is python
    phone : str | None = None                             # Optional field can be empty


s = RuleStudent(name = "Roshan Sahani", age =21, marks=77)
print(s.name)
print(s.age)
print(s.marks)
print(s.course)
print(s.phone)


"""
EmailStr
check the tex really look like an email
"""

class EmailStudent(BaseModel):
    name: str
    email: EmailStr

s = EmailStudent(name="Kabir Singh", email = "kabirsinght@gmail.com")

print(s.name)
print(s.email)

"""
Final Student Model
1. field_validator -> ouur own custom rule.
2. Computer_field -. a values pydantic calculate for us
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



s = Student(id = "S001",name="aarav sharma",age= 43,course ="python",marks=67,email="aaravsharma@gmail.com")

print(s.id)
print(s.name)
print(s.age)
print(s.course)
print(s.marks)
print(s.email)
print(s.grade) 


"""
Model_dump()
turn a model back into python dicionary 
"""

data = s.model_dump()
print(data)

"""
Check our real data(stuednts.json)
every student in our file will go through the student model
"""

import json

with open("students.json", "r") as file:
    raw = json.load(file)

    for student_id , info in raw.items():
        s = Student(id = student_id, **info)
        print(s.id, s.name, s.grade)

        