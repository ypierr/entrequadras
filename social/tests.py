import re
import tempfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Comment, DirectMessage, Follow, Notification, Post, Report, Topic

Member = get_user_model()


class SocialFlows(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = Member.objects.create_user("alice", "alice@example.com", "senha-teste-298!")
        cls.beto = Member.objects.create_user("beto", "beto@example.com", "senha-teste-299!")
        cls.carla = Member.objects.create_user("carla", "carla@example.com", "senha-teste-300!")
        cls.post = Post.objects.create(author=cls.alice, body="Projeto de robótica", topic=Topic.PROJECTS)

    def test_register_and_sign_in_with_email(self):
        response = self.client.post(reverse("register"), {
            "username": "diego", "first_name": "Diego", "email": "DIEGO@example.com",
            "password1": "m3rcurio-cafe-31!", "password2": "m3rcurio-cafe-31!",
        })
        self.assertRedirects(response, reverse("feed"))
        self.client.post(reverse("logout"))
        response = self.client.post(reverse("login"), {
            "username": "DIEGO@example.com", "password": "m3rcurio-cafe-31!",
        })
        self.assertRedirects(response, reverse("feed"))
        self.assertEqual(Member.objects.get(username="diego").email, "diego@example.com")
        self.client.post(reverse("logout"))
        response = self.client.post(reverse("register"), {
            "username": "diego2", "email": "DIEGO@example.com",
            "password1": "m3rcurio-cafe-31!", "password2": "m3rcurio-cafe-31!",
        })
        self.assertContains(response, "já está em uso")

    def test_password_reset(self):
        response = self.client.post(reverse("password_reset"), {"email": self.alice.email})
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        path = re.search(r"http://testserver(\S+)", mail.outbox[0].body)[1]
        confirm = self.client.get(path).url
        response = self.client.post(confirm, {
            "new_password1": "nova-frase-secreta-31!", "new_password2": "nova-frase-secreta-31!",
        })
        self.assertRedirects(response, reverse("password_reset_complete"))
        self.alice.refresh_from_db()
        self.assertTrue(self.alice.check_password("nova-frase-secreta-31!"))

    def test_follow_and_following_feed(self):
        self.client.force_login(self.beto)
        self.assertNotContains(self.client.get("/?visao=seguindo"), self.post.body)
        url = reverse("follow", args=["alice"])
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(Follow.objects.count(), 1)
        self.assertContains(self.client.get("/?visao=seguindo&assunto=projetos"), self.post.body)
        self.assertEqual(self.client.post(reverse("follow", args=["beto"])).status_code, 403)
        self.assertEqual(Notification.objects.filter(recipient=self.alice, kind="follow").count(), 1)
        self.client.post(url, {"state": "off"})
        self.assertNotContains(self.client.get("/?visao=seguindo"), self.post.body)

    def test_like_save_comment_and_notifications(self):
        self.client.force_login(self.beto)
        like = reverse("reaction", args=[self.post.pk, "curtir"])
        save = reverse("reaction", args=[self.post.pk, "salvar"])
        self.assertEqual(self.client.get(like).status_code, 405)
        self.assertEqual(self.client.post(like, HTTP_ACCEPT="application/json").json(), {"active": True, "count": 1})
        self.client.post(like)
        self.client.post(save)
        self.assertContains(self.client.get("/?visao=salvos"), self.post.body)
        self.client.post(reverse("add_comment", args=[self.post.pk]), {"body": "Quero participar."})
        self.assertEqual(Comment.objects.filter(post=self.post).count(), 1)
        self.assertEqual(self.client.post(like, {"state": "off"}, HTTP_ACCEPT="application/json").json()["count"], 0)
        self.client.force_login(self.alice)
        self.assertEqual(self.alice.notifications.filter(read=False).count(), 2)
        self.assertContains(self.client.get(reverse("notifications")), "comentou")
        self.client.post(reverse("mark_read"))
        self.assertFalse(self.alice.notifications.filter(read=False).exists())

    def test_direct_message_visibility_and_report(self):
        self.client.force_login(self.beto)
        self.client.post(reverse("conversation", args=["alice"]), {"body": "Uma conversa privada."})
        self.assertEqual(DirectMessage.objects.count(), 1)
        self.client.post(reverse("report_post", args=[self.post.pk]), {"reason": "Revisão de teste."})
        self.assertEqual(Report.objects.count(), 1)
        self.assertEqual(self.client.get(reverse("edit_post", args=[self.post.pk])).status_code, 404)
        self.client.force_login(self.carla)
        self.assertNotContains(self.client.get(reverse("conversation", args=["alice"])), "Uma conversa privada.")
        self.client.force_login(self.alice)
        self.assertContains(self.client.get(reverse("conversation", args=["beto"])), "Uma conversa privada.")

    def test_upload_and_owner_can_edit_and_delete(self):
        self.client.force_login(self.alice)
        output = BytesIO()
        Image.new("RGB", (16, 16), "purple").save(output, format="PNG")
        with tempfile.TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            response = self.client.post(reverse("create_post"), {
                "topic": Topic.CAMPUS, "image_alt": "Um quadrado roxo",
                "image": SimpleUploadedFile("roxo.png", output.getvalue(), content_type="image/png"),
            })
            self.assertRedirects(response, reverse("feed"))
            post = Post.objects.latest("pk")
            self.assertTrue(post.image.name.endswith(".jpg"))
            self.assertContains(self.client.get(reverse("post_detail", args=[post.pk])), "Um quadrado roxo")
            self.client.post(reverse("edit_post", args=[post.pk]), {
                "body": "Foto editada", "topic": Topic.CAMPUS, "image_alt": "Um quadrado roxo",
            })
            post.refresh_from_db()
            self.assertEqual(post.body, "Foto editada")
            self.client.post(reverse("delete_post", args=[post.pk]))
            self.assertFalse(Post.objects.filter(pk=post.pk).exists())

    def test_search_filters_and_view_count(self):
        self.assertContains(self.client.get("/explorar/?q=robótica"), self.post.body)
        self.assertNotContains(self.client.get("/?assunto=estudos"), self.post.body)
        self.client.get(reverse("post_detail", args=[self.post.pk]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.views, 1)

    def test_mutations_require_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.beto)
        self.assertEqual(client.post(reverse("reaction", args=[self.post.pk, "curtir"])).status_code, 403)
        self.assertFalse(self.post.likes.exists())
