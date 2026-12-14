from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from models import *
from sqlalchemy import select
from schema import StudentResponseSchema, StudentSchema
from database import get_db


app = FastAPI()


@app.get('/students', response_model=StudentResponseSchema)
def get_students(db: Session = Depends(get_db)):    
    
    stmt = select(Student).order_by(Student.id).limit(10)
    result = db.scalars(stmt).all()

    # print(result)
    return {
        'students': result
    }
    

@app.get('/students/{student_id}', response_model=StudentSchema)
def get_student_details(student_id: int, db: Session = Depends(get_db)):
    stmt = select(Student).where(Student.id == student_id)
    student = db.scalars(stmt).first()

    return StudentSchema(id=student.id, name=student.name, email=student.email)