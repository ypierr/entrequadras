from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, Exists, F, OuterRef, Q
from django.http import Http404, JsonResponse, QueryDict
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import CommentForm, MessageForm, PostForm, ProfileForm, RegisterForm, ReportForm
from .models import Comment, DirectMessage, Follow, Member, Notification, Post, Report, Topic


def return_to(request, fallback):
    target = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(target, {request.get_host()}, require_https=request.is_secure()):
        return redirect(target)
    return redirect(fallback)


def notify(recipient, actor, kind, post=None):
    if recipient.pk != actor.pk:
        Notification.objects.create(recipient=recipient, actor=actor, kind=kind, post=post)


def decorated_posts(user):
    posts = Post.objects.select_related("author").annotate(
        like_total=Count("likes", distinct=True),
        comment_total=Count("comments", distinct=True),
    )
    if user.is_authenticated:
        posts = posts.annotate(
            liked=Exists(Post.likes.through.objects.filter(post_id=OuterRef("pk"), member=user)),
            saved=Exists(Post.saves.through.objects.filter(post_id=OuterRef("pk"), member=user)),
        )
    return posts.order_by("-created", "-pk")


def suggestions(user):
    people = Member.objects.filter(is_active=True, is_staff=False)
    if user.is_authenticated:
        people = people.exclude(pk=user.pk).exclude(follower_links__follower=user)
    return people.annotate(post_total=Count("posts")).order_by("-post_total", "pk")[:3]


def feed(request):
    scope = request.GET.get("visao", "")
    if scope in {"seguindo", "salvos"} and not request.user.is_authenticated:
        params = QueryDict(mutable=True)
        params["next"] = request.get_full_path()
        return redirect(f"{reverse('login')}?{params.urlencode()}")
    posts = decorated_posts(request.user)
    if scope == "seguindo":
        posts = posts.filter(Q(author=request.user) | Q(author__follower_links__follower=request.user))
    if scope == "salvos":
        saved = Post.saves.through.objects.filter(post_id=OuterRef("pk"), member=request.user)
        posts = posts.filter(Exists(saved))
    if scope == "em-alta":
        posts = posts.order_by("-views", "-like_total", "-created", "-pk")
    topic = request.GET.get("assunto", "")
    if topic in Topic.values:
        posts = posts.filter(topic=topic)
    else:
        topic = ""
    return render(request, "social/feed.html", {
        "page": Paginator(posts, 8).get_page(request.GET.get("page")),
        "scope": scope, "topic": topic, "suggestions": suggestions(request.user),
        "post_form": PostForm(),
    })


def explore(request):
    query = request.GET.get("q", "").strip()[:100]
    people = Member.objects.filter(is_active=True, is_staff=False).order_by("username")
    posts = decorated_posts(request.user)
    if query:
        people = people.filter(Q(username__icontains=query) | Q(first_name__icontains=query)
                               | Q(last_name__icontains=query) | Q(course__icontains=query))
        posts = posts.filter(Q(body__icontains=query) | Q(author__username__icontains=query))
    return render(request, "social/explore.html", {
        "query": query, "people": people[:12],
        "page": Paginator(posts, 8).get_page(request.GET.get("page")),
    })


def register(request):
    if request.user.is_authenticated:
        return redirect("feed")
    form = RegisterForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                member = form.save()
        except IntegrityError:
            form.add_error(None, "Este nome de usuário ou e-mail já está em uso.")
        else:
            login(request, member, backend="django.contrib.auth.backends.ModelBackend")
            return redirect("feed")
    return render(request, "registration/form.html", {
        "form": form, "title": "Crie sua conta", "submit": "Criar conta", "register": True,
    })


@login_required
def edit_profile(request):
    form = ProfileForm(request.POST if request.method == "POST" else None, request.FILES,
                       instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Perfil atualizado.")
        return redirect("profile", username=request.user.username)
    return render(request, "social/form.html", {
        "form": form, "title": "Editar perfil", "submit": "Salvar perfil",
        "cancel": reverse("profile", args=[request.user.username]),
    })


def profile(request, username):
    member = get_object_or_404(Member, username=username, is_active=True)
    return render(request, "social/profile.html", {
        "member": member,
        "following": request.user.is_authenticated and member.follower_links.filter(follower=request.user).exists(),
        "follower_count": member.follower_links.count(),
        "following_count": member.following_links.count(),
        "page": Paginator(decorated_posts(request.user).filter(author=member), 8).get_page(request.GET.get("page")),
    })


@login_required
def create_post(request):
    form = PostForm(
        request.POST if request.method == "POST" else None, request.FILES,
        initial={"source_url": request.GET.get("link", "")[:200], "body": request.GET.get("texto", "")[:1200]},
    )
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Publicação enviada ao mural.")
        return redirect("feed")
    return render(request, "social/form.html", {
        "form": form, "title": "Nova publicação", "submit": "Publicar",
        "cancel": reverse("feed"), "can_share_link": True,
    })


def post_detail(request, pk):
    post = get_object_or_404(decorated_posts(request.user), pk=pk)
    Post.objects.filter(pk=pk).update(views=F("views") + 1)
    post.views += 1
    return render(request, "social/detail.html", {
        "post": post, "comments": post.comments.select_related("author"),
        "comment_form": CommentForm(),
    })


@login_required
def edit_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    form = PostForm(request.POST if request.method == "POST" else None, request.FILES, instance=post)
    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        if updated.image:
            updated.demo_image = ""
        updated.save()
        messages.success(request, "Publicação atualizada.")
        return redirect("post_detail", pk=pk)
    return render(request, "social/form.html", {
        "form": form, "title": "Editar publicação", "submit": "Salvar publicação",
        "cancel": reverse("post_detail", args=[pk]),
    })


@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == "POST":
        post.delete()
        messages.success(request, "Publicação excluída.")
        return redirect("feed")
    return render(request, "social/form.html", {
        "title": "Excluir publicação", "summary": "A publicação e os comentários serão excluídos.",
        "submit": "Excluir publicação", "cancel": reverse("post_detail", args=[pk]),
    })


@login_required
@require_POST
@transaction.atomic
def reaction(request, pk, action):
    post = get_object_or_404(Post, pk=pk)
    relations = {"curtir": post.likes, "salvar": post.saves}
    if action not in relations:
        raise Http404
    relation = relations[action]
    if request.POST.get("state") == "off":
        relation.remove(request.user)
    else:
        _, created = relation.through.objects.get_or_create(post=post, member=request.user)
        if created and action == "curtir":
            notify(post.author, request.user, Notification.Kind.LIKE, post)
    if request.headers.get("Accept") == "application/json":
        data = {"active": relation.filter(pk=request.user.pk).exists()}
        if action == "curtir":
            data["count"] = relation.count()
        return JsonResponse(data)
    return return_to(request, reverse("post_detail", args=[pk]))


@login_required
@require_POST
@transaction.atomic
def follow(request, username):
    member = get_object_or_404(Member, username=username, is_active=True)
    if member == request.user:
        raise PermissionDenied
    if request.POST.get("state") == "off":
        Follow.objects.filter(follower=request.user, target=member).delete()
    else:
        _, created = Follow.objects.get_or_create(follower=request.user, target=member)
        if created:
            notify(member, request.user, Notification.Kind.FOLLOW)
    return return_to(request, reverse("profile", args=[username]))


@login_required
@require_POST
@transaction.atomic
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        notify(post.author, request.user, Notification.Kind.COMMENT, post)
    else:
        messages.error(request, "Escreva um comentário entre 1 e 500 caracteres.")
    return redirect(f"{reverse('post_detail', args=[pk])}#comentarios")


@login_required
@require_POST
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk, author=request.user)
    post_id = comment.post_id
    comment.delete()
    return redirect(f"{reverse('post_detail', args=[post_id])}#comentarios")


@login_required
def report_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author == request.user:
        raise PermissionDenied
    form = ReportForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        _, created = Report.objects.get_or_create(post=post, reporter=request.user,
                                                   defaults={"reason": form.cleaned_data["reason"]})
        messages.success(request, "Denúncia enviada." if created else "Sua denúncia já foi registrada.")
        return redirect("post_detail", pk=pk)
    return render(request, "social/form.html", {
        "form": form, "title": "Denunciar publicação", "submit": "Enviar denúncia",
        "cancel": reverse("post_detail", args=[pk]),
    })


@login_required
def activity(request):
    following = Follow.objects.filter(follower=request.user).values("target")
    items = Notification.objects.filter(actor__in=following).select_related("actor", "recipient", "post")
    return render(request, "social/activity.html", {
        "page": Paginator(items, 20).get_page(request.GET.get("page")),
    })


@login_required
def notifications(request):
    items = request.user.notifications.select_related("actor", "post")
    return render(request, "social/notifications.html", {
        "page": Paginator(items, 20).get_page(request.GET.get("page")),
    })


@login_required
@require_POST
def mark_read(request):
    request.user.notifications.filter(read=False).update(read=True)
    return redirect("notifications")


@login_required
def inbox(request):
    recent = DirectMessage.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user),
    ).select_related("sender", "recipient").order_by("-created", "-pk")
    threads = {}
    for item in recent.iterator():
        partner = item.recipient if item.sender_id == request.user.pk else item.sender
        threads.setdefault(partner.pk, (partner, item))
    return render(request, "social/inbox.html", {"threads": threads.values()})


@login_required
def conversation(request, username):
    partner = get_object_or_404(Member, username=username, is_active=True)
    if partner == request.user:
        raise PermissionDenied
    history = DirectMessage.objects.filter(
        Q(sender=request.user, recipient=partner) | Q(sender=partner, recipient=request.user),
    ).select_related("sender").order_by("-created", "-pk")
    form = MessageForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        message = form.save(commit=False)
        message.sender = request.user
        message.recipient = partner
        message.save()
        return redirect("conversation", username=username)
    return render(request, "social/conversation.html", {
        "partner": partner, "page": Paginator(history, 30).get_page(request.GET.get("page")),
        "form": form,
    })
