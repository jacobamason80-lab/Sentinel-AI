[Setup]
AppId=SentinelAI.LocalDashboard
AppName=Sentinel AI
AppVersion=1.0.0-rc1
VersionInfoVersion=1.0.0.0
VersionInfoTextVersion=1.0.0-rc1
DefaultDirName={localappdata}\Programs\SentinelAI
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=SentinelAI-Preview
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
UninstallDisplayIcon={app}\SentinelAI.exe

[Files]
Source: "..\dist\SentinelAI\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\Sentinel AI\Synthetic demo"; Filename: "{app}\SentinelAI.exe"; Parameters: "--open-browser"
Name: "{userprograms}\Sentinel AI\Local monitoring"; Filename: "{app}\SentinelAI.exe"; Parameters: "--live --open-browser"
