from django.contrib.auth.views import LoginView
from django.urls import path

from . import views
from .forms import SignInForm

urlpatterns = [
    path("", views.feed, name="feed"),
    path("atividade/", views.activity, name="activity"),
    path("explorar/", views.explore, name="explore"),
    path("entrar/", LoginView.as_view(authentication_form=SignInForm), name="login"),
    path("cadastro/", views.register, name="register"),
    path("perfil/editar/", views.edit_profile, name="edit_profile"),
    path("p/<str:username>/", views.profile, name="profile"),
    path("p/<str:username>/seguir/", views.follow, name="follow"),
    path("publicar/", views.create_post, name="create_post"),
    path("publicacao/<int:pk>/", views.post_detail, name="post_detail"),
    path("publicacao/<int:pk>/editar/", views.edit_post, name="edit_post"),
    path("publicacao/<int:pk>/excluir/", views.delete_post, name="delete_post"),
    path("publicacao/<int:pk>/denunciar/", views.report_post, name="report_post"),
    path("publicacao/<int:pk>/comentar/", views.add_comment, name="add_comment"),
    path("publicacao/<int:pk>/acao/<str:action>/", views.reaction, name="reaction"),
    path("comentario/<int:pk>/excluir/", views.delete_comment, name="delete_comment"),
    path("notificacoes/", views.notifications, name="notifications"),
    path("notificacoes/ler/", views.mark_read, name="mark_read"),
    path("mensagens/", views.inbox, name="inbox"),
    path("mensagens/<str:username>/", views.conversation, name="conversation"),
]
