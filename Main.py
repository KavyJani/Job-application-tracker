from datetime import date
from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from . import auth, models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Job Application Tracker API",
    description="REST API to track job applications, manage status pipelines, and filter follow-up dates with JWT authentication.",
    version="1.0.0",
)


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "docs": "/docs"}


# --- Auth Routes ---
@app.post(
    "/auth/register",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Authentication"],
)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered")
    user = models.User(
        email=user_in.email,
        hashed_password=auth.hash_password(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=schemas.Token, tags=["Authentication"])
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


# --- Job Application CRUD Routes ---
@app.post(
    "/applications",
    response_model=schemas.JobResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Applications"],
)
def create_application(
    job_in: schemas.JobCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    job = models.JobApplication(**job_in.model_dump(), owner_id=current_user.id)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@app.get(
    "/applications",
    response_model=List[schemas.JobResponse],
    tags=["Applications"],
)
def list_applications(
    status_filter: Optional[schemas.ApplicationStatus] = Query(
        None, alias="status", description="Filter by pipeline status"
    ),
    follow_up_before: Optional[date] = Query(
        None, description="Return jobs with follow-up date on or before YYYY-MM-DD"
    ),
    follow_up_after: Optional[date] = Query(
        None, description="Return jobs with follow-up date on or after YYYY-MM-DD"
    ),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    query = db.query(models.JobApplication).filter(
        models.JobApplication.owner_id == current_user.id
    )
    if status_filter:
        query = query.filter(models.JobApplication.status == status_filter.value)
    if follow_up_before:
        query = query.filter(models.JobApplication.follow_up_date <= follow_up_before)
    if follow_up_after:
        query = query.filter(models.JobApplication.follow_up_date >= follow_up_after)

    return query.order_by(models.JobApplication.applied_date.desc()).all()


@app.get(
    "/applications/{job_id}",
    response_model=schemas.JobResponse,
    tags=["Applications"],
)
def get_application(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    job = (
        db.query(models.JobApplication)
        .filter(
            models.JobApplication.id == job_id,
            models.JobApplication.owner_id == current_user.id,
        )
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Application not found")
    return job


@app.patch(
    "/applications/{job_id}",
    response_model=schemas.JobResponse,
    tags=["Applications"],
)
def update_application(
    job_id: int,
    job_in: schemas.JobUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    job = (
        db.query(models.JobApplication)
        .filter(
            models.JobApplication.id == job_id,
            models.JobApplication.owner_id == current_user.id,
        )
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Application not found")

    update_data = job_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "status" and value is not None:
            setattr(job, field, value.value)
        else:
            setattr(job, field, value)

    db.commit()
    db.refresh(job)
    return job


@app.delete(
    "/applications/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Applications"],
)
def delete_application(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    job = (
        db.query(models.JobApplication)
        .filter(
            models.JobApplication.id == job_id,
            models.JobApplication.owner_id == current_user.id,
        )
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Application not found")

    db.delete(job)
    db.commit()
    return None
