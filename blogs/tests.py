from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from .models import BlogPost

User = get_user_model()


class BlogPostModelTests(TestCase):
    def test_str_returns_title(self):
        user = User.objects.create_user(username="alice", password="testpass123")
        post = BlogPost.objects.create(title="My title", text="Body", owner=user)
        self.assertEqual(str(post), "My title")


class BlogViewsTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username="alice", password="testpass123")
        self.user2 = User.objects.create_user(username="bob", password="testpass123")

    def create_post(self, owner, title="Title", text="Text", days_offset=0):
        post = BlogPost.objects.create(title=title, text=text, owner=owner)
        if days_offset:
            BlogPost.objects.filter(pk=post.pk).update(
                date_added=timezone.now() + timedelta(days=days_offset)
            )
            post.refresh_from_db()
        return post

    def test_index_shows_posts_in_reverse_chronological_order(self):
        older = self.create_post(self.user1, title="Older", days_offset=-2)
        newer = self.create_post(self.user1, title="Newer", days_offset=0)
        middle = self.create_post(self.user1, title="Middle", days_offset=-1)

        response = self.client.get(reverse("blogs:index"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["posts"]), [newer, middle, older])

    def test_index_shows_empty_state_when_no_posts(self):
        response = self.client.get(reverse("blogs:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Пока нет публикаций")

    def test_posts_readable_without_login(self):
        post = self.create_post(self.user1, title="Public post", text="Visible to everyone")
        response = self.client.get(reverse("blogs:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Public post")
        self.assertContains(response, "Visible to everyone")

    def test_new_post_requires_login(self):
        response = self.client.get(reverse("blogs:new_post"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("users:login"), response.url)

    def test_authenticated_user_can_create_post_and_owner_is_assigned(self):
        self.client.login(username="alice", password="testpass123")
        response = self.client.post(
            reverse("blogs:new_post"),
            {"title": "Created", "text": "New body"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("blogs:index"))
        post = BlogPost.objects.get(title="Created")
        self.assertEqual(post.owner, self.user1)
        self.assertEqual(post.text, "New body")

    def test_owner_can_edit_own_post(self):
        post = self.create_post(self.user1, title="Old", text="Old text")
        self.client.login(username="alice", password="testpass123")
        response = self.client.post(
            reverse("blogs:edit_post", args=[post.id]),
            {"title": "Updated", "text": "Updated text"},
        )
        self.assertEqual(response.status_code, 302)
        post.refresh_from_db()
        self.assertEqual(post.title, "Updated")
        self.assertEqual(post.text, "Updated text")

    def test_user_cannot_edit_someone_elses_post(self):
        post = self.create_post(self.user1, title="Alice post", text="Secret")
        self.client.login(username="bob", password="testpass123")
        response = self.client.get(reverse("blogs:edit_post", args=[post.id]))
        self.assertEqual(response.status_code, 404)

        response = self.client.post(
            reverse("blogs:edit_post", args=[post.id]),
            {"title": "Hacked", "text": "Hacked"},
        )
        self.assertEqual(response.status_code, 404)
        post.refresh_from_db()
        self.assertEqual(post.title, "Alice post")
        self.assertEqual(post.owner, self.user1)

    def test_edit_nonexistent_post_returns_404(self):
        self.client.login(username="alice", password="testpass123")
        response = self.client.get(reverse("blogs:edit_post", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_registration_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "newuser",
                "password1": "StrongPass12345",
                "password2": "StrongPass12345",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("blogs:index"))
        self.assertTrue(User.objects.filter(username="newuser").exists())
        # user should be logged in
        index_response = self.client.get(reverse("blogs:index"))
        self.assertContains(index_response, "Привет, newuser!")

    def test_logout_requires_post(self):
        self.client.login(username="alice", password="testpass123")
        get_response = self.client.get(reverse("users:logout"))
        self.assertEqual(get_response.status_code, 405)
        # still logged in
        index_response = self.client.get(reverse("blogs:index"))
        self.assertContains(index_response, "Привет, alice!")

        post_response = self.client.post(reverse("users:logout"))
        self.assertEqual(post_response.status_code, 302)
        index_after = self.client.get(reverse("blogs:index"))
        self.assertNotContains(index_after, "Привет, alice!")
