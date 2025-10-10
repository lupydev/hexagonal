from sqlmodel import Field, SQLModel


class BookCreate(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default="", max_length=1000)


class BookResponse(BookCreate):
    id: int


class BookUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    author: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default="", max_length=1000)
