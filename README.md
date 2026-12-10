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


## Comunidade de demonstração interativa

A versão atual inclui **9 perfis fictícios** com nomes, cursos e bios; **15 publicações adicionais** sobre vida no campus, além de comentários, curtidas, seguidores, notificações, itens salvos e conversas entre colegas. Os exemplos já presentes em uma instalação anterior são preservados. Os cartazes de oficina de Git e mostra de projetos foram desenhados exclusivamente para o Entrequadras, junto à imagem ilustrativa de campus.

**Aviso:** toda essa comunidade é simulada. Não representa pessoas, universidades, eventos ou conversas verdadeiras.

Para popular o banco pela primeira vez ou completar os exemplos antigos, execute:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
```

Para obter uma nova senha aleatória da conta demonstrativa `rafa.demo`, rode o comando abaixo e copie a senha exibida no seu terminal. **Não publique a senha.** As outras contas de exemplo não aceitam login.

```powershell
.\.venv\Scripts\python.exe manage.py seed_demo --reset-demo-password
```

O comando de dados é idempotente: executá-lo várias vezes não multiplica os exemplos. Contas com mesmo usuário e e-mail diferente são protegidas de substituição.

Veja os **[12 cenários de teste práticos](docs/CENARIOS-TESTE.md)** para comprovar cadastro, busca, mural, publicação, interações, mensagens, perfil, recuperação de senha e administração.

## Qualidade e execução

A suíte agora cobre **18 testes automatizados** com verificação de permissões, exclusão de comentários, preparação dos exemplos e segurança de redirecionamento. O workflow [Testes do Entrequadras](.github/workflows/tests.yml) foi adicionado para rodar validações no GitHub Actions em novas alterações da `main` e pull requests (sujeito às permissões do repositório).

A versão é um **protótipo acadêmico funcional em ambiente local**. Não inclui hospedagem pública, entrega automática de e-mail sem SMTP, login Google sem credenciais OAuth ou mensagens em tempo real. Antes de disponibilizar publicamente, é necessário configurar segurança de produção, hospedagem, backups, moderação e política de privacidade.


## Interface responsiva em janelas minimizadas

A interface mantém o mural visível e adapta a navegação automaticamente ao tamanho da janela.
Em larguras até **660 px**, o menu passa para o rodapé e os atalhos de busca, publicação e perfil ficam no cabeçalho, sem ocupar o espaço do conteúdo. Em telas ainda menores, textos, cartões, formulários e espaçamentos se ajustam para evitar rolagem horizontal.

- Veja [Responsividade e testes em janelas minimizadas](docs/RESPONSIVIDADE.md) para as resoluções e o roteiro de conferência.
- Os fluxos de conta, publicações, mensagens, comentários, notificações e salvos continuam preservados.
- Execute `python manage.py test` com o ambiente virtual ativado para conferir também os testes regressivos do cabeçalho móvel e do CSS.
