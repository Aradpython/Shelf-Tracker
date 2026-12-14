from django.urls import path
from . import views


urlpatterns = [
    path('', views.shelf_list, name='shelf-list'),
    path('add/<int:book_pk>', views.shelf_add, name='add-book-to-shelf'),
    path('entry/<int:pk>', views.shelf_entry_edit, name='shelf-entry-edit'),
]
