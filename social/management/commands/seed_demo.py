"""Dados inteiramente fictícios para demonstrar os fluxos da rede social."""

import secrets
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from social.models import Comment, DirectMessage, Follow, Member, Notification, Post, Topic


PEOPLE = [
    ("marina.c", "Marina", "Castro", "Arquitetura", "Entre plantas, maquetes e os corredores do campus."),
    ("caio.n", "Caio", "Nascimento", "Análise e Desenvolvimento de Sistemas", "Gosto de resolver problemas em equipe."),
    ("lia.m", "Lia", "Moura", "Design", "Fotografia, cartazes e boas conversas."),
    ("rafa.demo", "Rafa", "Duarte", "Análise e Desenvolvimento de Sistemas", "Construindo ideias com a turma."),
    ("bia.silva", "Beatriz", "Silva", "Matemática", "Café, monitoria e um caderno cheio de anotações."),
    ("pedro.alves", "Pedro", "Alves", "Educação Física", "Projeto, esporte e integração no campus."),
    ("ana.monteiro", "Ana", "Monteiro", "Química", "Laboratório, pesquisa e divulgação científica."),
    ("joao.farias", "João", "Farias", "Engenharia", "Projetos com Arduino e protótipos acessíveis."),
    ("clara.rocha", "Clara", "Rocha", "Comunicação", "Organizo eventos e registro histórias da nossa turma."),
]

# Chave estável, autor, assunto, texto, imagem demonstrativa, descrição acessível,
# dias atrás, visualizações iniciais. Eventos são fictícios, não anúncios reais.
POSTS = [
    ("mapa", "caio.n", Topic.PROJECTS,
     "O mapa colaborativo dos laboratórios já tem uma primeira versão. Faltam as salas do bloco B. "
     "Quem usa aquele corredor pode me mandar as informações? Quero testar a navegação com a turma.",
     "", "", 0.20, 36),
    ("biblioteca", "bia.silva", Topic.STUDY,
     "Separei um resumo com os exercícios que mais caíram na última lista de Cálculo. "
     "Amanhã vou ficar na biblioteca depois do almoço para tirar dúvidas. Quem quiser, chega junto.",
     "", "", 0.45, 42),
    ("cartaz", "clara.rocha", Topic.EVENTS,
     "Fiz um cartaz para nossa mostra de projetos da turma. A ideia é cada grupo apresentar "
     "o que construiu, inclusive o que deu errado no caminho. Sugestões para melhorar a divulgação?",
     "social/mostra-projetos.svg",
     "Cartaz ilustrado da mostra acadêmica fictícia, em roxo e verde-lima", 0.80, 58),
    ("git", "rafa.demo", Topic.STUDY,
     "Hoje finalmente organizei as branches do trabalho de desenvolvimento web. "
     "A dica que salvou nosso grupo foi fazer commits menores e testar antes do push. "
     "Alguém tem outro hábito que ajuda a trabalhar em equipe?",
     "", "", 1.15, 34),
    ("foto", "lia.m", Topic.CAMPUS,
     "Parei na escadaria depois da aula para fotografar a luz do fim da tarde. "
     "Às vezes os melhores registros são os mais simples.",
     "social/campus.webp",
     "Escadaria fictícia de campus universitário sob a luz do fim de tarde", 1.65, 77),
    ("arduino", "joao.farias", Topic.PROJECTS,
     "Nosso protótipo com Arduino já consegue mostrar a temperatura no visor. "
     "Agora estamos melhorando a caixa e escrevendo a documentação para outra turma conseguir reproduzir.",
     "", "", 2.10, 46),
    ("oficina", "caio.n", Topic.EVENTS,
     "A turma está organizando uma oficina introdutória de Git. "
     "Nada de palestra de três horas: ideia é instalar, criar uma branch e resolver um conflito de verdade.",
     "social/oficina-git.svg",
     "Arte da oficina fictícia de Git com ilustração de um terminal", 2.70, 81),
    ("maquete", "marina.c", Topic.PROJECTS,
     "Primeira versão da nossa maquete concluída. Deixamos mais espaço para circulação "
     "e descobrimos na prática que medir duas vezes economiza muito material.",
     "", "", 3.25, 40),
    ("esporte", "pedro.alves", Topic.CAMPUS,
     "O pessoal do vôlei se reuniu na quadra após as aulas. "
     "Apareceram veteranos e calouros, e ninguém ficou de fora. "
     "Seria legal repetir esse encontro sem transformar tudo em campeonato.",
     "", "", 4.10, 29),
    ("quimica", "ana.monteiro", Topic.STUDY,
     "Uma coisa que funcionou para o nosso relatório foi separar objetivo, materiais, "
     "observações e conclusão antes de escrever. Ficou muito mais fácil revisar em grupo.",
     "", "", 4.60, 23),
    ("design", "lia.m", Topic.PROJECTS,
     "Revisamos o protótipo do aplicativo e descobrimos que metade dos botões precisava "
     "de textos mais claros. Testar com colegas foi mais útil do que discutir a cor do ícone.",
     "", "", 5.90, 65),
    ("extensao", "clara.rocha", Topic.CAMPUS,
     "Passei a tarde conversando com o pessoal de projetos de extensão. "
     "Tem muita iniciativa interessante que quase ninguém conhece. "
     "Quero reunir algumas histórias para compartilhar por aqui.",
     "", "", 7.15, 31),
    ("monitoria", "bia.silva", Topic.STUDY,
     "Montamos um grupo pequeno para estudar lógica. Cada pessoa explica uma questão "
     "e as outras tentam encontrar outro jeito de resolver. Está rendendo bem.",
     "", "", 8.05, 54),
    ("portfolio", "rafa.demo", Topic.PROJECTS,
     "Atualizei meu portfólio com um projeto em Django. "
     "Além das telas, comecei a documentar as decisões, os testes e os próximos passos. "
     "É trabalhoso, mas facilita muito quando outra pessoa abre o repositório.",
     "", "", 9.20, 48),
    ("laboratorio", "ana.monteiro", Topic.CAMPUS,
     "Nossa turma deixou os materiais organizados depois da atividade no laboratório. "
     "Parece detalhe, mas ajuda demais o próximo grupo a começar sem perder tempo.",
     "", "", 11.20, 19),
]

# Comentários ligados a assuntos específicos, sem números aleatórios.
COMMENTS = [
    ("mapa", "marina.c", "Posso conferir os nomes das salas com o nosso grupo de arquitetura.", 0.10),
    ("mapa", "rafa.demo", "Boa! Posso ajudar a colocar o mapa no site quando as informações estiverem prontas.", 0.07),
    ("biblioteca", "rafa.demo", "Vou aparecer com as questões da última atividade.", 0.28),
    ("cartaz", "bia.silva", "Curti a organização. Talvez colocar a programação mais perto do título.", 0.54),
    ("git", "caio.n", "Criar uma issue para cada tarefa ajudou bastante nosso grupo.", 0.88),
    ("git", "lia.m", "E colocar imagem no README faz diferença quando o projeto tem interface.", 0.70),
    ("foto", "marina.c", "Essa luz muda completamente a aparência do bloco.", 1.30),
    ("arduino", "ana.monteiro", "Se tiverem uma foto das conexões, consigo ajudar a revisar a descrição.", 1.85),
    ("oficina", "rafa.demo", "A parte de resolver conflitos seria muito útil para quem está começando.", 2.20),
    ("maquete", "clara.rocha", "Seria interessante mostrar o antes e depois na mostra.", 2.95),
    ("esporte", "bia.silva", "Apoio! Um encontro mais leve incentiva quem nunca jogou.", 3.60),
    ("portfolio", "caio.n", "Documentação também conta como parte do projeto. Ficou bem organizado.", 8.90),
]

LIKES = [
    ("mapa", ["marina.c", "rafa.demo", "ana.monteiro"]),
    ("biblioteca", ["rafa.demo", "caio.n", "pedro.alves"]),
    ("cartaz", ["lia.m", "rafa.demo", "bia.silva", "marina.c"]),
    ("git", ["caio.n", "lia.m", "bia.silva", "joao.farias"]),
    ("foto", ["marina.c", "rafa.demo", "clara.rocha", "pedro.alves"]),
    ("oficina", ["rafa.demo", "joao.farias", "bia.silva"]),
    ("portfolio", ["caio.n", "clara.rocha", "ana.monteiro"]),
    ("maquete", ["clara.rocha", "lia.m"]),
]

FOLLOWS = [
    ("rafa.demo", "caio.n"), ("rafa.demo", "lia.m"), ("rafa.demo", "marina.c"),
    ("caio.n", "rafa.demo"), ("lia.m", "rafa.demo"), ("bia.silva", "rafa.demo"),
    ("clara.rocha", "rafa.demo"), ("marina.c", "lia.m"), ("joao.farias", "caio.n"),
    ("ana.monteiro", "clara.rocha"), ("pedro.alves", "bia.silva"),
]

# A conta rafa.demo recebe mensagens de colegas fictícios para testar a caixa de entrada.
MESSAGES = [
    ("caio.n", "rafa.demo", "Rafa, consegue olhar a versão nova do mapa antes da apresentação?", 0.14),
    ("rafa.demo", "caio.n", "Consigo sim. Vou testar pelo celular e te mando o que encontrar.", 0.12),
    ("caio.n", "rafa.demo", "Boa! Principalmente o menu e o campo de busca, por favor.", 0.08),
    ("lia.m", "rafa.demo", "Você consegue colocar a arte da mostra no mural do projeto?", 0.32),
    ("rafa.demo", "lia.m", "Já publiquei! Depois me diz se a descrição da imagem está clara.", 0.26),
    ("bia.silva", "rafa.demo", "Oi! Posso te mandar as questões de lógica que estamos revisando?", 0.52),
    ("rafa.demo", "bia.silva", "Pode sim. Acho que isso vai ajudar bastante a turma.", 0.48),
]


class Command(BaseCommand):
    help = "Popula uma comunidade acadêmica FICTÍCIA com interações coerentes, sem duplicar dados."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset-demo-password", action="store_true",
            help="Define uma nova senha aleatória somente para rafa.demo e a exibe no terminal.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        now = timezone.now()
        members = {}
        demo_password = None
        for username, first, last, course, bio in PEOPLE:
            email = f"{username}@entrequadras.example"
            member, created = Member.objects.get_or_create(
                username=username,
                defaults={"first_name": first, "last_name": last, "course": course,
                          "bio": bio, "email": email},
            )
            if not created and member.email != email:
                raise CommandError(
                    f"O usuário {username} já existe com outro e-mail. "
                    "Nenhum dado foi alterado. Use outro banco para a demonstração."
                )
            if created:
                member.set_unusable_password()
                member.save(update_fields=["password"])
            if username == "rafa.demo" and (created or options["reset_demo_password"]):
                demo_password = secrets.token_urlsafe(16)
                member.set_password(demo_password)
                member.save(update_fields=["password"])
            members[username] = member

        samples = {}
        for key, username, topic, body, photo, alt, days_ago, views in POSTS:
            post, created = Post.objects.get_or_create(
                author=members[username], body=body,
                defaults={"topic": topic, "demo_image": photo, "image_alt": alt, "views": views},
            )
            if created:
                Post.objects.filter(pk=post.pk).update(
                    created=now - timedelta(days=days_ago),
                    edited=now - timedelta(days=days_ago),
                )
            samples[key] = post

        for key, username, body, days_ago in COMMENTS:
            post = samples[key]
            author = members[username]
            comment, created = Comment.objects.get_or_create(
                post=post, author=author, body=body,
            )
            if created:
                Comment.objects.filter(pk=comment.pk).update(
                    created=now - timedelta(days=days_ago)
                )
                if author != post.author:
                    Notification.objects.get_or_create(
                        recipient=post.author, actor=author, post=post,
                        kind=Notification.Kind.COMMENT,
                    )

        for key, usernames in LIKES:
            post = samples[key]
            for username in usernames:
                liker = members[username]
                if not post.likes.filter(pk=liker.pk).exists():
                    post.likes.add(liker)
                    if liker != post.author:
                        Notification.objects.get_or_create(
                            recipient=post.author, actor=liker, post=post,
                            kind=Notification.Kind.LIKE,
                        )

        # Marcadores tornam a área Salvos útil na primeira entrada.
        for key in ("mapa", "biblioteca", "oficina", "cartaz"):
            samples[key].saves.add(members["rafa.demo"])

        for follower_name, target_name in FOLLOWS:
            follower = members[follower_name]
            target = members[target_name]
            _, created = Follow.objects.get_or_create(follower=follower, target=target)
            if created:
                Notification.objects.get_or_create(
                    recipient=target, actor=follower, kind=Notification.Kind.FOLLOW,
                )

        for from_name, to_name, body, days_ago in MESSAGES:
            msg, created = DirectMessage.objects.get_or_create(
                sender=members[from_name], recipient=members[to_name], body=body,
            )
            if created:
                DirectMessage.objects.filter(pk=msg.pk).update(
                    created=now - timedelta(days=days_ago)
                )

        if demo_password:
            self.stdout.write(f"Conta de teste: rafa.demo\nSenha temporária: {demo_password}")
        self.stdout.write(self.style.SUCCESS(
            f"Comunidade fictícia pronta: {len(members)} perfis, "
            f"{len(samples)} publicações de demonstração, comentários e conversas."
        ))
