"""
Tests for Pydantic/SQLModel schemas validation.
Ensures data validation works correctly for API input/output.
"""

import pytest
from pydantic import ValidationError

from app.infrastructure.schemas.book import BookCreate, BookResponse, BookUpdate


class TestBookCreateSchema:
    """Tests for BookCreate schema validation."""

    def test_valid_book_create_with_all_fields(self):
        """Test creating a valid BookCreate with all fields."""
        book = BookCreate(
            title="Clean Architecture",
            author="Robert C. Martin",
            description="A guide to software architecture",
        )
        assert book.title == "Clean Architecture"
        assert book.author == "Robert C. Martin"
        assert book.description == "A guide to software architecture"

    def test_valid_book_create_without_description(self):
        """Test creating a valid BookCreate without optional description."""
        book = BookCreate(title="Design Patterns", author="Gang of Four")
        assert book.title == "Design Patterns"
        assert book.author == "Gang of Four"
        assert book.description is None

    def test_invalid_book_create_missing_title(self):
        """Test that missing title raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            BookCreate(author="Author Name")

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("title",) for error in errors)

    def test_invalid_book_create_missing_author(self):
        """Test that missing author raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            BookCreate(title="Title")

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("author",) for error in errors)

    def test_book_create_with_empty_strings(self):
        """Test BookCreate with empty strings (should be valid but may fail business logic)."""
        book = BookCreate(title="", author="")
        assert book.title == ""
        assert book.author == ""

    def test_book_create_with_special_characters(self):
        """Test BookCreate handles special characters."""
        book = BookCreate(
            title='Test: Special <>&" Characters',
            author="José García-Márquez",
            description="Symbols ©®™ and emojis 📚",
        )
        assert "José" in book.author
        assert "📚" in book.description

    def test_book_create_with_long_strings(self):
        """Test BookCreate with very long strings."""
        long_title = "A" * 1000
        long_author = "B" * 1000
        long_desc = "C" * 5000

        book = BookCreate(title=long_title, author=long_author, description=long_desc)
        assert len(book.title) == 1000
        assert len(book.author) == 1000
        assert len(book.description) == 5000


class TestBookUpdateSchema:
    """Tests for BookUpdate schema validation."""

    def test_valid_book_update(self):
        """Test creating a valid BookUpdate."""
        book = BookUpdate(
            title="Updated Title",
            author="Updated Author",
            description="Updated Description",
        )
        assert book.title == "Updated Title"
        assert book.author == "Updated Author"

    def test_book_update_inherits_from_create(self):
        """Test that BookUpdate has the same validation as BookCreate."""
        # Should require title and author
        with pytest.raises(ValidationError):
            BookUpdate(title="Only Title")


class TestBookResponseSchema:
    """Tests for BookResponse schema validation."""

    def test_valid_book_response(self):
        """Test creating a valid BookResponse."""
        book = BookResponse(
            id=1,
            title="Response Book",
            author="Response Author",
            description="Response Description",
        )
        assert book.id == 1
        assert book.title == "Response Book"

    def test_book_response_missing_id(self):
        """Test that BookResponse requires an ID."""
        with pytest.raises(ValidationError) as exc_info:
            BookResponse(title="No ID Book", author="Author")

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("id",) for error in errors)

    def test_book_response_with_none_description(self):
        """Test BookResponse with None description."""
        book = BookResponse(id=1, title="Title", author="Author", description=None)
        assert book.description is None

    def test_book_response_serialization(self):
        """Test that BookResponse can be serialized to dict."""
        book = BookResponse(
            id=1, title="Serializable Book", author="Author", description="Description"
        )
        data = book.model_dump()
        assert data["id"] == 1
        assert data["title"] == "Serializable Book"
        assert isinstance(data, dict)

    def test_book_response_json_serialization(self):
        """Test that BookResponse can be serialized to JSON."""
        book = BookResponse(
            id=1, title="JSON Book", author="Author", description="Description"
        )
        json_str = book.model_dump_json()
        assert isinstance(json_str, str)
        assert '"id":1' in json_str or '"id": 1' in json_str


class TestSchemaInteroperability:
    """Tests for schema interoperability and conversions."""

    def test_create_to_response_conversion(self):
        """Test converting BookCreate to BookResponse."""
        create_data = BookCreate(
            title="Test Book", author="Test Author", description="Test Description"
        )

        # Simulate what happens in the service layer
        response_data = BookResponse(id=1, **create_data.model_dump())

        assert response_data.id == 1
        assert response_data.title == create_data.title
        assert response_data.author == create_data.author
        assert response_data.description == create_data.description

    def test_update_preserves_optional_fields(self):
        """Test that BookUpdate properly handles optional fields."""
        update = BookUpdate(title="New Title", author="New Author")

        data = update.model_dump(exclude_unset=False)
        assert "description" in data
        assert data["description"] is None
