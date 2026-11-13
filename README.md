# Entrequadras

Rede social acadêmica para descobrir o que acontece no campus, compartilhar imagens e projetos, e conversar com colegas. O protótipo tem interface em português e funciona com contas e dados persistidos no SQLite local.

## Comece aqui

- [Guia do Windows, PowerShell e VS Code](docs/GUIA-WINDOWS.md)
- [Arquitetura, requisitos do material e evolução](docs/PROJETO.md)

Em um clone novo, execute no PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Abra [http://127.0.0.1:8000/](http://127.0.0.1:8000/). O mural pode ser visitado sem conta. Para interagir, clique em **Criar conta** e use dados de teste. O comando de demonstração também imprime uma senha aleatória na primeira criação de `rafa.demo`.

## Funcionalidades da versão inicial

| Área | Fluxos |
| --- | --- |
| Conta | Cadastro, entrada por usuário ou e-mail, saída, alteração e recuperação de senha, perfil com foto, bio e curso |
| Publicações | Texto, imagem com descrição acessível, link externo, assuntos, edição e exclusão pelo autor |
| Rede | Busca, seguir e deixar de seguir, mural geral, mural de seguidos e página de atividade |
| Interação | Curtir e descurtir, comentar, excluir comentário próprio, salvar e copiar o link da publicação |
| Descoberta | Assuntos do campus, sugestões de pessoas, paginação e ranking por visualizações |
| Conversas | Caixa de entrada e mensagens diretas privadas entre dois perfis, atualizadas ao carregar a página |
| Moderação | Denúncias de publicações e revisão no painel administrativo |
| Integrações | Favorito de navegador para compartilhar páginas e configuração opcional de login Google |

A recuperação de senha imprime o link no terminal por padrão. Para enviar e-mails reais, configure SMTP. O login Google exige um cliente OAuth configurado. A versão inicial é executada localmente.

## Verificações

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```

Material de referência: capítulos 4 a 7 de *Django 5 By Example*, de Antonio Melé (Packt). A implementação, os textos e o visual do Entrequadras foram desenvolvidos para este projeto. A fotografia fictícia de demonstração foi gerada para o protótipo e acompanha o código em `static/social/campus.webp`.
