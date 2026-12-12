"""BookStore REST API: FastAPI + Pydantic v2, async CRUD with OpenAPI docs.

Run:   uvicorn main:app --reload
Docs:  http://127.0.0.1:8000/docs   (Swagger UI)
       http://127.0.0.1:8000/redoc  (ReDoc)
"""
import asyncio
from datetime import datetime, timezone
from typing import Annotated, Optional

from fastapi import FastAPI, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(
    title="BookStore API",
    description="Asynchronous CRUD API for managing books, with validation and filtering.",
    version="1.0.0",
)


# --------------------------------------------------------------------------
# Schemas
# --------------------------------------------------------------------------
class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, examples=["Dune"])
    author: str = Field(..., min_length=1, max_length=100, examples=["Frank Herbert"])
    isbn: str = Field(
        ...,
        pattern=r"^(?:\d{10}|\d{13})$",
        description="ISBN-10 or ISBN-13, digits only",
        examples=["9780441013593"],
    )
    genre: Optional[str] = Field(default=None, max_length=50, examples=["Sci-Fi"])
    published_year: int = Field(..., ge=1000, le=datetime.now().year, examples=[1965])
    price: float = Field(..., gt=0, le=10_000, examples=[12.99])
    in_stock: bool = True


class BookCreate(BookBase):
    """Payload for POST and PUT (full replacement)."""


class BookPatch(BaseModel):
    """Payload for PATCH: every field optional."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    author: Optional[str] = Field(default=None, min_length=1, max_length=100)
    isbn: Optional[str] = Field(default=None, pattern=r"^(?:\d{10}|\d{13})$")
    genre: Optional[str] = Field(default=None, max_length=50)
    published_year: Optional[int] = Field(default=None, ge=1000, le=datetime.now().year)
    price: Optional[float] = Field(default=None, gt=0, le=10_000)
    in_stock: Optional[bool] = None


class Book(BookBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime


class ErrorResponse(BaseModel):
    detail: str


# --------------------------------------------------------------------------
# In-memory store (swap for an async DB layer in production)
# --------------------------------------------------------------------------
_books: dict[int, Book] = {}
_next_id = 1
_lock = asyncio.Lock()


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _isbn_taken(isbn: str, exclude_id: Optional[int] = None) -> bool:
    return any(b.isbn == isbn and b.id != exclude_id for b in _books.values())


async def _get_or_404(book_id: int) -> Book:
    book = _books.get(book_id)
    if book is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Book {book_id} not found")
    return book


# --------------------------------------------------------------------------
# Endpoints
# --------------------------------------------------------------------------
@app.post(
    "/books",
    response_model=Book,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"model": ErrorResponse}},
    tags=["Books"],
    summary="Create a book",
)
async def create_book(payload: BookCreate) -> Book:
    global _next_id
    async with _lock:
        if _isbn_taken(payload.isbn):
            raise HTTPException(status.HTTP_409_CONFLICT, "A book with this ISBN already exists")
        now = _now()
        book = Book(id=_next_id, created_at=now, updated_at=now, **payload.model_dump())
        _books[book.id] = book
        _next_id += 1
    return book


@app.get("/books", response_model=list[Book], tags=["Books"], summary="List / filter books")
async def list_books(
    author: Annotated[Optional[str], Query(description="Case-insensitive author substring")] = None,
    title: Annotated[Optional[str], Query(description="Case-insensitive title substring")] = None,
    genre: Annotated[Optional[str], Query(description="Exact genre (case-insensitive)")] = None,
    min_year: Annotated[Optional[int], Query(ge=1000)] = None,
    max_year: Annotated[Optional[int], Query(ge=1000)] = None,
    min_price: Annotated[Optional[float], Query(ge=0)] = None,
    max_price: Annotated[Optional[float], Query(ge=0)] = None,
    in_stock: Optional[bool] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[Book]:
    if min_year is not None and max_year is not None and min_year > max_year:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "min_year cannot exceed max_year")
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "min_price cannot exceed max_price")

    results = list(_books.values())
    if author:
        results = [b for b in results if author.lower() in b.author.lower()]
    if title:
        results = [b for b in results if title.lower() in b.title.lower()]
    if genre:
        results = [b for b in results if b.genre and b.genre.lower() == genre.lower()]
    if min_year is not None:
        results = [b for b in results if b.published_year >= min_year]
    if max_year is not None:
        results = [b for b in results if b.published_year <= max_year]
    if min_price is not None:
        results = [b for b in results if b.price >= min_price]
    if max_price is not None:
        results = [b for b in results if b.price <= max_price]
    if in_stock is not None:
        results = [b for b in results if b.in_stock == in_stock]
    return results[skip : skip + limit]


@app.get(
    "/books/{book_id}",
    response_model=Book,
    responses={404: {"model": ErrorResponse}},
    tags=["Books"],
    summary="Get a book by ID",
)
async def get_book(book_id: int) -> Book:
    return await _get_or_404(book_id)


@app.put(
    "/books/{book_id}",
    response_model=Book,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
    tags=["Books"],
    summary="Replace a book",
)
async def replace_book(book_id: int, payload: BookCreate) -> Book:
    async with _lock:
        existing = await _get_or_404(book_id)
        if _isbn_taken(payload.isbn, exclude_id=book_id):
            raise HTTPException(status.HTTP_409_CONFLICT, "A book with this ISBN already exists")
        updated = Book(
            id=book_id,
            created_at=existing.created_at,
            updated_at=_now(),
            **payload.model_dump(),
        )
        _books[book_id] = updated
    return updated


@app.patch(
    "/books/{book_id}",
    response_model=Book,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
    tags=["Books"],
    summary="Partially update a book",
)
async def patch_book(book_id: int, payload: BookPatch) -> Book:
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "No fields supplied to update")
    async with _lock:
        existing = await _get_or_404(book_id)
        if "isbn" in changes and _isbn_taken(changes["isbn"], exclude_id=book_id):
            raise HTTPException(status.HTTP_409_CONFLICT, "A book with this ISBN already exists")
        updated = existing.model_copy(update={**changes, "updated_at": _now()})
        _books[book_id] = updated
    return updated


@app.delete(
    "/books/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ErrorResponse}},
    tags=["Books"],
    summary="Delete a book",
)
async def delete_book(book_id: int) -> Response:
    async with _lock:
        await _get_or_404(book_id)
        del _books[book_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
