# Guia de acesso e execução no Windows

## Abrir o projeto no VS Code

O projeto foi preparado para ficar em `Documentos\Entrequadras`. No PowerShell, estes comandos usam a pasta Documentos do Windows, inclusive se ela estiver sincronizada com o OneDrive.

```powershell
$projeto = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Entrequadras'
Set-Location -LiteralPath $projeto
code .
```

Se `code` não estiver disponível, abra o VS Code, use **Arquivo > Abrir Pasta** e selecione **Entrequadras** dentro de Documentos. No VS Code, abra **Terminal > Novo Terminal** e use PowerShell.

## Rodar uma instalação já preparada

```powershell
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Abra [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Mantenha o terminal aberto enquanto usa o site. Pressione **Ctrl+C** no terminal para encerrar.

## Preparar um clone novo

Pré-requisitos: Python 3.12 a 3.14, Git e VS Code. Uma conta autorizada no GitHub é necessária para clonar enquanto o repositório estiver privado.

Execute o primeiro bloco somente se a pasta ainda não existir. O Git normalmente abre o fluxo de autenticação no navegador quando necessário.

```powershell
Set-Location -LiteralPath ([Environment]::GetFolderPath('MyDocuments'))
git clone https://github.com/ypierr/entrequadras.git Entrequadras
Set-Location -LiteralPath .\Entrequadras
code .
```

Dentro da pasta, crie o ambiente virtual, instale as dependências e inicialize o banco. Os comandos chamam o executável do ambiente virtual diretamente e funcionam sem executar `Activate.ps1`.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

## Roteiro de demonstração

O roteiro completo e atualizado está em [CENARIOS-TESTE.md](CENARIOS-TESTE.md). Para usar a conta fictícia de demonstração `rafa.demo` com publicações, conversas e notificações já preenchidas, gere uma senha local (ela aparece apenas no terminal):

```powershell
.\.venv\Scripts\python.exe manage.py seed_demo --reset-demo-password
```

1. Abra o mural. Clique em **Criar conta** e cadastre um usuário com e-mail fictício, como um endereço com final `@example.com`.
2. Abra outra janela anônima e crie uma segunda conta. Você também pode usar um perfil fictício já exibido em **Explorar** para testar seguir e abrir uma conversa.
3. Publique um texto com foto e descrição. Na outra conta, siga o autor, curta, comente e salve.
4. Na primeira conta, abra **Notificações**. Na segunda, confira **Seguindo** e **Salvos**.
5. Envie uma mensagem e abra **Mensagens** na conta destinatária.
6. Teste a redefinição de senha em **Entrar > Esqueci minha senha**. No modo local, copie o endereço exibido no terminal do servidor.
7. Para abrir a administração, crie uma conta administrativa interativamente.

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

O painel fica em [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).

## Alterar e registrar uma versão

Faça as alterações no VS Code. Use os testes antes de enviar a revisão.

```powershell
git status
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
git add -- caminho-do-arquivo-alterado
git diff --cached
git commit -m "Descreva sua alteração"
git push
```

Para receber as alterações já enviadas ao repositório:

```powershell
git pull --ff-only
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
```

## Problemas comuns

| Sintoma | Ação |
| --- | --- |
| `py` não reconhecido | Verifique com `python --version`. Se for o Python instalado, use `python -m venv .venv`. |
| Executável em `.venv` não encontrado | Crie o ambiente virtual dentro do projeto com `py -m venv .venv`. |
| `No module named django` | Reinstale as dependências com `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. |
| `no such table` | Rode `.\.venv\Scripts\python.exe manage.py migrate`. |
| Porta 8000 em uso | Rode `.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8001` e abra a porta 8001. |
| `Repository not found` ao clonar | Confira se o Git está autenticado como `ypierr` ou como um colaborador autorizado. |
| Alterações em modelos | Rode `.\.venv\Scripts\python.exe manage.py makemigrations`, revise e versione a migração e aplique com `migrate`. |

## Tornar o código público futuramente

No repositório do GitHub, abra **Settings > General > Danger Zone > Change repository visibility**. Revise o histórico e confirme a opção pública quando decidir publicar. Isso muda a visibilidade do código no GitHub. A hospedagem do site é uma etapa própria.

[Instruções oficiais sobre visibilidade no GitHub](https://docs.github.com/pt/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility)
