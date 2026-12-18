// Funciones que se comunican con el backend (API REST)

async function peticion(url, metodo, cuerpo) {
  const opciones = { method: metodo || "GET", headers: {} };
  if (cuerpo !== undefined) {
    opciones.headers["Content-Type"] = "application/json";
    opciones.body = JSON.stringify(cuerpo);
  }

  const respuesta = await fetch(url, opciones);
  const datos = await respuesta.json();

  if (!respuesta.ok) {
    const error = new Error(datos.error || "Ocurrio un error");
    error.detalles = datos.detalles || [];
    error.codigo = respuesta.status;
    throw error;
  }
  return datos;
}

const api = {
  resumen: () => peticion("/api/resumen"),

  categorias: () => peticion("/api/categorias"),
  crearCategoria: (datos) => peticion("/api/categorias", "POST", datos),
  editarCategoria: (id, datos) => peticion("/api/categorias/" + id, "PUT", datos),
  borrarCategoria: (id) => peticion("/api/categorias/" + id, "DELETE"),

  productos: (texto, categoria) => {
    const params = new URLSearchParams();
    if (texto) params.append("q", texto);
    if (categoria) params.append("categoria_id", categoria);
    return peticion("/api/productos?" + params.toString());
  },
  producto: (id) => peticion("/api/productos/" + id),
  crearProducto: (datos) => peticion("/api/productos", "POST", datos),
  editarProducto: (id, datos) => peticion("/api/productos/" + id, "PUT", datos),
  borrarProducto: (id) => peticion("/api/productos/" + id, "DELETE"),
  vender: (id, cantidad) =>
    peticion("/api/productos/" + id + "/vender", "POST", { cantidad: cantidad }),
};
