@echo off
REM ===========================================================================
REM  Lanceur Windows pour convert_to_docx.ps1
REM  Double-cliquez ce fichier pour convertir le rapport en Word.
REM ===========================================================================

cd /d "%~dp0"

echo.
echo ====================================================================
echo   VisEauOise - Conversion du rapport Markdown en Word (.docx)
echo ====================================================================
echo.

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0convert_to_docx.ps1" %*

echo.
echo ====================================================================
echo   Fin du script. Appuyez sur une touche pour fermer.
echo ====================================================================
pause > nul
