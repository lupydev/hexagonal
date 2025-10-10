from app.core.entities.book import Book
from app.core.repositories.book_repository import BookRepository


class BookService:
    def __init__(self, repository: BookRepository):
        self.repository = repository

    def create_book(self, book: Book) -> Book:
        return self.repository.create(book)

    def list_books(self) -> list[Book]:
        return self.repository.get_all()

    def get_book(self, book_id: int) -> Book | None:
        return self.repository.get_by_id(book_id)

    def update_book(self, book: Book) -> Book:
        return self.repository.update(book)

    def delete_book(self, book_id: int) -> None:
        self.repository.delete(book_id)
