from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from .database import SessionLocal, engine, Base
from .models import Project, Place
from .schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    PlaceCreate,
    PlaceUpdate,
    PlaceResponse
)
from .art_api import get_artwork

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Travel Planner API")


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@app.post("/projects", response_model=ProjectResponse)
async def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db)
):

    if len(project.places) > 10:
        raise HTTPException(
            status_code=400,
            detail="Maximum 10 places allowed"
        )

    db_project = Project(
        name=project.name,
        description=project.description,
        start_date=project.start_date
    )

    db.add(db_project)
    db.commit()
    db.refresh(db_project)

    external_ids = set()

    for place in project.places:

        if place.external_id in external_ids:
            raise HTTPException(
                status_code=409,
                detail="Duplicate places are not allowed"
            )

        external_ids.add(place.external_id)

        artwork = await get_artwork(place.external_id)

        if not artwork:
            raise HTTPException(
                status_code=404,
                detail=f"Artwork {place.external_id} not found"
            )

        db_place = Place(
            project_id=db_project.id,
            external_id=place.external_id,
            title=artwork["title"]
        )

        db.add(db_place)

    db.commit()
    db.refresh(db_project)

    return db_project


@app.get("/projects", response_model=list[ProjectResponse])
def get_projects(db: Session = Depends(get_db)):
    return db.query(Project).all()


@app.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    return project


@app.patch("/projects/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    data: ProjectUpdate,
    db: Session = Depends(get_db)
):

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    if data.name is not None:
        project.name = data.name

    if data.description is not None:
        project.description = data.description

    if data.start_date is not None:
        project.start_date = data.start_date

    db.commit()
    db.refresh(project)

    return project


@app.delete("/projects/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db)
):

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    visited_exists = any(
        place.visited for place in project.places
    )

    if visited_exists:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete project with visited places"
        )

    db.delete(project)
    db.commit()

    return {"message": "Project deleted"}


@app.post(
    "/projects/{project_id}/places",
    response_model=PlaceResponse
)
async def add_place(
    project_id: int,
    place: PlaceCreate,
    db: Session = Depends(get_db)
):

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    if len(project.places) >= 10:
        raise HTTPException(
            status_code=400,
            detail="Maximum 10 places allowed"
        )

    duplicate = db.query(Place).filter(
        Place.project_id == project_id,
        Place.external_id == place.external_id
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Place already exists in project"
        )

    artwork = await get_artwork(place.external_id)

    if not artwork:
        raise HTTPException(
            status_code=404,
            detail="Artwork not found"
        )

    db_place = Place(
        project_id=project_id,
        external_id=place.external_id,
        title=artwork["title"]
    )

    db.add(db_place)
    db.commit()
    db.refresh(db_place)

    return db_place


@app.get(
    "/projects/{project_id}/places",
    response_model=list[PlaceResponse]
)
def get_places(
    project_id: int,
    db: Session = Depends(get_db)
):

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    return project.places


@app.get(
    "/projects/{project_id}/places/{place_id}",
    response_model=PlaceResponse
)
def get_place(
    project_id: int,
    place_id: int,
    db: Session = Depends(get_db)
):

    place = db.query(Place).filter(
        Place.project_id == project_id,
        Place.id == place_id
    ).first()

    if not place:
        raise HTTPException(
            status_code=404,
            detail="Place not found"
        )

    return place


@app.patch(
    "/projects/{project_id}/places/{place_id}",
    response_model=PlaceResponse
)
def update_place(
    project_id: int,
    place_id: int,
    data: PlaceUpdate,
    db: Session = Depends(get_db)
):

    place = db.query(Place).filter(
        Place.project_id == project_id,
        Place.id == place_id
    ).first()

    if not place:
        raise HTTPException(
            status_code=404,
            detail="Place not found"
        )

    if data.notes is not None:
        place.notes = data.notes

    if data.visited is not None:
        place.visited = data.visited

    db.commit()

    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    project.is_completed = all(
        p.visited for p in project.places
    )

    db.commit()
    db.refresh(place)

    return place