import os
import pyodbc

CARPETA = os.path.dirname(os.path.abspath(__file__))


def construir_cadena_conexion(base_datos=None):
    servidor = os.getenv("SQLSERVER_SERVIDOR", "localhost")
    bd = base_datos or os.getenv("SQLSERVER_BD", "inventario_db")
    driver = os.getenv("SQLSERVER_DRIVER", "ODBC Driver 18 for SQL Server")
    usuario = os.getenv("SQLSERVER_USUARIO", "")
    contrasena = os.getenv("SQLSERVER_CONTRASENA", "")
    trust_cert = os.getenv("SQLSERVER_TRUST_CERT", "yes")

    partes = [
        f"DRIVER={{{driver}}}",
        f"SERVER={servidor}",
        f"DATABASE={bd}",
        f"TrustServerCertificate={trust_cert}",
    ]

    if usuario:
        partes.append(f"UID={usuario}")
        partes.append(f"PWD={contrasena}")
    else:
        partes.append("Trusted_Connection=yes")

    return ";".join(partes)


def conectar(ruta_o_bd=None):
    return pyodbc.connect(construir_cadena_conexion(ruta_o_bd), autocommit=False)


def fila_a_dict(cursor, fila):
    if fila is None:
        return None
    columnas = [desc[0] for desc in cursor.description]
    return dict(zip(columnas, fila))


def filas_a_dicts(cursor, filas):
    if not filas:
        return []
    columnas = [desc[0] for desc in cursor.description]
    return [dict(zip(columnas, fila)) for fila in filas]


def crear_tablas(ruta_o_bd=None, con_datos=False):
    conexion = conectar(ruta_o_bd)
    try:
        cursor = conexion.cursor()
        cursor.execute("SELECT COUNT(*) FROM dbo.categorias")
        total_categorias = cursor.fetchone()[0]

        if con_datos and total_categorias == 0:
            ruta_seed = os.path.join(CARPETA, "seed_sqlserver.sql")
            if os.path.exists(ruta_seed):
                with open(ruta_seed, encoding="utf-8") as f:
                    for lote in f.read().split("GO"):
                        lote_limpio = lote.strip()
                        if lote_limpio:
                            cursor.execute(lote_limpio)
                conexion.commit()
    finally:
        conexion.close()