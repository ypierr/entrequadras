# Arquitetura e evolução

## Estrutura do código

| Caminho | Responsabilidade |
| --- | --- |
| `manage.py` | Entrada dos comandos do Django |
| `config/settings.py` | Banco, idioma, fuso, arquivos estáticos, mídia, e-mail, autenticação e variáveis de ambiente |
| `config/urls.py` | Rotas raiz, administração, senhas e rotas OAuth quando habilitadas |
| `config/asgi.py`, `config/wsgi.py` | Pontos de entrada para servidores compatíveis com Django |
| `social/models.py` | Perfis, posts, comentários, seguidores, notificações, mensagens e denúncias |
| `social/forms.py` | Cadastro, login por e-mail, validação de campos e normalização das fotos |
| `social/views.py`, `social/urls.py` | Consultas, regras de autorização, interações e rotas da aplicação |
| `social/admin.py`, `social/context.py` | Painel administrativo e dados globais de navegação |
| `social/migrations/` | Evolução versionada do esquema |
| `social/management/commands/seed_demo.py` | Dados fictícios para demonstração local |
| `social/tests.py` | Testes de autenticação, feed, interações, upload, permissões e mensagens |
| `templates/base.html`, `templates/social/` | Estrutura comum, mural, perfis, busca, conversas e demais telas |
| `templates/registration/` | Telas de conta e modelo do e-mail de recuperação |
| `static/social/site.css`, `static/social/site.js` | Layout responsivo, interações Fetch, paginação e compartilhamento |
| `static/social/campus.webp` | Imagem gerada para representar a foto fictícia do mural |
| `requirements.txt`, `.gitignore` | Dependências diretas e exclusões do controle de versão |
| `docs/` | Guia de operação e documentação técnica |

## Do material de aula ao protótipo

| Referência | Implementação |
| --- | --- |
| Cap. 4 · Building a Social Website | Conta, perfil, recuperação de senha, autenticação e upload de mídia |
| Cap. 5 · Implementing Social Authentication | Login por e-mail, validação de unicidade e integração opcional com Google |
| Cap. 6 · Sharing Content on Your Website | Upload de imagens, foto redimensionada, link de origem, favorito do navegador, curtidas por Fetch e botão Carregar mais |
| Cap. 7 · Tracking User Actions | Seguidores, mural de seguidos, atividade, contagem e ranking de visualizações no SQLite |
| Extensões do Entrequadras | Tópicos de campus, comentários, salvos, mensagens diretas e denúncias |

O favorito preenche o título e o endereço da página atual e deixa o envio para confirmação no formulário. Para compartilhar uma foto, anexe um arquivo autorizado ou informe o endereço no campo de origem. A publicação usa texto, uma imagem local e/ou um link. O servidor guarda e exibe o link sem buscar o conteúdo no site de origem.

As interações de curtir, comentar e seguir geram registros de notificação. O mural **Seguindo** mostra posts da própria conta e dos perfis seguidos. A página **Atividade** lista as interações dos perfis seguidos que geraram notificações. As visualizações aumentam ao abrir a página de detalhes e alimentam **Em alta**, com curtidas como desempate.

## Configuração opcional

### Google

Crie um cliente OAuth do tipo aplicativo da Web no Google Cloud. Para o servidor local padrão, use como URI de redirecionamento autorizada `http://127.0.0.1:8000/identidade/google/login/callback/`. Abra o site usando exatamente o mesmo host e porta configurados no cliente. Se o aplicativo OAuth estiver em teste, inclua sua conta na lista de usuários de teste.

No mesmo PowerShell que iniciará o servidor, defina as variáveis com os valores do cliente OAuth.

```powershell
$env:ENTREQUADRAS_GOOGLE_CLIENT_ID = 'COLE_AQUI_O_ID_DO_CLIENTE'
$env:ENTREQUADRAS_GOOGLE_CLIENT_SECRET = 'COLE_AQUI_O_SEGREDO_DO_CLIENTE'
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

O botão **Entrar com Google** é exibido quando as duas variáveis estão presentes. O fluxo usa django-allauth e não vincula automaticamente uma conta local existente a partir de um e-mail coincidente. Use uma conta Google de teste com endereço distinto para a primeira verificação.

### SMTP

O backend de e-mail local usa o console. Para um servidor SMTP, configure `ENTREQUADRAS_EMAIL_BACKEND` com `django.core.mail.backends.smtp.EmailBackend`, além de `ENTREQUADRAS_EMAIL_HOST`, `ENTREQUADRAS_EMAIL_PORT`, `ENTREQUADRAS_EMAIL_USER`, `ENTREQUADRAS_EMAIL_PASSWORD`, `ENTREQUADRAS_EMAIL_TLS` e `ENTREQUADRAS_FROM_EMAIL`. Os valores ficam no ambiente de execução.

## Próximas iterações

1. Testar o callback Google com credenciais próprias e validar a entrega real de e-mail.
2. Evoluir a moderação com bloqueio de perfis, limites de uso e gerenciamento de conta.
3. Preparar hospedagem, com banco gerenciado se necessário, armazenamento de mídia, HTTPS e backups. Configurar `ENTREQUADRAS_DEBUG=0`, `ENTREQUADRAS_SECRET_KEY` e `ENTREQUADRAS_HOSTS`. Em modo de produção, HSTS fica ativo por um ano por padrão. Só habilite `ENTREQUADRAS_HSTS_SUBDOMAINS=1` e `ENTREQUADRAS_HSTS_PRELOAD=1` depois de confirmar que todos os subdomínios também usam HTTPS de forma permanente.
4. Avaliar Redis para ranking e processamento assíncrono caso o tráfego justifique a dependência.
5. Avaliar atualização em tempo real para mensagens, com base no uso do protótipo.

O arquivo SQLite, os uploads, o ambiente virtual e a chave de desenvolvimento ficam fora do Git. Use dados fictícios nas demonstrações. O aplicativo foi construído com Django 5.2 LTS, SQLite, HTML, CSS e JavaScript sem etapa de compilação do frontend.

[Django 5.2](https://docs.djangoproject.com/en/5.2/) · [Provedor Google do django-allauth](https://docs.allauth.org/en/latest/socialaccount/providers/google.html)
