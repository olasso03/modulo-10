from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.sql import func
from app.database.database import Base
from datetime import datetime

class Libro(Base):
    __tablename__ = "libros"
    
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(255), nullable=False, index=True)
    autor = Column(String(255), nullable=False)
    isbn = Column(String(20), unique=True, nullable=True)
    genero = Column(String(100), nullable=True)
    descripcion = Column(Text, nullable=True)
    fecha_publicacion = Column(String(10), nullable=True)
    disponible = Column(Boolean, default=True)
    fecha_agregado = Column(DateTime(timezone=True), server_default=func.now())
    fecha_actualizado = Column(DateTime(timezone=True), onupdate=func.now())
    
    class Config:
        from_attributes = True
