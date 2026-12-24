; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{C4597B04-36D7-5778-9C80-D13D6F438F26}
AppName=LED Tank Battle
AppVersion={#AppVersion}
AppVerName=LED Tank Battle {#AppVersion}
DefaultDirName={autopf}\LED Tank Battle
DefaultGroupName=LED Tank Battle
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDTankBattleSetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDTankBattle.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDTankBattle\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Tank Battle"; Filename: "{app}\LEDTankBattle.exe"
Name: "{autodesktop}\LED Tank Battle"; Filename: "{app}\LEDTankBattle.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDTankBattle.exe"; Description: "&Play LED Tank Battle now"; Flags: nowait postinstall skipifsilent
