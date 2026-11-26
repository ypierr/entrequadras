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


    def test_comment_delete_is_restricted_to_its_author(self):
        self.client.force_login(self.beto)
        self.client.post(reverse("add_comment", args=[self.post.pk]), {
            "body": "Comentário para testar exclusão."
        })
        comment = Comment.objects.get(post=self.post, author=self.beto)
        self.client.force_login(self.carla)
        response = self.client.post(reverse("delete_comment", args=[comment.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Comment.objects.filter(pk=comment.pk).exists())
        self.client.force_login(self.beto)
        response = self.client.post(reverse("delete_comment", args=[comment.pk]))
        self.assertRedirects(response, reverse("post_detail", args=[self.post.pk]) + "#comentarios")
        self.assertFalse(Comment.objects.filter(pk=comment.pk).exists())

    def test_private_actions_redirect_to_login_and_external_next_is_rejected(self):
        for url in (reverse("inbox"), reverse("notifications"), reverse("create_post")):
            self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.beto)
        response = self.client.post(
            reverse("reaction", args=[self.post.pk, "salvar"]),
            {"next": "https://example.org/redirect"},
        )
        self.assertRedirects(response, reverse("post_detail", args=[self.post.pk]))

    def test_profile_edit_persists_and_other_profiles_are_not_editable(self):
        self.client.force_login(self.beto)
        response = self.client.post(reverse("edit_profile"), {
            "first_name": "Beto", "last_name": "Silva",
            "course": "Sistemas", "bio": "Estudando desenvolvimento web.",
        })
        self.assertRedirects(response, reverse("profile", args=[self.beto.username]))
        self.beto.refresh_from_db()
        self.assertEqual(self.beto.course, "Sistemas")
        self.assertContains(self.client.get(reverse("profile", args=["alice"])), "alice")

    def test_invalid_post_does_not_create_empty_publication(self):
        self.client.force_login(self.beto)
        response = self.client.post(reverse("create_post"), {
            "body": "", "topic": Topic.CAMPUS,
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Escreva algo")
        self.assertEqual(Post.objects.count(), 1)

    def test_feed_and_pagination_render(self):
        for n in range(10):
            Post.objects.create(author=self.alice, body=f"Mensagem de teste {n}", topic=Topic.STUDY)
        first_page = self.client.get(reverse("feed"))
        self.assertEqual(first_page.status_code, 200)
        self.assertContains(first_page, "Seu espaço no campus")
        self.assertContains(first_page, "Carregar mais")
        self.assertEqual(self.client.get(reverse("feed") + "?page=2").status_code, 200)


    def test_compact_header_exposes_publish_and_profile_links(self):
        self.client.force_login(self.beto)
        saved = self.client.get(reverse("feed") + "?visao=salvos")
        self.assertContains(saved, 'name="viewport" content="width=device-width, initial-scale=1"')
        self.assertContains(saved, 'class="icon-button mobile-publish"')
        self.assertContains(saved, 'aria-label="Criar publicação"')
        self.assertContains(saved, reverse("profile", args=[self.beto.username]))
        self.assertContains(self.client.get(reverse("inbox")), 'class="icon-button mobile-publish"')

    def test_public_page_does_not_offer_compact_publish_without_login(self):
        self.assertNotContains(self.client.get(reverse("feed")), 'class="icon-button mobile-publish"')

    def test_mobile_menu_css_is_not_stretched_over_the_page(self):
        from pathlib import Path
        from django.contrib.staticfiles import finders
        css_file = finders.find("social/site.css")
        self.assertIsNotNone(css_file)
        css = Path(css_file).read_text(encoding="utf-8")
        self.assertIn(".layout > .left-rail", css)
        self.assertIn("inset: auto 0 0 0;", css)
        self.assertIn("padding-bottom: env(safe-area-inset-bottom", css)


class DemoSeedTests(TestCase):
    def test_seed_is_repeatable_and_has_coherent_interactions(self):
        from io import StringIO
        from django.core.management import call_command

        output = StringIO()
        call_command("seed_demo", stdout=output)
        self.assertIn("Comunidade fictícia pronta", output.getvalue())
        self.assertEqual(Member.objects.count(), 9)
        self.assertEqual(Post.objects.count(), 15)
        self.assertEqual(DirectMessage.objects.count(), 7)
        self.assertEqual(Follow.objects.count(), 11)
        self.assertGreater(Comment.objects.count(), 10)
        self.assertGreater(Notification.objects.count(), 10)

        rafa = Member.objects.get(username="rafa.demo")
        self.assertTrue(rafa.has_usable_password())
        self.assertTrue(DirectMessage.objects.filter(recipient=rafa).exists())
        self.assertGreater(rafa.saved_posts.count(), 0)

        self.client.force_login(rafa)
        self.assertContains(self.client.get(reverse("inbox")), "Caio")
        self.assertContains(self.client.get(reverse("notifications")), "começou a seguir")
        self.assertContains(self.client.get(reverse("feed") + "?visao=salvos"), "mapa colaborativo")
        self.assertContains(self.client.get(reverse("feed")), "mostra-projetos.svg")

        totals = [
            model.objects.count() for model in
            (Member, Post, Comment, DirectMessage, Follow, Notification)
        ]
        call_command("seed_demo", stdout=StringIO())
        self.assertEqual(totals, [
            model.objects.count() for model in
            (Member, Post, Comment, DirectMessage, Follow, Notification)
        ])

    def test_seed_does_not_overwrite_existing_user_with_same_name(self):
        from io import StringIO
        from django.core.management import call_command, CommandError

        Member.objects.create_user(
            username="rafa.demo", email="outra-conta@example.com",
            password="senha-nao-substituir-100!",
        )
        with self.assertRaises(CommandError):
            call_command("seed_demo", stdout=StringIO())
        user = Member.objects.get(username="rafa.demo")
        self.assertTrue(user.check_password("senha-nao-substituir-100!"))
        self.assertEqual(Post.objects.count(), 0)
