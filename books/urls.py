from django.urls import path
from . import views


urlpatterns = [
    path('', views.books_list, name='books-list'),
    path('<int:pk>', views.book_detail, name='book-detail'),
    path("search/", views.book_search, name="book-search"),
    path("add-from-search/", views.book_add_from_search, name="book-add-from-search"),
]
