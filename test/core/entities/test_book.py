from app.core.entities.book import Book


def test_create_book_entity():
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
