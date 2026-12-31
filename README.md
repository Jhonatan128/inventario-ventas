\# Inventario de Ventas



\## Enlace del video

https://www.youtube.com/watch?v=E-pBFJw8Rm8



Sitio web full-stack para controlar el inventario de una tienda.

\- \*\*Frontend:\*\* HTML, CSS y JavaScript.

\- \*\*Backend:\*\* Python con Flask.

\- \*\*Base de datos:\*\* Microsoft SQL Server (`inventario\_db`).



\## Requisitos

\- Python 3.x

\- Microsoft SQL Server (local o remoto) y SQL Server Management Studio (SSMS)

\- ODBC Driver for SQL Server instalado en el equipo

\- Dependencias de Python (`requirements.txt`, incluye `pyodbc`)



\## Configuracion de la base de datos (SQL Server)

1\. Abrir \*\*SQL Server Management Studio (SSMS)\*\* y conectarse al servidor.

2\. Abrir y ejecutar el script `backend/database\_sqlserver.sql` (con \*\*F5\*\*). Esto crea la base de datos `inventario\_db`, las tablas (`categorias` y `productos`) con sus llaves (`PRIMARY KEY IDENTITY`, `UNIQUE`, `FOREIGN KEY`, `CHECK`) y los datos de ejemplo.

3\. Si las tablas ya existen vacias y solo se desean cargar los datos de ejemplo, ejecutar `backend/seed\_sqlserver.sql`.



\### Variables de conexion

El archivo `backend/db.py` utiliza las siguientes variables de entorno (si no se definen, usa los valores por defecto):



| Variable | Descripcion | Valor por defecto |

| :--- | :--- | :--- |

| `DB\_SERVER` | Servidor o instancia de SQL Server | `localhost` |

| `DB\_NAME` | Nombre de la base de datos | `inventario\_db` |

| `DB\_DRIVER` | Controlador ODBC instalado | `ODBC Driver 17 for SQL Server` |

| `DB\_USER` | Usuario de SQL Server (si no usa autenticacion de Windows) | \*(opcional)\* |

| `DB\_PASSWORD` | Contraseña de SQL Server | \*(opcional)\* |



\## Como ejecutarlo

Instalar las dependencias:

```bash

pip install -r requirements.txt

