import secrets

from django.core.management.base import BaseCommand
from django.db import transaction

from social.models import Comment, Follow, Member, Post, Topic


class Command(BaseCommand):
    help = "Cria conteúdo e contas fictícias para a demonstração local."

    @transaction.atomic
    def handle(self, *args, **options):
        people = [
            ("marina.c", "Marina", "Castro", "Arquitetura", "Reparo nos espaços entre uma aula e outra."),
            ("caio.n", "Caio", "Nascimento", "Computação", "Projetos pequenos e café grande."),
            ("lia.m", "Lia", "Moura", "Design", "Caderno na mochila e olho no campus."),
            ("rafa.demo", "Rafa", "Duarte", "Sistemas", "Experimentando o Entrequadras."),
        ]
        members = []
        demo_password = None
        for username, first, last, course, bio in people:
            member, created = Member.objects.get_or_create(
                username=username,
                defaults={"first_name": first, "last_name": last, "course": course,
                          "bio": bio, "email": f"{username}@entrequadras.example"},
            )
            if not created and member.email != f"{username}@entrequadras.example":
                self.stdout.write(self.style.WARNING(f"Conta {username} já usada. Dados de exemplo ignorados."))
                transaction.set_rollback(True)
                return
            if created:
                if username == "rafa.demo":
                    demo_password = secrets.token_urlsafe(16)
                    member.set_password(demo_password)
                else:
                    member.set_unusable_password()
                member.save(update_fields=["password"])
            members.append(member)

        marina, caio, lia, rafa = members
        samples = [
            (lia, Topic.EVENTS, "Clube de fotografia na quinta. A gente se encontra na escadaria da biblioteca às 16h."),
            (marina, Topic.STUDY, "Alguém topa revisar os exercícios de perspectiva na quarta? Vou levar papel extra."),
            (caio, Topic.PROJECTS, "Abrimos um grupo para construir um mapa colaborativo de salas e laboratórios. Quem anima?"),
            (lia, Topic.STUDY, "A biblioteca ganhou mesas novas perto da janela. De manhã tem bastante espaço para estudar."),
            (marina, Topic.CAMPUS, "A luz mudou de lado no bloco de aulas hoje. Parei um minuto na escadaria antes de ir embora."),
        ]
        for author, topic, body in samples:
            photo = author == marina and topic == Topic.CAMPUS
            post, created = Post.objects.get_or_create(author=author, body=body, defaults={
                "topic": topic,
                "demo_image": "social/campus.webp" if photo else "",
                "image_alt": "Escadaria do campus com luz de fim de tarde sobre o concreto e o tijolo" if photo else "",
                "views": 12 if photo else 3,
            })
            if created and photo:
                post.likes.add(caio, lia)
                Comment.objects.create(post=post, author=lia, body="Dá para sentir o fim de tarde nessa foto.")
        if demo_password:
            Follow.objects.get_or_create(follower=rafa, target=marina)
            self.stdout.write(f"Usuário: rafa.demo\nSenha temporária: {demo_password}")
        self.stdout.write(self.style.SUCCESS("Dados de demonstração disponíveis."))
