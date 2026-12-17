from django.contrib.auth.models import User
from django.db import models


class BlogPost(models.Model):
    """A blog post written by a user."""
    title = models.CharField(max_length=200)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        ordering = ["-date_added"]

    def __str__(self):
        """Return a string representation of the model."""
        return self.title
