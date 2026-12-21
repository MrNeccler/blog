from django.contrib.auth.models import User
from django.test import Client, TestCase

from .models import BlogPost


class Accounts(TestCase):
    def test_registration(self):
        password = "Example-Testing-5491!"
        response = self.client.post(
            "/users/register/",
            dict(username="reader", password1=password, password2=password),
            follow=True,
        )
        self.assertContains(response, "reader")
        self.assertEqual(
            int(self.client.session["_auth_user_id"]), User.objects.get().pk
        )

    def test_logout(self):
        self.client.force_login(User.objects.create_user("writer"))
        self.assertEqual(self.client.get("/users/logout/").status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)
        self.client.post("/users/logout/")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_pages(self):
        for url in ["/", "/users/login/", "/users/register/"]:
            self.assertEqual(self.client.get(url).status_code, 200)


class Content(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("alice")
        self.other = User.objects.create_user("bob")
        self.client.force_login(self.owner)
        self.data = dict(title="Новая статья", text="Первый абзац", owner=self.other.pk)

    def create(self):
        post = BlogPost.objects.create(owner=self.owner, title="Old", text="Visible")
        return f"/posts/{post.pk}/edit/"

    def test_empty(self):
        self.assertContains(Client().get("/"), "Публикаций пока нет")

    def test_public(self):
        url = self.create()
        page = Client().get("/")
        self.assertContains(page, "Visible")
        self.assertNotContains(page, url)

    def test_order(self):
        self.create()
        self.client.post("/posts/new/", self.data)
        self.assertEqual(
            [x.title for x in Client().get("/").context["posts"]],
            ["Новая статья", "Old"],
        )

    def test_login(self):
        self.assertRedirects(
            Client().post("/posts/new/", self.data), "/users/login/?next=/posts/new/"
        )

    def test_owner(self):
        self.client.post("/posts/new/", self.data)
        self.assertEqual(BlogPost.objects.get().owner, self.owner)

    def test_edit(self):
        url = self.create()
        self.assertContains(self.client.get(url), "Old")
        self.client.post(url, self.data)
        self.assertEqual(BlogPost.objects.get().owner, self.owner)
        self.assertContains(Client().get("/"), "Первый абзац")

    def test_foreign(self):
        url = self.create()
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get("/"), url)
        self.assertEqual(self.client.post(url, self.data).status_code, 404)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_missing(self):
        self.assertEqual(self.client.get("/posts/999/edit/").status_code, 404)

    def test_admin_entries(self):
        self.owner.is_staff = self.owner.is_superuser = True
        self.owner.save()
        for title, body in [
            ("Первый коммит", "Начал с README и записал порядок запуска."),
            ("Две роли", "Проверил права читателя и автора в разных браузерах."),
            (
                "Новая версия",
                "После обновления запустил тесты и проверил главную страницу.",
            ),
        ]:
            result = self.client.post(
                "/admin/blogs/blogpost/add/",
                dict(title=title, text=body, owner=self.owner.pk, _save="Save"),
            )
            self.assertEqual(result.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), 3)
