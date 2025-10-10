"""
Tests for error handling in BookUseCase (repository implementation).
Tests database errors, edge cases, and error recovery.
"""

import pytest
from sqlmodel import Session, SQLModel, create_engine

from app.core.entities.book import Book
from app.infrastructure.use_cases.book_use_case import BookUseCase


@pytest.fixture
def session():
    """Create a test database session."""
    test_db = "sqlite:///./test_errors.db"
    engine = create_engine(test_db, echo=False)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    # Cleanup
    SQLModel.metadata.drop_all(engine)
    import os

    if os.path.exists("test_errors.db"):
        os.remove("test_errors.db")


class TestBookUseCaseErrorHandling:
    """Test error handling in BookUseCase."""

    def test_update_nonexistent_book_raises_error(self, session):
        """Test that updating a non-existent book raises ValueError."""
        repo = BookUseCase(session)

        non_existent_book = Book(
            id=99999, title="Non-existent", author="Ghost", description="Should fail"
        )

        with pytest.raises(ValueError) as exc_info:
            repo.update(non_existent_book)

        assert "not found" in str(exc_info.value).lower()
        assert "99999" in str(exc_info.value)

    def test_delete_nonexistent_book_raises_error(self, session):
        """Test that deleting a non-existent book raises ValueError."""
        repo = BookUseCase(session)

        with pytest.raises(ValueError) as exc_info:
            repo.delete(99999)

        assert "not found" in str(exc_info.value).lower()
        assert "99999" in str(exc_info.value)

    def test_get_by_id_nonexistent_returns_none(self, session):
        """Test that getting a non-existent book returns None."""
        repo = BookUseCase(session)
        result = repo.get_by_id(99999)
        assert result is None

    def test_create_book_without_id_generates_id(self, session):
        """Test that creating a book without ID generates one."""
        repo = BookUseCase(session)

        book = Book(title="Test", author="Author", description="Desc")
        assert book.id is None

        created = repo.create(book)
        assert created.id is not None
        assert created.id > 0

    def test_create_multiple_books_sequential_ids(self, session):
        """Test that multiple books get sequential IDs."""
        repo = BookUseCase(session)

        book1 = repo.create(Book(title="Book 1", author="Author 1"))
        book2 = repo.create(Book(title="Book 2", author="Author 2"))
        book3 = repo.create(Book(title="Book 3", author="Author 3"))

        # IDs should be sequential (SQLite auto-increment)
        assert book2.id > book1.id
        assert book3.id > book2.id

    def test_update_preserves_id(self, session):
        """Test that updating a book preserves its ID."""
        repo = BookUseCase(session)

        # Create a book
        original = repo.create(Book(title="Original", author="Author"))
        original_id = original.id

        # Update the book
        original.title = "Updated"
        updated = repo.update(original)

        assert updated.id == original_id

    def test_get_all_empty_database(self, session):
        """Test get_all on empty database returns empty list."""
        repo = BookUseCase(session)
        books = repo.get_all()
        assert books == []
        assert isinstance(books, list)

    def test_delete_and_verify_removal(self, session):
        """Test that delete actually removes the book."""
        repo = BookUseCase(session)

        # Create a book
        book = repo.create(Book(title="To Delete", author="Author"))
        book_id = book.id

        # Verify it exists
        assert repo.get_by_id(book_id) is not None

        # Delete it
        repo.delete(book_id)

        # Verify it's gone
        assert repo.get_by_id(book_id) is None

    def test_update_all_fields(self, session):
        """Test updating all fields of a book."""
        repo = BookUseCase(session)

        # Create
        book = repo.create(
            Book(
                title="Original Title",
                author="Original Author",
                description="Original Description",
            )
        )

        # Update all fields
        book.title = "New Title"
        book.author = "New Author"
        book.description = "New Description"

        updated = repo.update(book)

        assert updated.title == "New Title"
        assert updated.author == "New Author"
        assert updated.description == "New Description"

    def test_update_to_none_description(self, session):
        """Test updating description to None."""
        repo = BookUseCase(session)

        # Create with description
        book = repo.create(
            Book(title="Book", author="Author", description="Has description")
        )

        # Update to None
        book.description = None
        updated = repo.update(book)

        assert updated.description is None

    def test_create_with_special_characters(self, session):
        """Test creating books with special characters persists correctly."""
        repo = BookUseCase(session)

        book = repo.create(
            Book(
                title='Test: Special <>&" Characters',
                author="José García-Márquez",
                description="Emojis 📚 and symbols ©®™",
            )
        )

        # Retrieve and verify
        retrieved = repo.get_by_id(book.id)
        assert "José" in retrieved.author
        assert "📚" in retrieved.description
        assert "<>&" in retrieved.title

    def test_create_with_very_long_text(self, session):
        """Test creating books with very long text."""
        repo = BookUseCase(session)

        long_desc = "A" * 10000
        book = repo.create(
            Book(title="Long Book", author="Author", description=long_desc)
        )

        retrieved = repo.get_by_id(book.id)
        assert len(retrieved.description) == 10000

    def test_transaction_rollback_on_error(self, session):
        """Test that errors don't corrupt the database state."""
        repo = BookUseCase(session)

        # Create a valid book
        book1 = repo.create(Book(title="Valid", author="Author"))

        # Try to update non-existent book (should fail)
        fake_book = Book(id=99999, title="Fake", author="Fake")

        with pytest.raises(ValueError):
            repo.update(fake_book)

        # Original book should still be there
        assert repo.get_by_id(book1.id) is not None
        assert repo.get_by_id(book1.id).title == "Valid"

    def test_multiple_sessions_isolation(self):
        """Test that multiple sessions work independently."""
        test_db = "sqlite:///./test_multi_session.db"
        engine = create_engine(test_db, echo=False)
        SQLModel.metadata.create_all(engine)

        try:
            # Session 1
            with Session(engine) as session1:
                repo1 = BookUseCase(session1)
                book1 = repo1.create(Book(title="Book 1", author="Author 1"))
                book1_id = book1.id

            # Session 2 - should see the committed book
            with Session(engine) as session2:
                repo2 = BookUseCase(session2)
                retrieved = repo2.get_by_id(book1_id)
                assert retrieved is not None
                assert retrieved.title == "Book 1"

        finally:
            # Cleanup
            SQLModel.metadata.drop_all(engine)
            import os

            if os.path.exists("test_multi_session.db"):
                os.remove("test_multi_session.db")

    def test_get_all_after_multiple_operations(self, session):
        """Test get_all returns correct results after CRUD operations."""
        repo = BookUseCase(session)

        # Create 3 books
        book1 = repo.create(Book(title="Book 1", author="Author 1"))
        repo.create(Book(title="Book 2", author="Author 2"))
        book3 = repo.create(Book(title="Book 3", author="Author 3"))

        # Update one
        book1.title = "Updated Book 1"
        repo.update(book1)

        # Delete one
        repo.delete(book3.id)

        # Get all should return 2 books
        all_books = repo.get_all()
        assert len(all_books) == 2

        titles = [b.title for b in all_books]
        assert "Updated Book 1" in titles
        assert "Book 2" in titles
        assert "Book 3" not in titles
