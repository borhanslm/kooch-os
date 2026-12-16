; The installer of the test program, like the installers of small Windows programs.
Unicode true
Name "Kooch Test Notes"
OutFile "${OUT}/notes-setup.exe"
InstallDir "$PROGRAMFILES\Kooch Test Notes"
VIProductVersion "1.2.3.4"
VIAddVersionKey ProductName "Kooch Test Notes"
VIAddVersionKey CompanyName "KoochOS tests"
VIAddVersionKey FileDescription "Installer"
VIAddVersionKey FileVersion "1.2"
VIAddVersionKey LegalCopyright "GPL"
RequestExecutionLevel admin
Page directory
Page instfiles
Section
  SetOutPath "$INSTDIR"
  File "${OUT}/notes.exe"
  WriteUninstaller "$INSTDIR\uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Kooch Test Notes"
  CreateShortcut "$SMPROGRAMS\Kooch Test Notes\Kooch Test Notes.lnk" "$INSTDIR\notes.exe"
  CreateShortcut "$SMPROGRAMS\Kooch Test Notes\Uninstall.lnk" "$INSTDIR\uninstall.exe"
SectionEnd
Section Uninstall
  Delete "$INSTDIR\*"
  RMDir "$INSTDIR"
SectionEnd
