import os
import sys
import uuid

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app import crear_app  # noqa: E402


def sufijo():
    """Genera un sufijo corto unico para evitar colisiones con datos reales."""
    return uuid.uuid4().hex[:6].upper()


@pytest.fixture
def cliente(tmp_path):
    """Cliente de prueba que limpia los registros creados al finalizar cada test."""
    app = crear_app(str(tmp_path / "prueba.db"))
    app.config["TESTING"] = True
    test_client = app.test_client()

    creados = {"productos": [], "categorias": []}
    test_client._creados = creados

    yield test_client

    for prod_id in creados["productos"]:
        test_client.delete(f"/api/productos/{prod_id}")
    for cat_id in creados["categorias"]:
        test_client.delete(f"/api/categorias/{cat_id}")


def crear_categoria(cliente, nombre=None):
    nombre = nombre or f"TestCat-{sufijo()}"
    res = cliente.post("/api/categorias", json={"nombre": nombre})
    data = res.get_json()
    if res.status_code == 201 and data and "id" in data:
        cliente._creados["categorias"].append(data["id"])
    return data


def datos_producto(categoria_id, **cambios):
    tag = sufijo()
    datos = {
        "nombre": f"Producto Test {tag}",
        "sku": f"tst-{tag.lower()}",
        "precio": 58000,
        "stock": 10,
        "descripcion": "Producto creado por pytest",
        "categoria_id": categoria_id,
    }
    datos.update(cambios)
    return datos


def crear_producto(cliente, categoria_id, **cambios):
    res = cliente.post("/api/productos", json=datos_producto(categoria_id, **cambios))
    data = res.get_json()
    if res.status_code == 201 and data and "id" in data:
        cliente._creados["productos"].append(data["id"])
    return res


# ---------------- categorias ----------------

def test_crear_categoria_devuelve_201(cliente):
    nombre = f"Perifericos-{sufijo()}"
    respuesta = cliente.post("/api/categorias", json={"nombre": nombre})
    assert respuesta.status_code == 201
    data = respuesta.get_json()
    cliente._creados["categorias"].append(data["id"])
    assert data["nombre"] == nombre


def test_crear_categoria_sin_nombre_devuelve_400(cliente):
    respuesta = cliente.post("/api/categorias", json={"nombre": "  "})
    assert respuesta.status_code == 400
    assert "detalles" in respuesta.get_json()


def test_categoria_repetida_devuelve_400(cliente):
    nombre = f"Papeleria-{sufijo()}"
    crear_categoria(cliente, nombre)
    respuesta = cliente.post("/api/categorias", json={"nombre": nombre})
    assert respuesta.status_code == 400


def test_categoria_inexistente_devuelve_404(cliente):
    assert cliente.get("/api/categorias/999999").status_code == 404


def test_no_se_elimina_categoria_con_productos(cliente):
    categoria = crear_categoria(cliente)
    crear_producto(cliente, categoria["id"])
    respuesta = cliente.delete("/api/categorias/" + str(categoria["id"]))
    assert respuesta.status_code == 400


# ---------------- productos ----------------

def test_crear_producto_devuelve_201_y_sku_en_mayusculas(cliente):
    categoria = crear_categoria(cliente)
    tag = sufijo()
    respuesta = crear_producto(cliente, categoria["id"], sku=f"per-{tag.lower()}")
    assert respuesta.status_code == 201
    producto = respuesta.get_json()
    assert producto["sku"] == f"PER-{tag}"
    assert producto["categoria"] == categoria["nombre"]


def test_crear_producto_con_precio_negativo_devuelve_400(cliente):
    categoria = crear_categoria(cliente)
    respuesta = crear_producto(cliente, categoria["id"], precio=-5)
    assert respuesta.status_code == 400


def test_crear_producto_con_categoria_inexistente_devuelve_400(cliente):
    respuesta = cliente.post("/api/productos", json=datos_producto(999999))
    assert respuesta.status_code == 400


def test_sku_repetido_devuelve_400(cliente):
    categoria = crear_categoria(cliente)
    sku_unico = f"DUP-{sufijo()}"
    crear_producto(cliente, categoria["id"], sku=sku_unico)
    respuesta = crear_producto(cliente, categoria["id"], sku=sku_unico)
    assert respuesta.status_code == 400


def test_listar_y_buscar_productos(cliente):
    antes = len(cliente.get("/api/productos").get_json())
    categoria = crear_categoria(cliente)
    tag = sufijo()
    crear_producto(cliente, categoria["id"])
    crear_producto(cliente, categoria["id"], nombre=f"Teclado-{tag}", sku=f"TEC-{tag}")
    todos = cliente.get("/api/productos").get_json()
    assert len(todos) == antes + 2
    filtrados = cliente.get(f"/api/productos?q=Teclado-{tag}").get_json()
    assert len(filtrados) == 1
    assert filtrados[0]["nombre"] == f"Teclado-{tag}"


def test_actualizar_producto(cliente):
    categoria = crear_categoria(cliente)
    creado = crear_producto(cliente, categoria["id"]).get_json()
    cambios = datos_producto(categoria["id"], sku=creado["sku"], precio=60000, stock=3)
    respuesta = cliente.put("/api/productos/" + str(creado["id"]), json=cambios)
    assert respuesta.status_code == 200
    assert respuesta.get_json()["precio"] == 60000


def test_actualizar_producto_inexistente_devuelve_404(cliente):
    categoria = crear_categoria(cliente)
    respuesta = cliente.put("/api/productos/999999", json=datos_producto(categoria["id"]))
    assert respuesta.status_code == 404


def test_eliminar_producto(cliente):
    categoria = crear_categoria(cliente)
    creado = crear_producto(cliente, categoria["id"]).get_json()
    assert cliente.delete("/api/productos/" + str(creado["id"])).status_code == 200
    assert cliente.get("/api/productos/" + str(creado["id"])).status_code == 404
    cliente._creados["productos"].remove(creado["id"])


# ---------------- ventas y resumen ----------------

def test_vender_descuenta_el_stock(cliente):
    categoria = crear_categoria(cliente)
    creado = crear_producto(cliente, categoria["id"], stock=10).get_json()
    respuesta = cliente.post(
        "/api/productos/" + str(creado["id"]) + "/vender", json={"cantidad": 4}
    )
    assert respuesta.status_code == 200
    assert respuesta.get_json()["stock"] == 6


def test_vender_mas_del_stock_devuelve_400(cliente):
    categoria = crear_categoria(cliente)
    creado = crear_producto(cliente, categoria["id"], stock=2).get_json()
    respuesta = cliente.post(
        "/api/productos/" + str(creado["id"]) + "/vender", json={"cantidad": 5}
    )
    assert respuesta.status_code == 400


def test_resumen_calcula_el_valor_del_inventario(cliente):
    antes = cliente.get("/api/resumen").get_json()
    categoria = crear_categoria(cliente)
    crear_producto(cliente, categoria["id"], precio=1000, stock=3)
    resumen = cliente.get("/api/resumen").get_json()
    assert resumen["total_productos"] == antes["total_productos"] + 1
    assert resumen["valor_inventario"] == antes["valor_inventario"] + 3000
    assert len(resumen["stock_bajo"]) >= len(antes["stock_bajo"]) + 1


def test_ruta_desconocida_devuelve_404_en_json(cliente):
    respuesta = cliente.get("/api/algo-que-no-existe")
    assert respuesta.status_code == 404
    assert "error" in respuesta.get_json()