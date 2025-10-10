import pytest

from app.core.entities.book import Book
from app.core.repositories.book_repository import BookRepository
from app.core.services.book_service import BookService


class FakeBookRepository(BookRepository):
    def __init__(self):
        self.books = []
        self.counter = 1

    def create(self, book: Book) -> Book:
        book.id = self.counter
        self.counter += 1
        self.books.append(book)
        return book

    def get_all(self):
        return self.books

    def get_by_id(self, book_id: int):
        for book in self.books:
            if book.id == book_id:
                return book
        return None

    def update(self, book: Book) -> Book:
        for i, b in enumerate(self.books):
            if b.id == book.id:
                self.books[i] = book
                return book
        return None

    def delete(self, book_id: int):
        self.books = [b for b in self.books if b.id != book_id]


@pytest.fixture
def service():
    repo = FakeBookRepository()
    return BookService(repo)


def test_create_and_get_book(service):
    book = Book(title="Book 1", author="Author", description="Desc")
    created = service.create_book(book)
    assert created.id == 1
    assert service.get_book(1).title == "Book 1"


def test_list_books(service):
    service.create_book(Book(title="A", author="B", description="D"))
    books = service.list_books()
    assert len(books) == 1


def test_update_book(service):
    book = service.create_book(Book(title="A", author="B", description="D"))
    book.title = "Updated"
    updated = service.update_book(book)
    assert updated.title == "Updated"


def test_delete_book(service):
    book = service.create_book(Book(title="A", author="B", description="D"))
    service.delete_book(book.id)
    assert service.get_book(book.id) is None
