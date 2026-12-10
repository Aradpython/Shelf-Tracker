from django.core.validators import RegexValidator
from django.db import models


class Book(models.Model):
    ''' A book model for book objects '''
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, blank=True)
    isbn = models.CharField(
        max_length=17,
        unique=True,
        null=True,
        blank=True,
        validators=[RegexValidator(r"^[\d-]{10,17}$", "Enter a valid ISBN.")],
    )
    author = models.CharField(max_length=255, blank=True)
    publisher = models.CharField(max_length=255, blank=True)
    publication_date = models.DateField(blank=True, null=True)
    edition_number = models.PositiveIntegerField(null=True, blank=True)
    page_count = models.PositiveIntegerField(null=True, blank=True)
    # genre - to be added
    description = models.TextField(blank=True)
    cover_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title']
        indexes = [
            models.Index(fields=["title"]),
            models.Index(fields=["author"]),
        ]

    def __str__(self):
        return f"{self.title} by {self.author}" if self.author else self.title

    def clean(self):
        super().clean()
        if not self.isbn:
            self.isbn = None
    
    def save(self, *args, **kwargs):
        if not self.isbn:
            self.isbn = None
        super().save(*args, **kwargs)