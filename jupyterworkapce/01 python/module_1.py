from pydantic import BaseModel

class Employee(BaseModel):
    id: int
    name: str
    salary: float

emp = Employee(
    id=101,
    name="John",
    salary=75000
)

print(emp)