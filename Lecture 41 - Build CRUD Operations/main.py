from fastapi import FastAPI, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from database import get_db
from sqlalchemy import select, func
from models.students import Student
from schema import (
        StudentResponseSchema, 
        StudentSchema, 
        StudentCreateSchema,
        StudentUpdateSchema,
        StudentPaginatedResponseSchema,
        StudentQueryParams
    )
from enums import SortField, SortOrder
from typing import Annotated

app = FastAPI()

SORT_COLUMNS = {
    SortField.ID: Student.id,
    SortField.NAME: Student.name,
    SortField.EMAIL: Student.email
}

# @app.get('/students', response_model=StudentResponseSchema)
# def get_students(db: Session = Depends(get_db)):
#     stmt = select(Student).where(Student.is_deleted.is_(False)).order_by(Student.id).limit(10)
#     students = db.scalars(stmt).all()

#     return {
#         "students": students
#     }


@app.get('/students', response_model=StudentPaginatedResponseSchema)
def get_students(
        params: Annotated[StudentQueryParams, Query()],
        db: Session = Depends(get_db)
    ):

    filters = [Student.is_deleted.is_(False)]

    if params.name and params.name.strip():
        filters.append(Student.name.ilike(f'%{params.name.strip()}%'))

    if params.email and params.email.strip():
        filters.append(Student.email.ilike(f'%{params.email.strip()}%'))

    total_stmt = select(func.count()).select_from(Student).where(*filters)
    total = db.scalar(total_stmt) or 0

    column = SORT_COLUMNS[params.sort_by]
    order_expr = column.desc() if params.order == SortOrder.DESC else column.asc()

    stmt = (
        select(Student)
        .where(*filters)
        .order_by(order_expr, Student.id.asc())
        .offset(params.offset)
        .limit(params.limit)
    )
    students = db.scalars(stmt).all()

    return {
        "total": total,
        "limit": params.limit,
        "offset": params.offset,
        "students": students
    }



@app.get('/students/{student_id}', response_model=StudentSchema)
def get_student_by_id(student_id: int, db: Session = Depends(get_db)):
    stmt = select(Student).where(
        Student.is_deleted.is_(False),
        Student.id == student_id)
    student = db.scalars(stmt).first()

    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    
    return student


@app.post(
            '/students', 
            response_model=StudentSchema, 
            status_code=status.HTTP_201_CREATED
        )
def create_student(data: StudentCreateSchema, db: Session = Depends(get_db)):
    student = Student(name=data.name, email=data.email)
    db.add(student)
    db.commit()
    db.refresh(student)

    return student


@app.patch('/students/{student_id}', response_model=StudentSchema)
def update_student(student_id: int, data: StudentUpdateSchema, db: Session = Depends(get_db)):
    stmt = select(Student).where(
        Student.is_deleted.is_(False),
        Student.id == student_id)
    student = db.scalars(stmt).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)

    return student
    

@app.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def student_delete(student_id: int, db: Session = Depends(get_db)):
    stmt = select(Student).where(
        Student.is_deleted.is_(False),
        Student.id == student_id)
    student = db.scalars(stmt).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    student.is_deleted = True
    db.commit()

    return {'message': 'Student deleted successfully'}

