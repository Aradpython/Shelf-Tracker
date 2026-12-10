from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ''' A profile class used to hold metadata for users. '''
    bio = models.TextField(blank=True)
    reading_goal = models.PositiveIntegerField(blank=True, null=True)
    is_public = models.BooleanField(default=False)

    