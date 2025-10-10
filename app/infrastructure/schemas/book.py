from sqlmodel import SQLModel


class BookCreate(SQLModel):
    title: str
    author: str
    description: str | None = None


class BookUpdate(BookCreate):
    pass


class BookResponse(BookCreate):
    id: int
