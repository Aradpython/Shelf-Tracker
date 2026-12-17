from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .openlibrary import search as ol_search
from shelf.models import ShelfEntry
from django.contrib import messages
from .models import Book


def books_list(request):
    books = Book.objects.all()
    context = {
        'books':books,
    }
    return render(request, 'books/books-list.html', context=context)


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    entry = None
    if request.user.is_authenticated:
        entry = ShelfEntry.objects.filter(user=request.user, book=book).first()
    context = {
        'book':book,
        'entry':entry,
    }
    return render(request, 'books/book-detail.html', context=context)


def book_search(request):
    query = request.GET.get("q", "").strip()
    results = ol_search(query, 24) if query else []
    return render(request, "books/book-search.html", {
        "query": query,
        "results": results,
    })

@login_required
@require_POST
def book_add_from_search(request):
    data = request.POST

    title = data.get("title", "").strip()
    if not title:
        messages.error(request, "Couldn't add that book — missing title.")
        return redirect("book-search")

    isbn = data.get("isbn") or None
    fields = {
        "title": title,
        "author": data.get("author", "").strip(),
        "publisher": data.get("publisher", "").strip(),
        "cover_url": data.get("cover_url", "").strip(),
        "page_count": data.get("page_count") or None,
        "publication_date": data.get("publication_date") or None,
    }

    if isbn:
        book, _ = Book.objects.get_or_create(isbn=isbn, defaults=fields)
    else:
        book = Book.objects.create(isbn=None, **fields)

    entry, created = ShelfEntry.objects.get_or_create(
        user=request.user,
        book=book,
        defaults={"status": ShelfEntry.Status.WANT},
    )

    if created:
        messages.success(request, f'Added "{book.title}" to your shelf.')
    else:
        messages.info(request, f'"{book.title}" is already on your shelf.')

    return redirect("book-detail", pk=book.pk)
