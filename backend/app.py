import os
import pyodbc

from flask import Flask, g, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException

from db import conectar, crear_tablas, fila_a_dict, filas_a_dicts
from validaciones import validar_categoria, validar_producto

CARPETA = os.path.dirname(os.path.abspath(__file__))
CARPETA_FRONT = os.path.join(CARPETA, "..", "frontend")


def es_error_duplicado(exc):
    texto = str(exc)
    return "2627" in texto or "2601" in texto or "UNIQUE" in texto.upper()


def normalizar_producto(datos):
    if not datos:
        return datos
    item = dict(datos)
    if "precio" in item and item["precio"] is not None:
        item["precio"] = float(item["precio"])
    return item


def crear_app(ruta_bd=None):
    app = Flask(__name__, static_folder=None)
    bd_config = os.getenv("SQLSERVER_BD", "inventario_db")
    if ruta_bd and str(ruta_bd).lower().endswith(".db"):
        ruta_bd = bd_config
    app.config["RUTA_BD"] = ruta_bd or bd_config
    crear_tablas(app.config["RUTA_BD"], con_datos=ruta_bd is None)
    # ---------- conexion a la base de datos ----------
    def obtener_bd():
        if "bd" not in g:
            g.bd = conectar(app.config["RUTA_BD"])
        return g.bd

    @app.teardown_appcontext
    def cerrar_bd(error):
        bd = g.pop("bd", None)
        if bd is not None:
            try:
                if error is not None:
                    bd.rollback()
            finally:
                bd.close()

    def error(mensaje, codigo):
        return jsonify({"error": mensaje}), codigo

    # ---------- manejo de errores ----------
    @app.errorhandler(404)
    def no_encontrado(e):
        return error("Ruta no encontrada", 404)

    @app.errorhandler(405)
    def metodo_no_permitido(e):
        return error("Metodo no permitido", 405)

    @app.errorhandler(Exception)
    def error_interno(e):
        if isinstance(e, HTTPException):
            return error(e.description, e.code)
        app.logger.exception(e)
        return error("Error interno del servidor", 500)

    # ---------- categorias ----------
    @app.get("/api/categorias")
    def listar_categorias():
        cur = obtener_bd().cursor()
        cur.execute(
            """SELECT c.id, c.nombre, c.descripcion,
                      COUNT(p.id) AS total_productos
               FROM dbo.categorias c
               LEFT JOIN dbo.productos p ON p.categoria_id = c.id
               GROUP BY c.id, c.nombre, c.descripcion
               ORDER BY c.nombre"""
        )
        filas = filas_a_dicts(cur, cur.fetchall())
        return jsonify(filas), 200

    @app.get("/api/categorias/<int:id>")
    def ver_categoria(id):
        cur = obtener_bd().cursor()
        cur.execute("SELECT * FROM dbo.categorias WHERE id = ?", (id,))
        fila = fila_a_dict(cur, cur.fetchone())
        if fila is None:
            return error("La categoria no existe", 404)
        return jsonify(fila), 200

    @app.post("/api/categorias")
    def crear_categoria():
        datos = request.get_json(silent=True)
        errores = validar_categoria(datos)
        if errores:
            return jsonify({"error": "Datos invalidos", "detalles": errores}), 400

        bd = obtener_bd()
        cur = bd.cursor()
        try:
            cur.execute(
                """INSERT INTO dbo.categorias (nombre, descripcion)
                   OUTPUT INSERTED.id
                   VALUES (?, ?)""",
                (datos["nombre"].strip(), datos.get("descripcion", "").strip()),
            )
            nuevo_id = cur.fetchone()[0]
            bd.commit()
        except pyodbc.IntegrityError as exc:
            bd.rollback()
            if es_error_duplicado(exc):
                return error("Ya existe una categoria con ese nombre", 400)
            return error("Error de integridad en categorias", 400)

        cur.execute("SELECT * FROM dbo.categorias WHERE id = ?", (nuevo_id,))
        fila = fila_a_dict(cur, cur.fetchone())
        return jsonify(fila), 201

    @app.put("/api/categorias/<int:id>")
    def actualizar_categoria(id):
        bd = obtener_bd()
        cur = bd.cursor()
        cur.execute("SELECT id FROM dbo.categorias WHERE id = ?", (id,))
        if cur.fetchone() is None:
            return error("La categoria no existe", 404)

        datos = request.get_json(silent=True)
        errores = validar_categoria(datos)
        if errores:
            return jsonify({"error": "Datos invalidos", "detalles": errores}), 400

        try:
            cur.execute(
                "UPDATE dbo.categorias SET nombre = ?, descripcion = ? WHERE id = ?",
                (datos["nombre"].strip(), datos.get("descripcion", "").strip(), id),
            )
            bd.commit()
        except pyodbc.IntegrityError as exc:
            bd.rollback()
            if es_error_duplicado(exc):
                return error("Ya existe una categoria con ese nombre", 400)
            return error("Error de integridad en categorias", 400)

        cur.execute("SELECT * FROM dbo.categorias WHERE id = ?", (id,))
        fila = fila_a_dict(cur, cur.fetchone())
        return jsonify(fila), 200

    @app.delete("/api/categorias/<int:id>")
    def eliminar_categoria(id):
        bd = obtener_bd()
        cur = bd.cursor()
        cur.execute("SELECT id FROM dbo.categorias WHERE id = ?", (id,))
        if cur.fetchone() is None:
            return error("La categoria no existe", 404)

        cur.execute("SELECT COUNT(*) FROM dbo.productos WHERE categoria_id = ?", (id,))
        usados = cur.fetchone()[0]
        if usados > 0:
            return error("No se puede eliminar: la categoria tiene productos", 400)

        cur.execute("DELETE FROM dbo.categorias WHERE id = ?", (id,))
        bd.commit()
        return jsonify({"mensaje": "Categoria eliminada"}), 200

    # ---------- productos ----------
    consulta_producto = """SELECT p.*, c.nombre AS categoria
                           FROM dbo.productos p
                           JOIN dbo.categorias c ON c.id = p.categoria_id"""

    @app.get("/api/productos")
    def listar_productos():
        texto = request.args.get("q", "").strip()
        categoria = request.args.get("categoria_id", "").strip()

        sql = consulta_producto + " WHERE 1 = 1"
        parametros = []
        if texto:
            sql += " AND (p.nombre LIKE ? OR p.sku LIKE ?)"
            parametros += ["%" + texto + "%", "%" + texto + "%"]
        if categoria:
            if not categoria.isdigit():
                return error("categoria_id debe ser un numero", 400)
            sql += " AND p.categoria_id = ?"
            parametros.append(int(categoria))
        sql += " ORDER BY p.nombre"

        cur = obtener_bd().cursor()
        cur.execute(sql, parametros)
        filas = [normalizar_producto(f) for f in filas_a_dicts(cur, cur.fetchall())]
        return jsonify(filas), 200

    @app.get("/api/productos/<int:id>")
    def ver_producto(id):
        cur = obtener_bd().cursor()
        cur.execute(consulta_producto + " WHERE p.id = ?", (id,))
        fila = fila_a_dict(cur, cur.fetchone())
        if fila is None:
            return error("El producto no existe", 404)
        return jsonify(normalizar_producto(fila)), 200

    @app.post("/api/productos")
    def crear_producto():
        datos = request.get_json(silent=True)
        errores = validar_producto(datos)
        if errores:
            return jsonify({"error": "Datos invalidos", "detalles": errores}), 400

        bd = obtener_bd()
        cur = bd.cursor()
        cur.execute("SELECT id FROM dbo.categorias WHERE id = ?", (datos["categoria_id"],))
        if cur.fetchone() is None:
            return error("La categoria indicada no existe", 400)

        try:
            cur.execute(
                """INSERT INTO dbo.productos
                   (nombre, sku, precio, stock, descripcion, categoria_id)
                   OUTPUT INSERTED.id
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    datos["nombre"].strip(),
                    datos["sku"].strip().upper(),
                    datos["precio"],
                    datos.get("stock", 0),
                    datos.get("descripcion", "").strip(),
                    datos["categoria_id"],
                ),
            )
            nuevo_id = cur.fetchone()[0]
            bd.commit()
        except pyodbc.IntegrityError as exc:
            bd.rollback()
            if es_error_duplicado(exc):
                return error("Ya existe un producto con ese SKU", 400)
            return error("Error de integridad en productos", 400)

        cur.execute(consulta_producto + " WHERE p.id = ?", (nuevo_id,))
        fila = fila_a_dict(cur, cur.fetchone())
        return jsonify(normalizar_producto(fila)), 201

    @app.put("/api/productos/<int:id>")
    def actualizar_producto(id):
        bd = obtener_bd()
        cur = bd.cursor()
        cur.execute("SELECT id FROM dbo.productos WHERE id = ?", (id,))
        if cur.fetchone() is None:
            return error("El producto no existe", 404)

        datos = request.get_json(silent=True)
        errores = validar_producto(datos)
        if errores:
            return jsonify({"error": "Datos invalidos", "detalles": errores}), 400

        cur.execute("SELECT id FROM dbo.categorias WHERE id = ?", (datos["categoria_id"],))
        if cur.fetchone() is None:
            return error("La categoria indicada no existe", 400)

        try:
            cur.execute(
                """UPDATE dbo.productos
                   SET nombre = ?, sku = ?, precio = ?, stock = ?,
                       descripcion = ?, categoria_id = ?
                   WHERE id = ?""",
                (
                    datos["nombre"].strip(),
                    datos["sku"].strip().upper(),
                    datos["precio"],
                    datos.get("stock", 0),
                    datos.get("descripcion", "").strip(),
                    datos["categoria_id"],
                    id,
                ),
            )
            bd.commit()
        except pyodbc.IntegrityError as exc:
            bd.rollback()
            if es_error_duplicado(exc):
                return error("Ya existe un producto con ese SKU", 400)
            return error("Error de integridad en productos", 400)

        cur.execute(consulta_producto + " WHERE p.id = ?", (id,))
        fila = fila_a_dict(cur, cur.fetchone())
        return jsonify(normalizar_producto(fila)), 200

    @app.delete("/api/productos/<int:id>")
    def eliminar_producto(id):
        bd = obtener_bd()
        cur = bd.cursor()
        cur.execute("SELECT id FROM dbo.productos WHERE id = ?", (id,))
        if cur.fetchone() is None:
            return error("El producto no existe", 404)
        cur.execute("DELETE FROM dbo.productos WHERE id = ?", (id,))
        bd.commit()
        return jsonify({"mensaje": "Producto eliminado"}), 200

    @app.post("/api/productos/<int:id>/vender")
    def vender_producto(id):
        bd = obtener_bd()
        cur = bd.cursor()
        cur.execute("SELECT stock FROM dbo.productos WHERE id = ?", (id,))
        fila = cur.fetchone()
        if fila is None:
            return error("El producto no existe", 404)

        datos = request.get_json(silent=True) or {}
        cantidad = datos.get("cantidad")
        if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad <= 0:
            return error("La cantidad debe ser un entero mayor que cero", 400)
        if cantidad > fila[0]:
            return error("No hay stock suficiente", 400)

        cur.execute(
            "UPDATE dbo.productos SET stock = stock - ? WHERE id = ?", (cantidad, id)
        )
        bd.commit()
        cur.execute(consulta_producto + " WHERE p.id = ?", (id,))
        actualizado = fila_a_dict(cur, cur.fetchone())
        return jsonify(normalizar_producto(actualizado)), 200

    # ---------- resumen para el inicio ----------
    @app.get("/api/resumen")
    def resumen():
        cur = obtener_bd().cursor()
        cur.execute("SELECT COUNT(*) FROM dbo.productos")
        total_productos = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM dbo.categorias")
        total_categorias = cur.fetchone()[0]
        cur.execute("SELECT COALESCE(SUM(precio * stock), 0) FROM dbo.productos")
        valor = float(cur.fetchone()[0])
        cur.execute(
            consulta_producto + " WHERE p.stock <= 5 ORDER BY p.stock, p.nombre"
        )
        bajos = [normalizar_producto(f) for f in filas_a_dicts(cur, cur.fetchall())]
        return jsonify(
            {
                "total_productos": total_productos,
                "total_categorias": total_categorias,
                "valor_inventario": valor,
                "stock_bajo": bajos,
            }
        ), 200

    # ---------- archivos del frontend ----------
    @app.get("/")
    def inicio():
        return send_from_directory(CARPETA_FRONT, "index.html")

    @app.get("/<path:ruta>")
    def archivos(ruta):
        if ruta.startswith("api/"):
            return error("Ruta no encontrada", 404)
        return send_from_directory(CARPETA_FRONT, ruta)

    return app


if __name__ == "__main__":
    crear_app().run(host="127.0.0.1", port=5000, debug=True)