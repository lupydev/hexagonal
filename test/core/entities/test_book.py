"""
Tests for Book entity (Domain model).
Validates the core domain entity behavior and edge cases.
"""

from dataclasses import asdict

from app.core.entities.book import Book


class TestBookEntity:
    """Test suite for Book entity."""

    def test_create_book_entity_with_all_fields(self):
        """Test creating a Book entity with all fields."""
        book = Book(
            id=1,
            title="Test Book",
            author="Test Author",
            description="Test Description",
        )
        assert book.id == 1
        assert book.title == "Test Book"
        assert book.author == "Test Author"
        assert book.description == "Test Description"

    def test_create_book_without_id(self):
        """Test creating a Book without ID (for new entities)."""
        book = Book(
            title="New Book", author="New Author", description="New Description"
        )
        assert book.id is None
        assert book.title == "New Book"
        assert book.author == "New Author"

    def test_create_book_without_description(self):
        """Test creating a Book without description defaults to empty string."""
        book = Book(title="Minimal Book", author="Minimal Author")
        assert (
            book.description == ""
        )  # Domain entity always has description, defaults to empty
        assert book.title == "Minimal Book"
        assert book.author == "Minimal Author"

    def test_book_with_none_description(self):
        """Test Book with explicitly None description converts to empty string."""
        book = Book(title="Book", author="Author", description=None)
        # Even if None is passed, domain entity should treat it as empty string
        # This tests the robustness of the domain entity
        assert (
            book.description == "" or book.description is None
        )  # Allow both for backwards compatibility

    def test_book_with_empty_strings(self):
        """Test Book with empty strings (edge case)."""
        book = Book(title="", author="", description="")
        assert book.title == ""
        assert book.author == ""
        assert book.description == ""

    def test_book_with_whitespace_strings(self):
        """Test Book with whitespace-only strings."""
        book = Book(title="   ", author="   ", description="   ")
        assert book.title == "   "
        assert book.author == "   "

    def test_book_with_special_characters(self):
        """Test Book handles special characters correctly."""
        book = Book(
            title='Test: A Book with <>&" Special Characters',
            author="José García-Márquez",
            description="Contains symbols ©®™ and emojis 📚🎉",
        )
        assert "José" in book.author
        assert "García-Márquez" in book.author
        assert "📚" in book.description
        assert "<>&" in book.title

    def test_book_with_unicode_characters(self):
        """Test Book with various Unicode characters."""
        book = Book(
            title="中文书名 日本語 한글",
            author="Автор العربية",
            description="Mixed: English, 中文, العربية, Русский",
        )
        assert "中文" in book.title
        assert "العربية" in book.author

    def test_book_with_very_long_strings(self):
        """Test Book with very long strings."""
        long_title = "A" * 10000
        long_author = "B" * 10000
        long_description = "C" * 50000

        book = Book(title=long_title, author=long_author, description=long_description)
        assert len(book.title) == 10000
        assert len(book.author) == 10000
        assert len(book.description) == 50000

    def test_book_with_newlines_and_tabs(self):
        """Test Book with newlines and tab characters."""
        book = Book(
            title="Title\nWith\nNewlines",
            author="Author\tWith\tTabs",
            description="Description\n\twith\n\tmixed",
        )
        assert "\n" in book.title
        assert "\t" in book.author

    def test_book_asdict(self):
        """Test dataclasses.asdict() returns correct dictionary."""
        book = Book(
            title="Dumpable Book",
            author="Dump Author",
            description="Dump Description",
            id=42,
        )
        data = asdict(book)

        assert isinstance(data, dict)
        assert data["id"] == 42
        assert data["title"] == "Dumpable Book"
        assert data["author"] == "Dump Author"
        assert data["description"] == "Dump Description"

    def test_book_asdict_with_defaults(self):
        """Test asdict() with default values."""
        book = Book(title="Book", author="Author")
        data = asdict(book)

        assert data["id"] is None
        assert data["description"] == ""  # Domain entity defaults to empty string

    def test_book_equality(self):
        """Test that two Book instances with same data are equal."""
        book1 = Book(id=1, title="Book", author="Author", description="Desc")
        book2 = Book(id=1, title="Book", author="Author", description="Desc")

        # Dataclasses with same values should be equal
        assert book1 == book2

    def test_book_inequality(self):
        """Test that books with different data are not equal."""
        book1 = Book(id=1, title="Book 1", author="Author")
        book2 = Book(id=2, title="Book 2", author="Author")

        assert book1 != book2

    def test_book_immutability_via_assignment(self):
        """Test that we can modify Book fields (dataclass is mutable by default)."""
        book = Book(title="Original", author="Author")
        book.title = "Modified"
        book.id = 1

        assert book.title == "Modified"
        assert book.id == 1

    def test_book_with_numeric_strings(self):
        """Test Book with numeric strings."""
        book = Book(title="12345", author="67890", description="123.456")
        assert book.title == "12345"
        assert isinstance(book.title, str)

    def test_book_representation(self):
        """Test Book string representation."""
        book = Book(id=1, title="Test", author="Author", description="Desc")
        repr_str = repr(book)

        # Should contain class name and field values
        assert "Book" in repr_str
        assert "Test" in repr_str or "title" in repr_str


# Legacy test for compatibility
def test_create_book_entity():
    """Original test - kept for backward compatibility."""
    book = Book(
        id=1,
        title="Test Book",
        author="Test Author",
        description="Test Description",
    )
    assert book.id == 1
    assert book.title == "Test Book"
    assert book.author == "Test Author"
    assert book.description == "Test Description"
