; Script do Inno Setup - AAA Clicker
; -----------------------------------
; Gera um instalador .exe que:
;   - Copia o Autoclicker.exe para Program Files
;   - Cria atalho no Menu Iniciar
;   - Cria atalho na Área de Trabalho (opcional, marcado por padrão)
;   - Cria um desinstalador (aparece em "Aplicativos instalados" do Windows)
;
; Como usar:
;   1. Baixe e instale o Inno Setup: https://jrsoftware.org/isdl.php
;   2. Antes de compilar, gere o Autoclicker.exe normalmente (veja o README.md
;      principal do projeto) e garanta que ele está em: ..\dist\Autoclicker.exe
;      (ou seja: a pasta "dist" um nível acima da pasta "installer")
;   3. Abra este arquivo (setup.iss) com o Inno Setup, ou clique nele com o
;      botão direito -> "Compile" se tiver associação de arquivo instalada.
;   4. O instalador final aparece em: installer\Output\AAA_Clicker_Setup.exe

#define MyAppName "AAA Clicker"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Andre"
#define MyAppExeName "Autoclicker.exe"

[Setup]
AppId={{6C6E5B7B-6E58-4C60-9C4A-AAA0CL1CKER01}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=Output
OutputBaseFilename=AAA_Clicker_Setup
Compression=lzma
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar um atalho na Área de Trabalho"; GroupDescription: "Atalhos adicionais:"; Flags: checkedonce

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Desinstalar {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Abrir {#MyAppName} agora"; Flags: nowait postinstall skipifsilent
