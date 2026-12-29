# Inventario de Ventas
Enlace del video 
https://www.youtube.com/watch?v=E-pBFJw8Rm8

Sitio web full-stack para controlar el inventario de una tienda.
Frontend en HTML, CSS y JavaScript. Backend en Python con Flask. Base de datos SQLite.

## Como ejecutarlo

1. Instalar las dependencias:

   pip install -r requirements.txt

2. Encender el servidor:

   cd backend
   python app.py

3. Abrir en el navegador: http://127.0.0.1:5000

La primera vez se crea la base de datos con datos de ejemplo (archivo seed.sql).

## Pruebas

Pruebas automaticas:

   python -m pytest tests -v

Peticiones de la coleccion (con el servidor encendido):

   python tests/ejecutar_coleccion.py

La coleccion para Postman esta en tests/inventario.postman_collection.json
(Import en Postman y ejecutar con el Collection Runner).

## Carpetas

- backend: servidor Flask, base de datos y validaciones
- frontend: paginas, estilos y scripts
- tests: pruebas de Pytest y coleccion de Postman
- docs: informe, diagramas y capturas
