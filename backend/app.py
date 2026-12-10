import os
import sqlite3

from flask import Flask, g, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException

from db import conectar, crear_tablas
from validaciones import validar_categoria, validar_producto

CARPETA = os.path.dirname(os.path.abspath(__file__))
CARPETA_FRONT = os.path.join(CARPETA, "..", "frontend")


def crear_app(ruta_bd=None):
    app = Flask(__name__, static_folder=None)
    app.config["RUTA_BD"] = ruta_bd or os.path.join(CARPETA, "inventario.db")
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
        filas = obtener_bd().execute(
            """SELECT c.id, c.nombre, c.descripcion,
                      COUNT(p.id) AS total_productos
               FROM categorias c
               LEFT JOIN productos p ON p.categoria_id = c.id
               GROUP BY c.id ORDER BY c.nombre"""
        ).fetchall()
        return jsonify([dict(f) for f in filas]), 200

    @app.get("/api/categorias/<int:id>")
    def ver_categoria(id):
        fila = obtener_bd().execute(
            "SELECT * FROM categorias WHERE id = ?", (id,)
        ).fetchone()
        if fila is None:
            return error("La categoria no existe", 404)
        return jsonify(dict(fila)), 200

    @app.post("/api/categorias")
    def crear_categoria():
        datos = request.get_json(silent=True)
        errores = validar_categoria(datos)
        if errores:
            return jsonify({"error": "Datos invalidos", "detalles": errores}), 400

        bd = obtener_bd()
        try:
            cursor = bd.execute(
                "INSERT INTO categorias (nombre, descripcion) VALUES (?, ?)",
                (datos["nombre"].strip(), datos.get("descripcion", "").strip()),
            )
            bd.commit()
        except sqlite3.IntegrityError:
            return error("Ya existe una categoria con ese nombre", 400)

        fila = bd.execute(
            "SELECT * FROM categorias WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return jsonify(dict(fila)), 201

    @app.put("/api/categorias/<int:id>")
    def actualizar_categoria(id):
        bd = obtener_bd()
        if bd.execute("SELECT id FROM categorias WHERE id = ?", (id,)).fetchone() is None:
            return error("La categoria no existe", 404)

        datos = request.get_json(silent=True)
        errores = validar_categoria(datos)
        if errores:
            return jsonify({"error": "Datos invalidos", "detalles": errores}), 400

        try:
            bd.execute(
                "UPDATE categorias SET nombre = ?, descripcion = ? WHERE id = ?",
                (datos["nombre"].strip(), datos.get("descripcion", "").strip(), id),
            )
            bd.commit()
        except sqlite3.IntegrityError:
            return error("Ya existe una categoria con ese nombre", 400)

        fila = bd.execute("SELECT * FROM categorias WHERE id = ?", (id,)).fetchone()
        return jsonify(dict(fila)), 200

    @app.delete("/api/categorias/<int:id>")
    def eliminar_categoria(id):
        bd = obtener_bd()
        if bd.execute("SELECT id FROM categorias WHERE id = ?", (id,)).fetchone() is None:
            return error("La categoria no existe", 404)

        usados = bd.execute(
            "SELECT COUNT(*) FROM productos WHERE categoria_id = ?", (id,)
        ).fetchone()[0]
        if usados > 0:
            return error("No se puede eliminar: la categoria tiene productos", 400)

        bd.execute("DELETE FROM categorias WHERE id = ?", (id,))
        bd.commit()
        return jsonify({"mensaje": "Categoria eliminada"}), 200

    # ---------- productos ----------
    consulta_producto = """SELECT p.*, c.nombre AS categoria
                           FROM productos p
                           JOIN categorias c ON c.id = p.categoria_id"""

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

        filas = obtener_bd().execute(sql, parametros).fetchall()
        return jsonify([dict(f) for f in filas]), 200

    @app.get("/api/productos/<int:id>")
    def ver_producto(id):
        fila = obtener_bd().execute(
            consulta_producto + " WHERE p.id = ?", (id,)
        ).fetchone()
        if fila is None:
            return error("El producto no existe", 404)
        return jsonify(dict(fila)), 200

    @app.post("/api/productos")
    def crear_producto():
        datos = request.get_json(silent=True)
        errores = validar_producto(datos)
        if errores:
            return jsonify({"error": "Datos invalidos", "detalles": errores}), 400

        bd = obtener_bd()
        if bd.execute(
            "SELECT id FROM categorias WHERE id = ?", (datos["categoria_id"],)
        ).fetchone() is None:
            return error("La categoria indicada no existe", 400)

        try:
            cursor = bd.execute(
                """INSERT INTO productos
                   (nombre, sku, precio, stock, descripcion, categoria_id)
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
            bd.commit()
        except sqlite3.IntegrityError:
            return error("Ya existe un producto con ese SKU", 400)

        fila = bd.execute(
            consulta_producto + " WHERE p.id = ?", (cursor.lastrowid,)
        ).fetchone()
        return jsonify(dict(fila)), 201

    @app.put("/api/productos/<int:id>")
    def actualizar_producto(id):
        bd = obtener_bd()
        if bd.execute("SELECT id FROM productos WHERE id = ?", (id,)).fetchone() is None:
            return error("El producto no existe", 404)

        datos = request.get_json(silent=True)
        errores = validar_producto(datos)
        if errores:
            return jsonify({"error": "Datos invalidos", "detalles": errores}), 400

        if bd.execute(
            "SELECT id FROM categorias WHERE id = ?", (datos["categoria_id"],)
        ).fetchone() is None:
            return error("La categoria indicada no existe", 400)

        try:
            bd.execute(
                """UPDATE productos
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
        except sqlite3.IntegrityError:
            return error("Ya existe un producto con ese SKU", 400)

        fila = bd.execute(consulta_producto + " WHERE p.id = ?", (id,)).fetchone()
        return jsonify(dict(fila)), 200

    @app.delete("/api/productos/<int:id>")
    def eliminar_producto(id):
        bd = obtener_bd()
        if bd.execute("SELECT id FROM productos WHERE id = ?", (id,)).fetchone() is None:
            return error("El producto no existe", 404)
        bd.execute("DELETE FROM productos WHERE id = ?", (id,))
        bd.commit()
        return jsonify({"mensaje": "Producto eliminado"}), 200

    @app.post("/api/productos/<int:id>/vender")
    def vender_producto(id):
        bd = obtener_bd()
        fila = bd.execute("SELECT stock FROM productos WHERE id = ?", (id,)).fetchone()
        if fila is None:
            return error("El producto no existe", 404)

        datos = request.get_json(silent=True) or {}
        cantidad = datos.get("cantidad")
        if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad <= 0:
            return error("La cantidad debe ser un entero mayor que cero", 400)
        if cantidad > fila["stock"]:
            return error("No hay stock suficiente", 400)

        bd.execute(
            "UPDATE productos SET stock = stock - ? WHERE id = ?", (cantidad, id)
        )
        bd.commit()
        actualizado = bd.execute(consulta_producto + " WHERE p.id = ?", (id,)).fetchone()
        return jsonify(dict(actualizado)), 200

    # ---------- resumen para el inicio ----------
    @app.get("/api/resumen")
    def resumen():
        bd = obtener_bd()
        total_productos = bd.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
        total_categorias = bd.execute("SELECT COUNT(*) FROM categorias").fetchone()[0]
        valor = bd.execute("SELECT COALESCE(SUM(precio * stock), 0) FROM productos").fetchone()[0]
        bajos = bd.execute(
            consulta_producto + " WHERE p.stock <= 5 ORDER BY p.stock, p.nombre"
        ).fetchall()
        return jsonify(
            {
                "total_productos": total_productos,
                "total_categorias": total_categorias,
                "valor_inventario": valor,
                "stock_bajo": [dict(f) for f in bajos],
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
