from abc import ABC, abstractmethod

from app.core.entities.book import Book


class BookRepository(ABC):
    @abstractmethod
    def create(self, book: Book) -> Book:
        pass

    @abstractmethod
    def get_all(self) -> list[Book]:
        pass

    @abstractmethod
    def get_by_id(self, book_id: int) -> Book | None:
        pass

    @abstractmethod
    def update(self, book: Book) -> Book:
        pass

    @abstractmethod
    def delete(self, book_id: int) -> None:
        pass
