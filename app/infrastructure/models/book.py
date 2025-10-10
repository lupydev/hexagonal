from sqlmodel import Field, SQLModel


class Book(SQLModel, table=True):
    """Modelo de persistencia para la tabla de libros.

    Este modelo representa la estructura de la tabla en la base de datos,
    incluyendo todas las restricciones y configuraciones de persistencia.

    Attributes:
        id (int): Clave primaria auto-incremental.
        title (str): Título del libro (NOT NULL, 1-255 caracteres).
        author (str): Autor del libro (NOT NULL, 1-255 caracteres).
        description (str | None): Descripción opcional (NULL permitido, max 1000 caracteres).
    """

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(min_length=1, max_length=255, nullable=False)
    author: str = Field(min_length=1, max_length=255, nullable=False)
    description: str | None = Field(default=None, max_length=1000, nullable=True)
