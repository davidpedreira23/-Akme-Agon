# Akme-Agon

> Controle suas horas de estudo, bata suas metas e acompanhe sua evolução.

![Tela do Akme-Agon](screenshot.png)

## O que é o Akme-Agon?

O Akme-Agon é um projeto desenvolvido por mim, David. O início do projeto vem do dia **03/12/2026** e surgiu de uma dificuldade pessoal: conseguir terminar metas de estudo e gerenciar o progresso dessas metas.

Com ele, você registra quanto tempo estudou, acompanha o avanço da meta do mês e da semana, e conquista troféus pelo caminho.

### Funcionalidades

- **Cronômetro** para estudar com a contagem de tempo rodando, e **lançamento manual** para registrar dias passados.
- **Matérias personalizáveis**, com o total de horas de cada uma.
- **Metas mensal e semanal** com barra de progresso, quanto falta e o ritmo necessário.
- **Painel** com total geral, sequência de dias estudando (streak), gráficos por dia e por semana e um calendário de estudo.
- **Histórico** de todos os dias, com o total do dia e o total de horas na vida.
- **Troféus**: 20 medalhas, de Bronze a Mítico, com a porcentagem de progresso de cada uma.
- **Caracteres** (aba especial, separada do resto): uma biblioteca dos caracteres ou palavras que você aprendeu, com comentário e data de cada um, uma meta total e uma meta mensal com barra de progresso. Cada idioma tem a sua própria biblioteca, sem misturar com as outras. As horas de estudo e o histórico não são afetados, e os itens aprendidos contam só para os troféus de idiomas.
- **Exclusão protegida**: para apagar uma matéria ou um registro é preciso digitar uma frase de confirmação.

## Como usar o Akme-Agon

O Akme-Agon é um programa de desktop para **Windows**. Não precisa instalar nada além dele. No **Linux**, veja a seção própria mais abaixo.

1. Na aba [Releases](https://github.com/davidpedreira23/-Akme-Agon/releases), baixe o arquivo `Akme-Agon-windows.zip`.
2. Extraia o zip (botão direito, **Extrair tudo**) e abra a pasta `Akme-Agon`. Não execute o programa de dentro do zip.
3. Dê dois cliques em `Akme-Agon.exe`.
4. O Akme-Agon abre em uma janela própria. **Não é preciso deixar nenhum CMD aberto**.
5. Para sair, basta fechar a janela. Tudo o que você registrou já foi salvo.

**Observações**

- Na primeira abertura, o Windows ou o antivírus pode avisar que o arquivo é novo e desconhecido. Isso é comum em programas pequenos e independentes.
- O programa usa o WebView2 da Microsoft, que já vem no Windows 11 e na maioria dos Windows 10 atualizados.
- O app pode levar alguns segundos para abrir.

### Linux

1. Na aba [Releases](https://github.com/davidpedreira23/-Akme-Agon/releases), baixe `Akme-Agon-linux.tar.gz` e extraia.
2. Dentro da pasta, rode `./instalar-linux.sh`. Ele instala o programa no seu usuário e cria o atalho **Akme-Agon** no menu de aplicativos.
3. Abra o Akme-Agon pelo menu. Ele abre no seu navegador padrão. Ao fechar a aba, o programa encerra sozinho.

Não é preciso instalar GTK nem bibliotecas extras. Se o programa pronto não rodar na sua distribuição (versões muito antigas do Linux), o instalador usa o Python 3, que já vem na maioria delas. Se preferir, também dá para rodar o `Akme-Agon` direto da pasta extraída, sem instalar.

**Rodando pelo código (opcional).** Com o Python 3, rode `python app.py` na pasta do projeto. Para ter uma janela própria em vez do navegador, no Arch Linux:

```
sudo pacman -S --needed python python-gobject gtk3 webkit2gtk-4.1
python -m venv --system-site-packages .venv
source .venv/bin/activate
pip install pywebview
python app.py
```

Nas próximas vezes, basta `./iniciar.sh`. Se a janela abrir em branco, tente `WEBKIT_DISABLE_DMABUF_RENDERER=1 python app.py`. Se a janela não abrir, o programa usa o navegador sozinho.

**Wine.** O WebView2 da Microsoft não funciona no Wine, e por isso a janela abria em branco. Nas versões novas, o `.exe` detecta o Wine e abre no navegador do Linux, em `http://127.0.0.1:8765`, e encerra ao fechar a aba. Se ficar preso, use `wineserver -k`.

### Onde ficam os meus dados?

Tudo é salvo em um banco de dados local (SQLite), no arquivo:

```
%APPDATA%\Akme-Agon\estudo.db          (Windows)
~/.local/share/Akme-Agon/estudo.db    (Linux)
```

Para abrir essa pasta, aperte `Win + R`, digite `%APPDATA%\Akme-Agon` e confirme. Os dados continuam lá depois de fechar o programa, desligar o computador ou mover o `.exe` de lugar.

- **Backup:** copie o arquivo `estudo.db`. Na aba **Matérias** também há um backup em texto, com os botões "Gerar backup" e "Restaurar".
- **Trazer dados da versão antiga** (a que usava o arquivo `iniciar`): coloque o `estudo.db` antigo na mesma pasta do `Akme-Agon.exe` antes de abrir o programa pela primeira vez. Ele é importado automaticamente.

## Segurança e transparência

O Akme-Agon foi pensado para ser fácil de verificar:

- **Seus dados ficam só no seu computador.** Não há conta, login, anúncios nem envio de informações para a internet. O programa conversa apenas com ele mesmo (`127.0.0.1`), e a interface inteira está em `index.html`, sem nenhum recurso externo.
- **Código aberto (MIT).** Tudo o que o programa faz pode ser lido neste repositório.
- **O download é compilado em público.** O arquivo da aba Releases é gerado automaticamente pelo GitHub Actions a partir do código deste repositório (veja `.github/workflows/build.yml`). Cada release traz o `SHA256SUMS.txt` e uma atestação de origem.

### Como conferir o que você baixou

1. **Impressão digital (SHA-256).** No PowerShell, na pasta do download:
   ```
   Get-FileHash Akme-Agon-windows.zip -Algorithm SHA256
   ```
   O resultado deve ser igual ao do arquivo `SHA256SUMS.txt` do release.
2. **Origem do arquivo.** Com o [GitHub CLI](https://cli.github.com/) instalado:
   ```
   gh attestation verify Akme-Agon-windows.zip -R davidpedreira23/-Akme-Agon
   ```
   Se der certo, o arquivo foi realmente gerado por este repositório.
3. **Antivírus.** Resultado da análise no VirusTotal: *(link a adicionar)*.

### Por que o Windows mostra um aviso?

O Akme-Agon ainda **não tem assinatura digital**, e o Windows (SmartScreen) avisa sobre qualquer programa novo e pouco baixado. Para abrir:

- No navegador, ao baixar: clique em **Manter** e depois em **Manter mesmo assim**.
- Ao abrir o programa, o Windows mostra "O Windows protegeu o computador" com apenas o botão **Não executar**. Clique em **Mais informações**, e o botão **Executar assim mesmo** aparece.
- Para evitar o aviso, antes de extrair o `.zip`, clique nele com o botão direito, escolha **Propriedades**, marque **Desbloquear** (se a opção aparecer) e clique em **OK**. Depois extraia normalmente.

Se preferir não executar o `.exe`, dá para rodar direto do código: instale o Python 3, rode `pip install pywebview` e depois `python app.py`.

## Para desenvolvedores: gerar o .exe

Você precisa do [Python 3](https://www.python.org/downloads/) instalado (de preferência 3.12 ou 3.13). Com todos os arquivos do projeto na mesma pasta (`app.py`, `server.py`, `index.html`, `icon.ico` e `build.bat`), dê dois cliques no `build.bat`. O programa pronto fica em `dist\Akme-Agon.exe`.

Os downloads oficiais são gerados pelo GitHub Actions. O `build.bat` serve para compilar no seu próprio computador.

Para rodar sem gerar o `.exe`, use `python app.py` (janela própria) ou `python server.py` (abre no navegador, em `http://localhost:8765`).

## Significado do nome e da logo

**Akme** vem do grego e significa o auge, o pico máximo.

**Agon**, também do grego, remete à luta e à disputa. No projeto, representa a determinação, o estudo até a exaustão e o foco máximo.

Juntos, os dois nomes representam o propósito do Akme-Agon: chegar ao ponto mais alto por meio de dedicação total.

A **logo** é inspirada no escudo e no símbolo dos espartanos, e lembra a letra **A**, inicial de Akme e Agon. Esparta representa o mais alto nível de dedicação, esforço e sacrifício.

## Status

Versão **beta**, em desenvolvimento.
