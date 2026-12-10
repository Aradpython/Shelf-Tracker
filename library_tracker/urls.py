from django.urls import path, include
from django.contrib import admin


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('users.urls')),
    path('shelf/', include('shelf.urls')),
    path('books/', include('books.urls')),
]
