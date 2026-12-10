from django.shortcuts import render, get_object_or_404
from .models import Book


def books_list(request):
    books = Book.objects.all()
    context = {
        'books':books,
    }
    return render(request, 'books/books-list.html', context=context)

def book_detail(request, isbn):
    book = get_object_or_404(Book, isbn=isbn)
    context = {
        'book':book,
    }
    return render(request, 'books/book-detail.html', context=context)