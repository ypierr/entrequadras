# Cenários de demonstração do Entrequadras

As pessoas, conversas, cartazes e eventos abaixo são **fictícios**. Os recursos são funcionais no ambiente local, mas os anúncios não correspondem a eventos reais.

## 1. Preparação (Windows / PowerShell)

Abra o terminal na pasta do projeto:

```powershell
$projeto = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Entrequadras'
Set-Location -LiteralPath $projeto
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo --reset-demo-password
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

**Importante:** a senha gerada para `rafa.demo` aparece somente no terminal. Não copie a senha para o repositório. A opção `--reset-demo-password` troca essa senha; rode-a novamente se precisar de outra. As demais contas fictícias não têm senha de acesso, para que não sejam confundidas com usuários reais.

Abra <http://127.0.0.1:8000/> e faça login com `rafa.demo` e a senha exibida.

## 2. Teste guiado (dados conectados)

1. **Mural:** veja publicações sobre o mapa dos laboratórios, a biblioteca, Git e os projetos de turma. Use os filtros **Para você**, **Seguindo** e **Em alta**.
2. **Imagens:** abra o cartaz da mostra acadêmica e a oficina de Git. São artes originais estáticas; a foto do campus também é ilustrativa.
3. **Busca:** pesquise `mapa`, `Git`, `biblioteca` ou um dos nomes fictícios em **Explorar**.
4. **Curtir, comentar e salvar:** na publicação do mapa, clique para curtir e salvar; abra a postagem e deixe um comentário novo.
5. **Salvos:** abra **Salvos** para ver os exemplos que `rafa.demo` já guardou; retire um marcador para testar.
6. **Seguindo:** abra **Seguindo**, siga outro perfil e volte para ver o feed personalizado.
7. **Mensagens:** abra **Mensagens** e continue a conversa com Caio, Lia ou Beatriz. As mensagens enviadas e recebidas são mantidas no SQLite.
8. **Notificações:** abra **Notificações** e use **Marcar como lidas**. Elas refletem exemplos de curtidas, comentários e seguidores.
9. **Perfil:** abra seu perfil e edite nome, bio ou curso. Uma nova publicação também pode ser editada ou excluída por seu autor.
10. **Segundo usuário:** para provar o isolamento de contas, abra uma janela anônima, cadastre outra pessoa fictícia e interaja com `rafa.demo`. Verifique notificações e a privacidade das conversas.
11. **Senha:** use **Esqueci minha senha**. No modo local, o link de recuperação vai para a saída do terminal, não para um e-mail real.
12. **Administração:** rode `manage.py createsuperuser` e abra <http://127.0.0.1:8000/admin/> para revisar as denúncias de teste.

## 3. Testes automáticos

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```

O comando `seed_demo` pode ser repetido: utiliza chaves estáveis e não duplica os registros de demonstração. Não substitui senhas ou dados de usuários que usem o mesmo nome com e-mail diferente; nesse caso, interrompe a operação.

## 4. O que ainda não é produção

Este é um **protótipo acadêmico executado localmente**, não uma rede pública pronta para milhares de pessoas. Mensagens são exibidas ao recarregar a página, sem WebSocket. Login Google depende de credenciais OAuth e envio real de recuperação de senha depende de SMTP. Hospedagem, monitoramento, proteção contra abuso, política de privacidade e moderação contínua precisam de trabalho adicional antes de disponibilizar a pessoas reais.
