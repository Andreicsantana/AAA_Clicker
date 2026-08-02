# AAA Clicker

Autoclicker com painel gráfico para Windows. Simula cliques de mouse ou
sequências de teclas em intervalos configuráveis, com atalho de
iniciar/parar customizável.

## ⬇️ Download

**[Baixar a versão mais recente (AAA_Clicker_Setup.exe)](https://github.com/Andreicsantana/AAA_Clicker/releases/latest/download/AAA_Clicker_Setup.exe)**

Esse link sempre baixa o instalador da última versão publicada — não
precisa procurar manualmente na página de Releases. Depois de baixar,
veja a seção [Download e instalação](#download-e-instalação) abaixo
para o passo a passo.

> ⚠️ **Aviso**: usar autoclicker em jogos online pode violar os Termos de
> Uso da plataforma e resultar em banimento da conta. Use por sua conta e
> risco, e evite usar em experiências com sistemas anti-cheat ou em modos
> competitivos.

---

## Índice

- [Download e instalação](#download-e-instalação)
- [Como usar](#como-usar)
- [Configurações salvas](#configurações-salvas)
- [Rodando a partir do código-fonte](#rodando-a-partir-do-código-fonte)
- [Gerando o executável (.exe)](#gerando-o-executável-exe)
- [Gerando o instalador (Setup.exe)](#gerando-o-instalador-setupexe)
- [Solução de problemas](#solução-de-problemas)

---

## Download e instalação

Existem duas formas de instalar:

### Opção 1 - Instalador (recomendado)

1. Baixe o `AAA_Clicker_Setup.exe`.
2. Dê dois cliques para rodar.
3. O Windows pode mostrar um aviso do SmartScreen ("O Windows protegeu o
   seu PC") porque o instalador não é assinado digitalmente — isso é
   normal para programas pequenos/independentes. Clique em **"Mais
   informações"** → **"Executar assim mesmo"**.
4. Siga o assistente (você pode escolher criar ou não um atalho na Área
   de Trabalho).
5. Pronto — o programa aparece no Menu Iniciar e pode ser desinstalado
   normalmente por "Aplicativos instalados" do Windows.

### Opção 2 - Executável avulso (portátil)

1. Baixe apenas o `Autoclicker.exe`.
2. Coloque em qualquer pasta e rode direto, sem instalar nada.
3. Um arquivo `autoclicker_config.json` será criado ao lado do `.exe` na
   primeira vez que você fechar o programa — é onde suas preferências
   ficam salvas.

---

## Como usar

1. **Escolha o modo**:
   - **Clique do mouse**: clica repetidamente um botão do mouse.
   - **Sequência de teclado**: pressiona teclas em uma ordem definida por
     você, repetindo em loop.

2. **Configure o intervalo** entre as ações, em horas / minutos /
   segundos / milissegundos. Para cliques rápidos, use apenas o campo
   **ms** (por exemplo, `50 ms` ≈ 20 cliques por segundo).

3. **Modo mouse**: escolha o botão (esquerdo/direito/meio) e se o clique
   é único ou duplo.

4. **Modo teclado**: clique em **"+ Adicionar tecla"**, depois pressione
   a tecla real que você quer usar naquele slot (funciona com letras,
   números, espaço, teclas de função, etc. — não precisa digitar nada).
   Repita para montar a sequência completa. Clique no **x** abaixo de um
   slot para removê-lo, ou clique no próprio slot novamente para
   trocar a tecla.

5. **Número fixo de repetições** (opcional): marque a caixa se quiser
   que o autoclicker pare sozinho depois de X cliques/teclas, em vez de
   rodar indefinidamente.

6. **Atalho de iniciar/parar**: por padrão é `Shift + F6`. Clique em
   **"Alterar..."** e pressione a combinação que quiser (com ou sem
   Shift/Ctrl/Alt) para definir seu próprio atalho.

7. Clique em **Iniciar** (ou use o atalho) para começar. **ESC** sempre
   para a rotina imediatamente, não importa o que estiver configurado —
   use isso como botão de emergência.

---

## Configurações salvas

Todas as suas preferências (modo, intervalo, sequência de teclas,
atalho, etc.) são salvas automaticamente em `autoclicker_config.json`,
na mesma pasta do programa, toda vez que você fecha a janela. Na próxima
vez que abrir, tudo volta como estava.

Se quiser resetar tudo para o padrão, basta apagar esse arquivo.

---

## Rodando a partir do código-fonte

Requer Python 3.10+ instalado.

```
pip install pynput
python AAA_Clicker.py
```

---

## Gerando o executável (.exe)

```
pip install pynput pyinstaller
pyinstaller --onefile --noconsole --name Autoclicker AAA_Clicker.py
```

O executável final aparece em `dist\Autoclicker.exe`.

> Se o comando `pyinstaller` não for reconhecido no PowerShell (comum em
> instalações do Python vindas da Microsoft Store), rode assim:
> ```
> python -m PyInstaller --onefile --noconsole --name Autoclicker AAA_Clicker.py
> ```

---

## Gerando o instalador (Setup.exe)

O instalador é feito com o [Inno Setup](https://jrsoftware.org/isdl.php)
(gratuito). O script já está pronto em `installer/setup.iss`.

1. Instale o Inno Setup.
2. Gere o `dist\Autoclicker.exe` primeiro (passo anterior).
3. Abra `installer/setup.iss` com o Inno Setup (ou clique com o botão
   direito nele → **Compile**).
4. O instalador final aparece em `installer/Output/AAA_Clicker_Setup.exe`.

Esse instalador cria atalho no Menu Iniciar, atalho opcional na Área de
Trabalho, e um desinstalador que aparece em "Aplicativos instalados" do
Windows.

---

## Solução de problemas

**"pyinstaller não é reconhecido como comando"**
O Python da Microsoft Store instala scripts numa pasta fora do PATH.
Use `python -m PyInstaller ...` em vez de `pyinstaller ...`, ou adicione
a pasta `Scripts` do Python ao PATH do Windows.

**"Script file ... does not exist" ao rodar o PyInstaller**
Você não está na pasta onde o arquivo `.py` está salvo. Use `cd` para
entrar na pasta certa antes de rodar o comando, ou informe o caminho
completo entre aspas (necessário se o caminho tiver espaços).

**O Windows Defender/SmartScreen bloqueia o instalador ou o .exe**
Normal para programas não assinados digitalmente. Clique em "Mais
informações" → "Executar assim mesmo". Se preferir, você pode assinar o
executável com um certificado de assinatura de código (pago) para
evitar esse aviso.

**Uma tecla configurada não parece fazer nada dentro do jogo**
Alguns jogos (inclusive o Roblox, dependendo da ação) esperam que a
tecla fique **pressionada por um tempo** para registrar movimento
contínuo (como W/A/S/D), enquanto o autoclicker faz um toque rápido
(pressiona e solta). Teclas de ação única (como números de hotbar)
tendem a funcionar melhor com esse tipo de automação. Além disso, jogos
com sistemas anti-cheat podem ignorar de propósito entradas simuladas
por software como este.

**Quero trocar uma tecla da sequência e ela não muda**
Clique diretamente no slot da tecla (não no "x") — o botão vai mostrar
"..." indicando que está esperando você pressionar a nova tecla.