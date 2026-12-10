"""Ejecuta las mismas 11 peticiones de la coleccion de Postman contra el servidor
y muestra una tabla con el resultado. Se usa con el servidor encendido."""
import sys
import requests

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000"
estado = {}
resultados = []


def probar(nombre, metodo, ruta, esperado, cuerpo=None, revisar=None):
    r = requests.request(metodo, BASE + ruta, json=cuerpo)
    datos = r.json()
    ok = r.status_code == esperado and (revisar is None or revisar(datos))
    resultados.append((nombre, metodo, ruta, esperado, r.status_code, "PASO" if ok else "FALLO"))
    return datos


cat = probar("1. Crear categoria", "POST", "/api/categorias", 201,
             {"nombre": "Accesorios Postman", "descripcion": "Prueba"},
             lambda d: d["nombre"] == "Accesorios Postman")
cid = cat["id"]
prod = probar("2. Crear producto", "POST", "/api/productos", 201,
              {"nombre": "Cable HDMI 2m", "sku": "acc-100", "precio": 25000, "stock": 10,
               "descripcion": "Cable HDMI", "categoria_id": cid},
              lambda d: d["sku"] == "ACC-100")
pid = prod["id"]
probar("3. Listar productos", "GET", "/api/productos?q=HDMI", 200, None, lambda d: len(d) > 0)
probar("4. Ver un producto", "GET", "/api/productos/%d" % pid, 200, None,
       lambda d: all(k in d for k in ["id", "nombre", "sku", "precio", "stock", "categoria"]))
probar("5. Actualizar producto", "PUT", "/api/productos/%d" % pid, 200,
       {"nombre": "Cable HDMI 2m", "sku": "ACC-100", "precio": 28000, "stock": 8,
        "descripcion": "Cable HDMI", "categoria_id": cid},
       lambda d: d["precio"] == 28000)
probar("6. Registrar venta", "POST", "/api/productos/%d/vender" % pid, 200,
       {"cantidad": 3}, lambda d: d["stock"] == 5)
probar("7. Venta mayor al stock", "POST", "/api/productos/%d/vender" % pid, 400,
       {"cantidad": 999}, lambda d: "stock" in d["error"])
probar("8. Producto inexistente", "GET", "/api/productos/99999", 404, None, lambda d: "error" in d)
probar("9. Datos invalidos", "POST", "/api/productos", 400,
       {"nombre": "", "sku": "", "precio": -10, "categoria_id": cid},
       lambda d: len(d["detalles"]) > 0)
probar("10. Eliminar producto", "DELETE", "/api/productos/%d" % pid, 200, None,
       lambda d: "eliminado" in d["mensaje"])
probar("11. Eliminar categoria", "DELETE", "/api/categorias/%d" % cid, 200)

print("%-28s %-7s %-6s %-9s %s" % ("Peticion", "Metodo", "Esper.", "Obtenido", "Resultado"))
for n, m, ruta, e, o, res in resultados:
    print("%-28s %-7s %-6s %-9s %s" % (n, m, e, o, res))
print("Total: %d peticiones, %d correctas" % (len(resultados), sum(1 for x in resultados if x[5] == "PASO")))
