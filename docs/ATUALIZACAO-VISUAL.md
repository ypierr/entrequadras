# Atualização visual simples — 26/11/2026

## Objetivo
Tornar o Entrequadras mais básico e fácil de usar, sem alterar lógica ou funcionalidades da rede social.

## O que mudou
- Banner inicial compacto, sem figuras decorativas.
- Paleta roxo escuro, lilás, branco e verde-lima preservada.
- Cartões e botões mais simples, com bordas e cantos discretos.
- Espaçamento e tipografia reduzidos para melhorar a leitura.
- Layout responsivo, menu inferior no celular e todos os links e formulários preservados.

## Arquivos alterados
- `templates/social/feed.html`: apenas o conteúdo do banner de boas-vindas.
- `static/social/site.css`: camada CSS de visual simples, no final do arquivo.

Nenhuma view, URL, modelo, migração, script de interação ou banco de dados foi alterado.

## Testar no PowerShell

```powershell
$projeto = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Entrequadras'
Set-Location -LiteralPath $projeto
code .
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

No navegador, acesse http://127.0.0.1:8000/ e use Ctrl+F5 para atualizar o CSS.

Teste cadastro, login, publicação, curtida, comentário, salvar, seguir, busca, notificações, mensagens, perfil e acesso pelo celular.

## Recuperar o visual anterior
Uma marca de segurança foi criada no repositório: `backup-layout-original-2026-11-26`. Para consultar a versão antiga sem substituir suas alterações atuais:

```powershell
git show backup-layout-original-2026-11-26:static/social/site.css
```
