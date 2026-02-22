; AI Sentinel Desktop - Inno Setup Script
; Creates Windows installer with Start Menu, Desktop icon, and uninstaller

#define MyAppName "AI Sentinel Desktop"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "AI Sentinel"
#define MyAppURL "https://github.com/yourusername/ai-sentinel"
#define MyAppExeName "AI_Sentinel.exe"

[Setup]
AppId={{F8B9D4E2-3C7A-4B1E-9D5F-8A2C6E4F1B3D}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\AI Sentinel
DefaultGroupName=AI Sentinel
OutputDir=Output
OutputBaseFilename=AI_Sentinel_Setup
; Note: If you have icon.ico, uncomment below. For PNG, convert to ICO first.
; SetupIconFile=desktop\resources\icon.ico
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "desktop\resources\config.json"; DestDir: "{userappdata}\AI Sentinel"; Flags: onlyifdoesntexist uninsneveruninstall
; NOTE: Don't use "Flags: ignoreversion" on any shared system files

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: quicklaunchicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{userappdata}\AI Sentinel"

[Code]
function InitializeSetup(): Boolean;
begin
  Result := True;
end;
