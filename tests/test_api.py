import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app import crear_app  # noqa: E402


@pytest.fixture
def cliente(tmp_path):
    """Cliente de prueba con una base de datos vacia para cada prueba."""
    app = crear_app(str(tmp_path / "prueba.db"))
    app.config["TESTING"] = True
    return app.test_client()


def crear_categoria(cliente, nombre="Celulares"):
    return cliente.post("/api/categorias", json={"nombre": nombre}).get_json()


def datos_producto(categoria_id, **cambios):
    datos = {
        "nombre": "Mouse Logitech",
        "sku": "per-001",
        "precio": 58000,
        "stock": 10,
        "descripcion": "Mouse inalambrico",
        "categoria_id": categoria_id,
    }
    datos.update(cambios)
    return datos


# ---------------- categorias ----------------

def test_crear_categoria_devuelve_201(cliente):
    respuesta = cliente.post("/api/categorias", json={"nombre": "Perifericos"})
    assert respuesta.status_code == 201
    assert respuesta.get_json()["nombre"] == "Perifericos"


def test_crear_categoria_sin_nombre_devuelve_400(cliente):
    respuesta = cliente.post("/api/categorias", json={"nombre": "  "})
    assert respuesta.status_code == 400
    assert "detalles" in respuesta.get_json()


def test_categoria_repetida_devuelve_400(cliente):
    crear_categoria(cliente, "Papeleria")
    respuesta = cliente.post("/api/categorias", json={"nombre": "Papeleria"})
    assert respuesta.status_code == 400


def test_categoria_inexistente_devuelve_404(cliente):
    assert cliente.get("/api/categorias/999").status_code == 404


def test_no_se_elimina_categoria_con_productos(cliente):
    categoria = crear_categoria(cliente)
    cliente.post("/api/productos", json=datos_producto(categoria["id"]))
    respuesta = cliente.delete("/api/categorias/" + str(categoria["id"]))
    assert respuesta.status_code == 400


# ---------------- productos ----------------

def test_crear_producto_devuelve_201_y_sku_en_mayusculas(cliente):
    categoria = crear_categoria(cliente)
    respuesta = cliente.post("/api/productos", json=datos_producto(categoria["id"]))
    assert respuesta.status_code == 201
    producto = respuesta.get_json()
    assert producto["sku"] == "PER-001"
    assert producto["categoria"] == "Celulares"


def test_crear_producto_con_precio_negativo_devuelve_400(cliente):
    categoria = crear_categoria(cliente)
    respuesta = cliente.post(
        "/api/productos", json=datos_producto(categoria["id"], precio=-5)
    )
    assert respuesta.status_code == 400


def test_crear_producto_con_categoria_inexistente_devuelve_400(cliente):
    respuesta = cliente.post("/api/productos", json=datos_producto(77))
    assert respuesta.status_code == 400


def test_sku_repetido_devuelve_400(cliente):
    categoria = crear_categoria(cliente)
    cliente.post("/api/productos", json=datos_producto(categoria["id"]))
    respuesta = cliente.post("/api/productos", json=datos_producto(categoria["id"]))
    assert respuesta.status_code == 400


def test_listar_y_buscar_productos(cliente):
    categoria = crear_categoria(cliente)
    cliente.post("/api/productos", json=datos_producto(categoria["id"]))
    cliente.post(
        "/api/productos",
        json=datos_producto(categoria["id"], nombre="Teclado", sku="PER-002"),
    )
    todos = cliente.get("/api/productos").get_json()
    assert len(todos) == 2
    filtrados = cliente.get("/api/productos?q=teclado").get_json()
    assert len(filtrados) == 1
    assert filtrados[0]["nombre"] == "Teclado"


def test_actualizar_producto(cliente):
    categoria = crear_categoria(cliente)
    creado = cliente.post("/api/productos", json=datos_producto(categoria["id"])).get_json()
    cambios = datos_producto(categoria["id"], precio=60000, stock=3)
    respuesta = cliente.put("/api/productos/" + str(creado["id"]), json=cambios)
    assert respuesta.status_code == 200
    assert respuesta.get_json()["precio"] == 60000


def test_actualizar_producto_inexistente_devuelve_404(cliente):
    categoria = crear_categoria(cliente)
    respuesta = cliente.put("/api/productos/50", json=datos_producto(categoria["id"]))
    assert respuesta.status_code == 404


def test_eliminar_producto(cliente):
    categoria = crear_categoria(cliente)
    creado = cliente.post("/api/productos", json=datos_producto(categoria["id"])).get_json()
    assert cliente.delete("/api/productos/" + str(creado["id"])).status_code == 200
    assert cliente.get("/api/productos/" + str(creado["id"])).status_code == 404


# ---------------- ventas y resumen ----------------

def test_vender_descuenta_el_stock(cliente):
    categoria = crear_categoria(cliente)
    creado = cliente.post("/api/productos", json=datos_producto(categoria["id"])).get_json()
    respuesta = cliente.post(
        "/api/productos/" + str(creado["id"]) + "/vender", json={"cantidad": 4}
    )
    assert respuesta.status_code == 200
    assert respuesta.get_json()["stock"] == 6


def test_vender_mas_del_stock_devuelve_400(cliente):
    categoria = crear_categoria(cliente)
    creado = cliente.post(
        "/api/productos", json=datos_producto(categoria["id"], stock=2)
    ).get_json()
    respuesta = cliente.post(
        "/api/productos/" + str(creado["id"]) + "/vender", json={"cantidad": 5}
    )
    assert respuesta.status_code == 400


def test_resumen_calcula_el_valor_del_inventario(cliente):
    categoria = crear_categoria(cliente)
    cliente.post(
        "/api/productos", json=datos_producto(categoria["id"], precio=1000, stock=3)
    )
    resumen = cliente.get("/api/resumen").get_json()
    assert resumen["total_productos"] == 1
    assert resumen["valor_inventario"] == 3000
    assert len(resumen["stock_bajo"]) == 1


def test_ruta_desconocida_devuelve_404_en_json(cliente):
    respuesta = cliente.get("/api/algo-que-no-existe")
    assert respuesta.status_code == 404
    assert "error" in respuesta.get_json()
