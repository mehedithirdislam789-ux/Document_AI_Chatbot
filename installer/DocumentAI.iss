#define MyAppName "Document AI Chatbot"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Skill to Startup"
#define MyAppExeName "DocumentAI.exe"

[Setup]

AppId=DocumentAI.Chatbot

AppName={#MyAppName}

AppVersion={#MyAppVersion}

AppPublisher={#MyAppPublisher}

DefaultDirName=D:\Document_AI_Chatbot_Installed

DefaultGroupName={#MyAppName}

DisableDirPage=yes

DisableProgramGroupPage=yes

PrivilegesRequired=lowest

OutputDir=..\installer_output

OutputBaseFilename=DocumentAI_Setup_v1.0

Compression=lzma2

SolidCompression=yes

WizardStyle=modern

ArchitecturesAllowed=x64compatible

UninstallDisplayIcon={app}\{#MyAppExeName}


[Files]

Source: "..\dist\DocumentAI.exe"; DestDir: "{app}"; Flags: ignoreversion

Source: "..\backend\*"; DestDir: "{app}\backend"; Flags: recursesubdirs createallsubdirs ignoreversion; Excludes: "__pycache__\*,*.pyc"

Source: "..\frontend\*"; DestDir: "{app}\frontend"; Flags: recursesubdirs createallsubdirs ignoreversion; Excludes: "__pycache__\*,*.pyc"

Source: "..\.streamlit\*"; DestDir: "{app}\.streamlit"; Flags: recursesubdirs ignoreversion

Source: "..\tests\*"; DestDir: "{app}\tests"; Flags: recursesubdirs ignoreversion

Source: "..\requirements.txt"; DestDir: "{app}"; Flags: ignoreversion

Source: "..\setup.ps1"; DestDir: "{app}"; Flags: ignoreversion

Source: "..\.env.example"; DestDir: "{app}"; Flags: ignoreversion

Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion


[Icons]

Name: "{group}\Document AI Chatbot"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"

Name: "{autodesktop}\Document AI Chatbot"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"


[Run]

Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\setup.ps1"""; WorkingDir: "{app}"; StatusMsg: "Preparing the application environment..."; Flags: waituntilterminated