"""
Integration tests for Book API endpoints.
Tests the complete flow: HTTP request -> Router -> Service -> Repository
"""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from app.infrastructure.db.sqlite import get_db
from app.main import app


# Test database setup
@pytest.fixture(name="test_engine")
def test_engine_fixture():
    """Create a test database engine."""
    test_db_url = "sqlite:///./test_api.db"
    engine = create_engine(test_db_url, echo=False)
    SQLModel.metadata.create_all(engine)
    yield engine
    # Cleanup
    SQLModel.metadata.drop_all(engine)
    import os

    if os.path.exists("test_api.db"):
        os.remove("test_api.db")


@pytest.fixture(name="client")
def client_fixture(test_engine):
    """Create a test client with a test database."""

    def get_test_db():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_db] = get_test_db
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


class TestBookEndpoints:
    """Test suite for book CRUD endpoints."""

    def test_create_book_success(self, client):
        """Test creating a book successfully."""
        response = client.post(
            "/books/",
            json={
                "title": "Clean Code",
                "author": "Robert C. Martin",
                "description": "A Handbook of Agile Software Craftsmanship",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Clean Code"
        assert data["author"] == "Robert C. Martin"
        assert "id" in data
        assert data["id"] is not None

    def test_create_book_minimal(self, client):
        """Test creating a book with minimal required fields."""
        response = client.post(
            "/books/", json={"title": "Short Book", "author": "Author Name"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Short Book"
        assert data["description"] is None

    def test_create_book_missing_fields(self, client):
        """Test creating a book with missing required fields."""
        response = client.post("/books/", json={"title": "Only Title"})
        assert response.status_code == 422  # Validation error

    def test_list_books_empty(self, client):
        """Test listing books when database is empty."""
        response = client.get("/books/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_books_with_data(self, client):
        """Test listing books after creating some."""
        # Create test books
        books = [
            {"title": "Book 1", "author": "Author 1", "description": "Desc 1"},
            {"title": "Book 2", "author": "Author 2", "description": "Desc 2"},
            {"title": "Book 3", "author": "Author 3", "description": "Desc 3"},
        ]
        for book in books:
            client.post("/books/", json=book)

        # List all books
        response = client.get("/books/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert data[0]["title"] == "Book 1"

    def test_get_book_by_id_success(self, client):
        """Test retrieving a specific book by ID."""
        # Create a book
        create_response = client.post(
            "/books/",
            json={"title": "Test Book", "author": "Test Author", "description": "Test"},
        )
        book_id = create_response.json()["id"]

        # Get the book
        response = client.get(f"/books/{book_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == book_id
        assert data["title"] == "Test Book"

    def test_get_book_not_found(self, client):
        """Test getting a non-existent book returns 404."""
        response = client.get("/books/99999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Book not found"

    def test_update_book_success(self, client):
        """Test updating a book successfully."""
        # Create a book
        create_response = client.post(
            "/books/", json={"title": "Original Title", "author": "Original Author"}
        )
        book_id = create_response.json()["id"]

        # Update the book
        response = client.put(
            f"/books/{book_id}",
            json={
                "title": "Updated Title",
                "author": "Updated Author",
                "description": "New description",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["author"] == "Updated Author"
        assert data["description"] == "New description"

    def test_update_book_not_found(self, client):
        """Test updating a non-existent book returns 404."""
        response = client.put(
            "/books/99999", json={"title": "New Title", "author": "New Author"}
        )
        assert response.status_code == 404
        assert response.json()["detail"] == "Book not found"

    def test_delete_book_success(self, client):
        """Test deleting a book successfully."""
        # Create a book
        create_response = client.post(
            "/books/", json={"title": "To Delete", "author": "Author"}
        )
        book_id = create_response.json()["id"]

        # Delete the book
        response = client.delete(f"/books/{book_id}")
        assert response.status_code == 204

        # Verify it's deleted
        get_response = client.get(f"/books/{book_id}")
        assert get_response.status_code == 404

    def test_delete_book_idempotent(self, client):
        """Test deleting a non-existent book (should be idempotent)."""
        response = client.delete("/books/99999")
        # In a RESTful API, DELETE should be idempotent
        # Current implementation doesn't check, so it returns 204
        assert response.status_code == 204

    def test_full_crud_workflow(self, client):
        """Test complete CRUD workflow for a book."""
        # Create
        create_response = client.post(
            "/books/",
            json={
                "title": "Workflow Book",
                "author": "Workflow Author",
                "description": "Testing workflow",
            },
        )
        assert create_response.status_code == 201
        book_id = create_response.json()["id"]

        # Read
        read_response = client.get(f"/books/{book_id}")
        assert read_response.status_code == 200
        assert read_response.json()["title"] == "Workflow Book"

        # Update
        update_response = client.put(
            f"/books/{book_id}",
            json={
                "title": "Updated Workflow",
                "author": "Updated Author",
                "description": "Updated description",
            },
        )
        assert update_response.status_code == 200
        assert update_response.json()["title"] == "Updated Workflow"

        # Delete
        delete_response = client.delete(f"/books/{book_id}")
        assert delete_response.status_code == 204

        # Verify deletion
        verify_response = client.get(f"/books/{book_id}")
        assert verify_response.status_code == 404

    def test_create_multiple_books_different_ids(self, client):
        """Test that multiple books get different IDs."""
        ids = []
        for i in range(3):
            response = client.post(
                "/books/", json={"title": f"Book {i}", "author": f"Author {i}"}
            )
            ids.append(response.json()["id"])

        # All IDs should be unique
        assert len(ids) == len(set(ids))

    def test_special_characters_in_book_data(self, client):
        """Test that special characters are handled correctly."""
        response = client.post(
            "/books/",
            json={
                "title": "Test: A Book with 'Special' Characters & Symbols!",
                "author": "José García-Márquez",
                "description": "Contains émojis 📚 and symbols ©®™",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert "José" in data["author"]
        assert "📚" in data["description"]
