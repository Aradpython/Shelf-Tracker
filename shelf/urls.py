from django.urls import path
from . import views


urlpatterns = [
    path('', views.shelf_list, name='shelf-list'),
    path('add/<int:book_pk>', views.shelf_add, name='add-book-to-shelf'),
    path('entry/<int:pk>/edit', views.shelf_entry_edit, name='shelf-entry-edit'),
    path('entry/<int:pk>/delete', views.shelf_entry_remove, name='shelf-entry-remove')
]
