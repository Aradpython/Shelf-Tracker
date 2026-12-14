from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
from books.models import Book
from django.db import models


class ShelfEntry(models.Model):
    ''' A entry of a book for user shelves. '''
    class Status(models.TextChoices):
        WANT = 'want', 'Want to read'
        READING = 'reading', 'Reading'
        FINISHED = 'finished', 'Finished'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='shelf_entries')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='shelf_entries')
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.WANT)

    rating = models.PositiveSmallIntegerField(
        null=True, blank=True,
        choices=[(i, str(i)) for i in range(1, 6)],
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    review = models.TextField(blank=True)

    started_at = models.DateField(null=True, blank=True)
    finished_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'book'],
                name='unique_entry_per_user_per_book'
            )
        ]

    def __str__(self):
        return f"{self.user} · {self.book.title} ({self.get_status_display()})"