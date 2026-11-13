from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F, Q
from django.db.models.functions import Lower


class Member(AbstractUser):
    email = models.EmailField("e-mail", unique=True)
    bio = models.CharField("bio", max_length=240, blank=True)
    course = models.CharField("curso ou área", max_length=80, blank=True)
    avatar = models.ImageField("foto de perfil", upload_to="avatares/", blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(Lower("email"), name="member_email_ci")]

    @property
    def display_name(self):
        return self.get_full_name() or self.username


class Topic(models.TextChoices):
    CAMPUS = "campus", "Vida no campus"
    STUDY = "estudos", "Estudos"
    PROJECTS = "projetos", "Projetos"
    EVENTS = "eventos", "Eventos"


class Post(models.Model):
    author = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="posts")
    body = models.TextField("publicação", max_length=1200, blank=True)
    image = models.ImageField("imagem", upload_to="publicacoes/", blank=True)
    image_alt = models.CharField("descrição da imagem", max_length=180, blank=True)
    demo_image = models.CharField(max_length=100, blank=True, editable=False)
    source_url = models.URLField("link de origem", blank=True)
    topic = models.CharField("assunto", max_length=16, choices=Topic, default=Topic.CAMPUS)
    created = models.DateTimeField(auto_now_add=True)
    edited = models.DateTimeField(auto_now=True)
    views = models.PositiveIntegerField(default=0)
    likes = models.ManyToManyField(Member, related_name="liked_posts", blank=True)
    saves = models.ManyToManyField(Member, related_name="saved_posts", blank=True)

    class Meta:
        ordering = ["-created", "-id"]
        indexes = [models.Index(fields=["topic", "-created"])]
        constraints = [models.CheckConstraint(
            condition=~Q(body="", image="", source_url="", demo_image=""), name="post_has_content",
        )]

    def __str__(self):
        return self.body[:65] or f"Publicação de {self.author.username}"


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(Member, on_delete=models.CASCADE)
    body = models.CharField("comentário", max_length=500)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created", "id"]


class Follow(models.Model):
    follower = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="following_links")
    target = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="follower_links")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["follower", "target"], name="follow_unique"),
            models.CheckConstraint(condition=~Q(follower=F("target")), name="follow_other_member"),
        ]


class Notification(models.Model):
    class Kind(models.TextChoices):
        LIKE = "like", "curtiu sua publicação"
        COMMENT = "comment", "comentou na sua publicação"
        FOLLOW = "follow", "começou a seguir você"

    recipient = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="notifications")
    actor = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="+")
    post = models.ForeignKey(Post, null=True, blank=True, on_delete=models.CASCADE)
    kind = models.CharField(max_length=12, choices=Kind)
    created = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created", "-id"]
        indexes = [models.Index(fields=["recipient", "read"])]


class DirectMessage(models.Model):
    sender = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="sent_messages")
    recipient = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="received_messages")
    body = models.CharField("mensagem", max_length=1000)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created", "id"]
        indexes = [models.Index(fields=["sender", "recipient", "-created"])]
        constraints = [models.CheckConstraint(
            condition=~Q(sender=F("recipient")), name="message_other_member",
        )]


class Report(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="reports")
    reporter = models.ForeignKey(Member, on_delete=models.CASCADE)
    reason = models.CharField("motivo", max_length=300)
    reviewed = models.BooleanField("analisada", default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["post", "reporter"], name="report_unique")]
