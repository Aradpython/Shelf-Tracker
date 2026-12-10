from django.urls import path
from . import views


urlpatterns = [
    path('', views.books_list, name='books-list'),
    path('<str:isbn>', views.book_detail, name='book-detail'),
]
