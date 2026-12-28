@echo off
setlocal
title Bien dich bao cao LaTeX - XeLaTeX
pushd "%~dp0"
if errorlevel 1 goto failpath

if not exist "main.tex" (
    echo Khong tim thay main.tex.
    echo Hay dat file Tao_PDF.bat cung thu muc voi main.tex.
    goto fail
)

where xelatex.exe >nul 2>&1
if errorlevel 1 (
    echo Chua tim thay XeLaTeX trong PATH.
    echo Cai MiKTeX hoac TeX Live, sau do dong va mo lai cua so nay.
    goto fail
)

where bibtex.exe >nul 2>&1
if errorlevel 1 (
    echo Chua tim thay BibTeX trong PATH.
    goto fail
)

echo [1/4] XeLaTeX - buoc 1
xelatex -interaction=nonstopmode -halt-on-error main.tex
if errorlevel 1 goto fail

echo [2/4] BibTeX - tai lieu tham khao
bibtex main
if errorlevel 1 goto fail

echo [3/4] XeLaTeX - buoc 2
xelatex -interaction=nonstopmode -halt-on-error main.tex
if errorlevel 1 goto fail

echo [4/4] XeLaTeX - buoc 3
xelatex -interaction=nonstopmode -halt-on-error main.tex
if errorlevel 1 goto fail

if not exist "main.pdf" goto fail
echo.
echo THANH CONG: "%CD%\main.pdf"
start "" "%CD%\main.pdf"
popd
pause
exit /b 0

:fail
echo.
echo BIEN DICH CHUA THANH CONG. Xem main.log neu co.
popd
pause
exit /b 1

:failpath
echo Khong mo duoc thu muc chua file.
pause
exit /b 1
