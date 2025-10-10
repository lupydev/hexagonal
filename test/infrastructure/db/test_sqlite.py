from sqlmodel import Session, SQLModel, create_engine

from app.core.entities.book import Book
from app.infrastructure.use_cases.book_use_case import BookUseCase


def test_sqlite_repository_create_and_get_all(tmp_path):
    db_path = tmp_path / "test.db"
    test_db_url = f"sqlite:///{db_path}"
    engine = create_engine(test_db_url, echo=False)
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        repo = BookUseCase(session)

        book = Book(
            title="Domain Driven Design",
            author="Eric Evans",
            description="DDD concepts",
        )
        repo.create(book)
        books = repo.get_all()

        assert len(books) == 1
        assert books[0].title == "Domain Driven Design"
