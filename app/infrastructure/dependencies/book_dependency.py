"""
Dependency injection functions for FastAPI.
Centralizes service initialization following SOLID principles.
"""

from typing import Annotated

from fastapi import Depends

from app.core.services.book_service import BookService
from app.infrastructure.db.sqlite import SessionDep
from app.infrastructure.use_cases.book_use_case import BookUseCase


def get_book_service(db: SessionDep) -> BookService:
    """
    Creates and returns a BookService instance with its dependencies.

    This function follows the Dependency Inversion Principle by injecting
    the repository implementation into the service.

    Args:
        db: Database session injected by FastAPI

    Returns:
        BookService: Configured service ready to use
    """
    repo = BookUseCase(db)
    return BookService(repo)


# Type alias for cleaner dependency injection
BookServiceDep = Annotated[BookService, Depends(get_book_service)]
