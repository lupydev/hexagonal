from dataclasses import asdict

from sqlmodel import select

from app.core.entities.book import Book
from app.core.repositories.book_repository import BookRepository

from ..db.sqlite import SessionDep
from ..models.book import Book as BookTable


class BookUseCase(BookRepository):
    def __init__(self, db: SessionDep):
        """
        Initialize the repository with a database session.
        This follows dependency injection pattern for better testability.
        """
        self.db = db

    def create(self, book: Book) -> Book:
        """Create a new book in the database."""
        # Use __dict__ to support both dataclasses and Pydantic models
        book_data = (
            asdict(book) if hasattr(book, "__dataclass_fields__") else book.__dict__
        )
        db_book = BookTable(**book_data)
        self.db.add(db_book)
        self.db.commit()
        self.db.refresh(db_book)

        return Book(**db_book.model_dump())

    def get_all(self) -> list[Book]:
        """Retrieve all books from the database."""
        rows = self.db.exec(select(BookTable)).all()
        return [Book(**row.model_dump()) for row in rows]

    def get_by_id(self, book_id: int) -> Book | None:
        """Retrieve a book by its ID."""
        result = self.db.exec(select(BookTable).where(BookTable.id == book_id)).first()
        if result:
            return Book(**result.model_dump())
        return None

    def update(self, book: Book) -> Book:
        """Update an existing book in the database."""
        result = self.db.exec(select(BookTable).where(BookTable.id == book.id))
        db_book = result.first()
        if not db_book:
            raise ValueError(f"Book with id {book.id} not found")

        # Update fields
        db_book.title = book.title
        db_book.author = book.author
        db_book.description = book.description

        self.db.add(db_book)
        self.db.commit()
        self.db.refresh(db_book)

        return Book(
            id=db_book.id,
            title=db_book.title,
            author=db_book.author,
            description=db_book.description,
        )

    def delete(self, book_id: int) -> None:
        """Delete a book from the database."""
        result = self.db.exec(select(BookTable).where(BookTable.id == book_id))
        db_book = result.first()
        if not db_book:
            raise ValueError(f"Book with id {book_id} not found")

        self.db.delete(db_book)
        self.db.commit()
