import os
import sqlite3

CARPETA = os.path.dirname(os.path.abspath(__file__))


def conectar(ruta_bd):
    """Abre una conexion a SQLite con las llaves foraneas activas."""
    conexion = sqlite3.connect(ruta_bd)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas(ruta_bd, con_datos=False):
    """Crea las tablas y, si se pide, carga los datos de ejemplo."""
    conexion = conectar(ruta_bd)
    with open(os.path.join(CARPETA, "schema.sql"), encoding="utf-8") as f:
        conexion.executescript(f.read())
    if con_datos:
        hay = conexion.execute("SELECT COUNT(*) FROM categorias").fetchone()[0]
        if hay == 0:
            with open(os.path.join(CARPETA, "seed.sql"), encoding="utf-8") as f:
                conexion.executescript(f.read())
    conexion.commit()
    conexion.close()
