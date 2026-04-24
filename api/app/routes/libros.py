from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.libro import Libro
from app.schemas import Libro as LibroSchema, LibroCreate, LibroUpdate
from typing import List

router = APIRouter(prefix="/books", tags=["books"])

@router.get("/", response_model=List[LibroSchema])
async def obtener_libros(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    disponible: bool = Query(None),
    db: Session = Depends(get_db)
):
    """Obtener lista de libros con paginación y filtros"""
    query = db.query(Libro)

    if disponible is not None:
        query = query.filter(Libro.disponible == disponible)

    libros = query.offset(skip).limit(limit).all()
    return libros

@router.get("/{libro_id}", response_model=LibroSchema)
async def obtener_libro(libro_id: int, db: Session = Depends(get_db)):
    """Obtener un libro específico por ID"""
    libro = db.query(Libro).filter(Libro.id == libro_id).first()
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return libro

@router.post("/", response_model=LibroSchema, status_code=201)
async def crear_libro(libro: LibroCreate, db: Session = Depends(get_db)):
    """Crear un nuevo libro"""
    db_libro = Libro(**libro.model_dump())
    db.add(db_libro)
    db.commit()
    db.refresh(db_libro)
    return db_libro

@router.put("/{libro_id}", response_model=LibroSchema)
async def actualizar_libro(
    libro_id: int,
    libro: LibroUpdate,
    db: Session = Depends(get_db)
):
    """Actualizar un libro existente"""
    db_libro = db.query(Libro).filter(Libro.id == libro_id).first()
    if not db_libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    update_data = libro.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_libro, field, value)

    db.add(db_libro)
    db.commit()
    db.refresh(db_libro)
    return db_libro

@router.delete("/{libro_id}", status_code=204)
async def eliminar_libro(libro_id: int, db: Session = Depends(get_db)):
    """Eliminar un libro"""
    db_libro = db.query(Libro).filter(Libro.id == libro_id).first()
    if not db_libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    db.delete(db_libro)
    db.commit()
    return None

@router.get("/search/title", response_model=List[LibroSchema])
async def buscar_por_titulo(
    titulo: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    """Buscar libros por título (búsqueda parcial)"""
    libros = db.query(Libro).filter(Libro.titulo.ilike(f"%{titulo}%")).all()
    return libros

@router.get("/search/author", response_model=List[LibroSchema])
async def buscar_por_autor(
    autor: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    """Buscar libros por autor (búsqueda parcial)"""
    libros = db.query(Libro).filter(Libro.autor.ilike(f"%{autor}%")).all()
    return libros
