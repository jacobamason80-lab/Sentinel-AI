[Setup]
AppId=SentinelAI.LocalDashboard
AppName=Sentinel AI
AppVersion=0.2.0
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
