import os

import pytest
from sqlmodel import Session, SQLModel, create_engine

from app.core.entities.book import Book
from app.infrastructure.use_cases.book_use_case import BookUseCase


@pytest.fixture
def session():
    test_db = "sqlite:///./test_books.db"
    engine = create_engine(test_db, echo=False)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    os.remove("test_books.db")


def test_create_and_get_all(session):
    repo = BookUseCase(session)
    book = Book(title="Test", author="A", description="Desc")
    created = repo.create(book)
    assert created.id is not None
    books = repo.get_all()
    assert len(books) == 1


def test_get_by_id(session):
    repo = BookUseCase(session)
    book = repo.create(Book(title="X", author="Y", description="D"))
    fetched = repo.get_by_id(book.id)
    assert fetched.title == "X"


def test_update_and_delete(session):
    repo = BookUseCase(session)
    book = repo.create(Book(title="Old", author="A", description="D"))
    book.title = "New"
    updated = repo.update(book)
    assert updated.title == "New"
    repo.delete(book.id)
    assert repo.get_by_id(book.id) is None
