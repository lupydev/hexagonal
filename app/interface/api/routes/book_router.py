from fastapi import APIRouter, HTTPException, status

from app.infrastructure.dependencies.book_dependency import BookServiceDep
from app.infrastructure.schemas.book import (
    BookCreate,
    BookResponse,
    BookUpdate,
)

router = APIRouter(prefix="/books", tags=["Books"])


@router.post(
    "/",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_book(book: BookCreate, service: BookServiceDep):
    return service.create_book(book)


@router.get(
    "/",
    response_model=list[BookResponse],
    status_code=status.HTTP_200_OK,
)
def list_books(service: BookServiceDep):
    return service.list_books()


@router.get(
    "/{book_id}",
    response_model=BookResponse,
    status_code=status.HTTP_200_OK,
)
def get_book(book_id: int, service: BookServiceDep):
    book = service.get_book(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )
    return book


@router.put(
    "/{book_id}",
    response_model=BookResponse,
    status_code=status.HTTP_200_OK,
)
def update_book(book_id: int, book_data: BookUpdate, service: BookServiceDep):
    from app.core.entities.book import Book

    # Convert BookUpdate to Book entity with the ID from the path
    book = Book(
        id=book_id,
        title=book_data.title,
        author=book_data.author,
        description=book_data.description,
    )

    try:
        return service.update_book(book)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        ) from e


@router.delete(
    "/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_book(book_id: int, service: BookServiceDep):
    try:
        service.delete_book(book_id)
    except ValueError:
        # DELETE should be idempotent - deleting a non-existent resource is OK
        pass
