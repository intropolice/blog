from django.contrib.auth.forms import UserCreationForm


class CustomUserCreationForm(UserCreationForm):
    """Register a new user."""

    class Meta(UserCreationForm.Meta):
        fields = ("username", "password1", "password2")
