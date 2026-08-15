from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Materia(Base):
    __tablename__ = "materias"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    arquivos: Mapped[list["Arquivo"]] = relationship(
        back_populates="materia",
        cascade="all, delete-orphan",
    )


class Arquivo(Base):
    __tablename__ = "arquivos"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    nome: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    tipo: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    tamanho: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    texto_extraido: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    materia_id: Mapped[int] = mapped_column(
        ForeignKey("materias.id"),
        nullable=False,
    )

    materia: Mapped["Materia"] = relationship(
        back_populates="arquivos",
    )