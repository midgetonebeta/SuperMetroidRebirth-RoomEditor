@echo off
title Room editor
cd /d R:\GameDev\SuperMetroidRebirth\editor
py -3.12 editor.py --open
if errorlevel 1 pause
