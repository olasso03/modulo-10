from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class LibroBase(BaseModel):
    titulo: str = Field(..., min_length=1, max_length=255)
    autor: str = Field(..., min_length=1, max_length=255)
    isbn: Optional[str] = Field(None, max_length=20)
    genero: Optional[str] = Field(None, max_length=100)
    descripcion: Optional[str] = None
    fecha_publicacion: Optional[str] = None
    disponible: bool = True

class LibroCreate(LibroBase):
    pass

class LibroUpdate(BaseModel):
    titulo: Optional[str] = Field(None, min_length=1, max_length=255)
    autor: Optional[str] = Field(None, min_length=1, max_length=255)
    isbn: Optional[str] = Field(None, max_length=20)
    genero: Optional[str] = Field(None, max_length=100)
    descripcion: Optional[str] = None
    fecha_publicacion: Optional[str] = None
    disponible: Optional[bool] = None

class Libro(LibroBase):
    id: int
    fecha_agregado: datetime
    fecha_actualizado: Optional[datetime] = None
    
    class Config:
        from_attributes = True
