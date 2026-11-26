# Responsividade e janelas minimizadas

A interface do Entrequadras se ajusta automaticamente à largura do navegador.
Funciona no navegador de um PC maximizado, em uma janela estreita ao lado de outros aplicativos e no celular.

## Regras implementadas

| Largura da janela | Comportamento |
| --- | --- |
| Maior que 970 px | Menu lateral, conteúdo central e coluna de assuntos |
| 661 a 970 px | Menu lateral e conteúdo central; assuntos acessíveis pelo filtro |
| Até 660 px | Conteúdo em uma coluna, menu fixo no rodapé e atalhos no cabeçalho |
| Até 390 px | Tipografia e botões mais compactos para evitar rolagem horizontal |
| Até 355 px | Logotipo simplificado para preservar espaço de navegação |
| Altura até 430 px e largura até 660 px | Cabeçalho e menu um pouco mais baixos para janelas minimizadas |

No modo estreito, a navegação inferior ocupa somente a área do rodapé. O conteúdo permanece rolável, com espaço reservado para o menu. A interface conserva as cores originais.

## O problema corrigido

O CSS do layout simplificado havia criado uma regra de `top: 20px` para ambas as colunas.
Na tela estreita, esse valor conflitava com o `bottom: 0` do menu móvel,
fazendo a camada branca do menu ocupar quase a tela inteira.

A nova regra `.layout > .left-rail { inset: auto 0 0 0; height: auto; }`
corrige o posicionamento sem alterar rotas, views, modelos ou banco de dados.

## Teste manual no computador

1. Abra a pasta `Documentos/Entrequadras` no VS Code.
2. Inicie o Django:

   ```powershell
   $projeto = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Entrequadras'
   Set-Location -LiteralPath $projeto
   .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
   ```

3. Acesse <http://127.0.0.1:8000/>. Pressione `Ctrl+F5` para forçar o CSS atualizado.
4. Reduza a janela a aproximadamente 500 px de largura, como na captura da solicitação.
5. O menu **Mural, Explorar, Mensagens, Notificações, Salvos** deve ficar no **rodapé**, sem cobrir a página.
6. Entre com uma conta e confira o atalho **Criar publicação** (ícone de `+`) no cabeçalho. O avatar abre o perfil.
7. Teste as telas de **Salvos**, **Mensagens**, **Conversas**, **Perfil**, **Explorar**, **Publicar** e **Cadastro**.
8. Confira com o zoom do navegador em 100% e também com `Ctrl++` para ampliar e verificar se nada fica inacessível.

**Observação:** mudanças em templates HTML podem exigir reiniciar um Django executado com `--noreload`. Para reiniciar, pressione `Ctrl+C` no terminal e execute novamente o comando acima.

## Verificação automatizada

Além da suíte de testes Django, foram feitos testes reais de layout num navegador Edge em larguras de **320, 375, 390, 500, 660, 768, 1024 e 1440 px**, incluindo a resolução de **500 × 320 px**. Verificações: ausência de rolagem horizontal, menu fixo no lugar correto, conteúdo visível e acesso ao botão de publicar em telas compactas.

O projeto ainda é uma aplicação local de demonstração. O comportamento em navegadores móveis reais pode variar; por isso, também é recomendável testar pelo aparelho quando possível.
