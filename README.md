-- Comandos para inicializar el proyecto --

#Descargar el proyecto de git
#En la carpeta donde guardaras el proyecto
git init
git branch -M main
git remote add origin -link del repositorio-
git pull origin main

#Descargar virtual environments
#Dentro de la carpeta principal
python -m venv .venv

#Activar virtual environment
--Windows PowerShell--
.venv\Scripts\Activate.ps1

--Windows Bash--
source .venv/Scripts/activate

--Linux--
source .venv/bin/activate

#Actualizar pip
python -m pip install --upgrade pip

#Descargar Dependencias
pip install -r requirements.txt

#Activar API
fastapi dev app/main.py

#Crear .env
Crea ".env" en VS code o Vim
Pedir conf en privado.
