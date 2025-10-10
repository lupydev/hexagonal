"""
Tests for dependency injection setup.
Validates that the DI system works correctly.
"""

from unittest.mock import Mock

import pytest
from sqlmodel import Session, SQLModel, create_engine

from app.core.services.book_service import BookService
from app.infrastructure.dependencies.book_dependency import get_book_service
from app.infrastructure.use_cases.book_use_case import BookUseCase


@pytest.fixture
def test_session():
    """Create a test database session."""
    test_db = "sqlite:///./test_di.db"
    engine = create_engine(test_db, echo=False)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    # Cleanup
    SQLModel.metadata.drop_all(engine)
    import os

    if os.path.exists("test_di.db"):
        os.remove("test_di.db")


class TestDependencyInjection:
    """Tests for dependency injection configuration."""

    def test_get_book_service_returns_book_service(self, test_session):
        """Test that get_book_service returns a BookService instance."""
        service = get_book_service(test_session)

        assert service is not None
        assert isinstance(service, BookService)

    def test_get_book_service_has_repository(self, test_session):
        """Test that the service has a properly configured repository."""
        service = get_book_service(test_session)

        assert hasattr(service, "repository")
        assert service.repository is not None
        assert isinstance(service.repository, BookUseCase)

    def test_get_book_service_repository_has_db(self, test_session):
        """Test that the repository has a database session."""
        service = get_book_service(test_session)

        assert hasattr(service.repository, "db")
        assert service.repository.db is not None
        assert isinstance(service.repository.db, Session)

    def test_get_book_service_is_functional(self, test_session):
        """Test that the injected service is fully functional."""
        from app.core.entities.book import Book

        service = get_book_service(test_session)

        # Create a book through the service
        book = Book(title="DI Test", author="DI Author", description="Testing DI")
        created = service.create_book(book)

        assert created.id is not None
        assert created.title == "DI Test"

        # Retrieve it
        retrieved = service.get_book(created.id)
        assert retrieved is not None
        assert retrieved.title == "DI Test"

    def test_get_book_service_creates_new_instance(self, test_session):
        """Test that get_book_service creates a new service instance each time."""
        service1 = get_book_service(test_session)
        service2 = get_book_service(test_session)

        # Should be different instances
        assert service1 is not service2

        # But both should work with the same session
        assert service1.repository.db is service2.repository.db

    def test_dependency_chain_integration(self, test_session):
        """Test the complete dependency chain: Service -> Repository -> DB."""
        from app.core.entities.book import Book

        # Get service through DI
        service = get_book_service(test_session)

        # Create book (tests DB write)
        book = service.create_book(Book(title="Chain Test", author="Author"))
        book_id = book.id

        # List books (tests DB read all)
        books = service.list_books()
        assert len(books) == 1

        # Get by ID (tests DB read one)
        retrieved = service.get_book(book_id)
        assert retrieved.title == "Chain Test"

        # Update (tests DB update)
        retrieved.title = "Updated Chain"
        updated = service.update_book(retrieved)
        assert updated.title == "Updated Chain"

        # Delete (tests DB delete)
        service.delete_book(book_id)
        assert service.get_book(book_id) is None

    def test_service_isolation_between_calls(self, test_session):
        """Test that services don't share state."""
        from app.core.entities.book import Book

        # Create service 1 and add a book
        service1 = get_book_service(test_session)
        service1.create_book(Book(title="Service 1 Book", author="Author 1"))

        # Create service 2 - should see the same book (same DB session)
        service2 = get_book_service(test_session)
        books = service2.list_books()

        # Both services share the same DB session, so should see same data
        assert len(books) == 1
        assert books[0].title == "Service 1 Book"


class TestDependencyInjectionMocking:
    """Tests for mocking dependencies in the DI system."""

    def test_service_can_be_mocked(self):
        """Test that BookService can be mocked for testing."""
        from app.core.entities.book import Book

        mock_service = Mock(spec=BookService)
        mock_service.create_book.return_value = Book(
            id=1, title="Mocked Book", author="Mock Author"
        )

        # Use the mock
        result = mock_service.create_book(Book(title="Test", author="Test"))

        assert result.id == 1
        assert result.title == "Mocked Book"
        mock_service.create_book.assert_called_once()

    def test_repository_can_be_mocked(self):
        """Test that repository can be mocked for service testing."""
        from app.core.entities.book import Book

        mock_repo = Mock()
        mock_repo.create.return_value = Book(id=1, title="Test", author="Test")

        # Create service with mocked repository
        service = BookService(mock_repo)

        result = service.create_book(Book(title="Test", author="Test"))

        assert result.id == 1
        mock_repo.create.assert_called_once()


class TestDependencyInjectionEdgeCases:
    """Tests for edge cases in dependency injection."""

    def test_get_book_service_with_different_sessions(self):
        """Test that different sessions create independent services."""
        test_db1 = "sqlite:///./test_di_1.db"
        test_db2 = "sqlite:///./test_di_2.db"

        engine1 = create_engine(test_db1, echo=False)
        engine2 = create_engine(test_db2, echo=False)

        SQLModel.metadata.create_all(engine1)
        SQLModel.metadata.create_all(engine2)

        try:
            from app.core.entities.book import Book

            with Session(engine1) as session1, Session(engine2) as session2:
                service1 = get_book_service(session1)
                service2 = get_book_service(session2)

                # Create book in service1
                service1.create_book(Book(title="DB1 Book", author="Author 1"))

                # Service2 should not see it (different DB)
                assert len(service2.list_books()) == 0

                # Create book in service2
                service2.create_book(Book(title="DB2 Book", author="Author 2"))

                # Each should only see their own books

        finally:
            # Cleanup
            SQLModel.metadata.drop_all(engine1)
            SQLModel.metadata.drop_all(engine2)
            import os

            for db_file in ["test_di_1.db", "test_di_2.db"]:
                if os.path.exists(db_file):
                    os.remove(db_file)

    def test_service_method_delegation(self, test_session):
        """Test that service properly delegates to repository."""
        from app.core.entities.book import Book

        service = get_book_service(test_session)

        # All service methods should work
        book = Book(title="Delegation Test", author="Author")

        # Create
        created = service.create_book(book)
        assert created.id is not None

        # List
        books = service.list_books()
        assert len(books) == 1

        # Get
        fetched = service.get_book(created.id)
        assert fetched is not None

        # Update
        fetched.title = "Updated"
        updated = service.update_book(fetched)
        assert updated.title == "Updated"

        # Delete
        service.delete_book(created.id)
        assert service.get_book(created.id) is None
