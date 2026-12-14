from django.shortcuts import render, get_object_or_404
from shelf.models import ShelfEntry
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