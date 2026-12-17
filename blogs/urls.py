"""Defines URL patterns for blogs."""

from django.urls import path

from . import views

app_name = "blogs"
urlpatterns = [
    # Home page
    path("", views.index, name="index"),
    # Page for adding a new post
    path("posts/new/", views.new_post, name="new_post"),
    # Page for editing a post
    path("posts/<int:post_id>/edit/", views.edit_post, name="edit_post"),
]
