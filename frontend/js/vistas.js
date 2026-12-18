// Cada funcion dibuja una vista dentro del elemento #contenido

const contenido = document.getElementById("contenido");

function dinero(valor) {
  return "$ " + Number(valor).toLocaleString("es-CO");
}

// Evita que un texto escrito por el usuario se interprete como HTML
function limpiar(texto) {
  const div = document.createElement("div");
  div.textContent = texto === null || texto === undefined ? "" : texto;
  return div.innerHTML;
}

function etiquetaStock(stock) {
  if (stock === 0) return '<span class="badge text-bg-danger">Agotado</span>';
  if (stock <= 5) return '<span class="badge text-bg-warning">' + stock + " (bajo)</span>";
  return '<span class="badge text-bg-success">' + stock + "</span>";
}

function mostrarAviso(texto, esError) {
  const aviso = document.getElementById("aviso");
  aviso.textContent = texto;
  aviso.className = "aviso" + (esError ? " error" : "");
  setTimeout(() => aviso.classList.add("oculto"), 3000);
}

// ---------- 1. Inicio ----------
function tarjetaDato(numero, texto, color) {
  return (
    '<div class="col-12 col-md-4">' +
    '<div class="card shadow-sm border-0 border-start border-4 border-' + color + ' h-100">' +
    '<div class="card-body">' +
    '<div class="fs-3 fw-bold">' + numero + "</div>" +
    '<div class="text-muted">' + texto + "</div>" +
    "</div></div></div>"
  );
}

async function vistaInicio() {
  const datos = await api.resumen();

  let filas = "";
  datos.stock_bajo.forEach((p) => {
    filas +=
      "<tr><td>" + limpiar(p.nombre) + "</td><td>" + limpiar(p.categoria) +
      "</td><td>" + etiquetaStock(p.stock) +
      '</td><td class="text-end"><a class="btn btn-outline-primary btn-sm" href="#/productos/' +
      p.id + '">Ver</a></td></tr>';
  });
  if (filas === "") {
    filas =
      '<tr><td colspan="4" class="text-center text-muted py-4">No hay productos con poco stock</td></tr>';
  }

  contenido.innerHTML =
    '<h1 class="h3 mb-4">Panel de inventario</h1>' +
    '<div class="row g-3 mb-4">' +
    tarjetaDato(datos.total_productos, "Productos registrados", "primary") +
    tarjetaDato(datos.total_categorias, "Categorías", "success") +
    tarjetaDato(dinero(datos.valor_inventario), "Valor total del inventario", "warning") +
    "</div>" +
    '<div class="card shadow-sm">' +
    '<div class="card-header bg-white fw-semibold">Productos con stock bajo (5 o menos)</div>' +
    '<div class="table-responsive">' +
    '<table class="table table-hover align-middle mb-0">' +
    '<thead class="table-light"><tr><th>Producto</th><th>Categoría</th><th>Stock</th><th></th></tr></thead>' +
    "<tbody>" + filas + "</tbody></table></div></div>";
}

// ---------- 2. Listado de productos ----------
async function vistaProductos() {
  const categorias = await api.categorias();

  let opciones = '<option value="">Todas las categorías</option>';
  categorias.forEach((c) => {
    opciones += '<option value="' + c.id + '">' + limpiar(c.nombre) + "</option>";
  });

  contenido.innerHTML =
    '<div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-3">' +
    '<h1 class="h3 mb-0">Productos</h1>' +
    '<a class="btn btn-primary" href="#/productos/nuevo">+ Nuevo producto</a></div>' +
    '<div class="card shadow-sm"><div class="card-body">' +
    '<div class="row g-2 mb-3">' +
    '<div class="col-12 col-md-8">' +
    '<input id="buscar" type="text" class="form-control" placeholder="Buscar por nombre o SKU"></div>' +
    '<div class="col-12 col-md-4">' +
    '<select id="filtro-categoria" class="form-select">' + opciones + "</select></div>" +
    "</div>" +
    '<div id="tabla" class="table-responsive"></div>' +
    "</div></div>";

  async function cargar() {
    const texto = document.getElementById("buscar").value;
    const categoria = document.getElementById("filtro-categoria").value;
    const productos = await api.productos(texto, categoria);
    const tabla = document.getElementById("tabla");

    if (productos.length === 0) {
      tabla.innerHTML = '<div class="text-center text-muted py-4">No se encontraron productos</div>';
      return;
    }

    let filas = "";
    productos.forEach((p) => {
      filas +=
        "<tr>" +
        '<td class="d-none d-md-table-cell">' + limpiar(p.sku) + "</td>" +
        "<td>" + limpiar(p.nombre) +
        '<div class="small text-muted d-md-none">' + limpiar(p.sku) + " · " + limpiar(p.categoria) + "</div></td>" +
        '<td class="d-none d-md-table-cell">' + limpiar(p.categoria) + "</td>" +
        '<td class="text-end text-nowrap">' + dinero(p.precio) + "</td>" +
        "<td>" + etiquetaStock(p.stock) + "</td>" +
        '<td class="text-end text-nowrap">' +
        '<div class="d-flex flex-column flex-md-row gap-1 justify-content-end">' +
        '<a class="btn btn-sm btn-outline-primary" href="#/productos/' + p.id + '">Ver</a>' +
        '<a class="btn btn-sm btn-outline-secondary" href="#/productos/' + p.id + '/editar">Editar</a>' +
        '<button class="btn btn-sm btn-outline-danger" data-borrar="' + p.id + '">Eliminar</button>' +
        "</div></td></tr>";
    });

    tabla.innerHTML =
      '<table class="table table-hover align-middle mb-0">' +
      '<thead class="table-light"><tr>' +
      '<th class="d-none d-md-table-cell">SKU</th><th>Nombre</th>' +
      '<th class="d-none d-md-table-cell">Categoría</th>' +
      '<th class="text-end">Precio</th><th>Stock</th><th></th>' +
      "</tr></thead><tbody>" + filas + "</tbody></table>";

    document.querySelectorAll("[data-borrar]").forEach((boton) => {
      boton.addEventListener("click", async () => {
        if (!confirm("¿Seguro que desea eliminar este producto?")) return;
        try {
          await api.borrarProducto(boton.dataset.borrar);
          mostrarAviso("Producto eliminado");
          cargar();
        } catch (e) {
          mostrarAviso(e.message, true);
        }
      });
    });
  }

  document.getElementById("buscar").addEventListener("input", cargar);
  document.getElementById("filtro-categoria").addEventListener("change", cargar);
  cargar();
}

// ---------- 3. Formulario de crear / editar ----------
async function vistaFormulario(id) {
  const categorias = await api.categorias();
  let producto = { nombre: "", sku: "", precio: "", stock: 0, descripcion: "", categoria_id: "" };
  if (id) producto = await api.producto(id);

  let opciones = '<option value="">Seleccione una categoría</option>';
  categorias.forEach((c) => {
    const marcada = c.id === producto.categoria_id ? " selected" : "";
    opciones += '<option value="' + c.id + '"' + marcada + ">" + limpiar(c.nombre) + "</option>";
  });

  contenido.innerHTML =
    '<h1 class="h3 mb-3">' + (id ? "Editar producto" : "Nuevo producto") + "</h1>" +
    '<form id="formulario" class="card shadow-sm" novalidate><div class="card-body">' +
    '<div class="row g-3">' +
    '<div class="col-12 col-md-6" id="c-nombre">' +
    '<label for="nombre" class="form-label fw-semibold">Nombre</label>' +
    '<input id="nombre" type="text" class="form-control" value="' + limpiar(producto.nombre) + '"></div>' +
    '<div class="col-12 col-md-6" id="c-sku">' +
    '<label for="sku" class="form-label fw-semibold">SKU (código)</label>' +
    '<input id="sku" type="text" class="form-control" value="' + limpiar(producto.sku) + '"></div>' +
    '<div class="col-6" id="c-precio">' +
    '<label for="precio" class="form-label fw-semibold">Precio</label>' +
    '<div class="input-group"><span class="input-group-text">$</span>' +
    '<input id="precio" type="number" min="0" step="any" class="form-control" value="' + producto.precio + '"></div></div>' +
    '<div class="col-6" id="c-stock">' +
    '<label for="stock" class="form-label fw-semibold">Stock</label>' +
    '<input id="stock" type="number" min="0" step="1" class="form-control" value="' + producto.stock + '"></div>' +
    '<div class="col-12" id="c-categoria">' +
    '<label for="categoria" class="form-label fw-semibold">Categoría</label>' +
    '<select id="categoria" class="form-select">' + opciones + "</select></div>" +
    '<div class="col-12">' +
    '<label for="descripcion" class="form-label fw-semibold">Descripción</label>' +
    '<textarea id="descripcion" rows="3" class="form-control">' + limpiar(producto.descripcion) + "</textarea></div>" +
    "</div></div>" +
    '<div class="card-footer bg-white d-flex gap-2 justify-content-end">' +
    '<a class="btn btn-outline-secondary" href="#/productos">Cancelar</a>' +
    '<button class="btn btn-primary" type="submit">Guardar</button></div></form>';

  // Marca un campo con error usando las clases de validación de Bootstrap
  function marcarError(campo, texto) {
    const caja = document.getElementById("c-" + campo);
    caja.querySelector("input, select").classList.add("is-invalid");
    const p = document.createElement("div");
    p.className = "invalid-feedback d-block";
    p.textContent = texto;
    caja.appendChild(p);
  }

  document.getElementById("formulario").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    document.querySelectorAll(".invalid-feedback").forEach((e) => e.remove());
    document.querySelectorAll(".is-invalid").forEach((e) => e.classList.remove("is-invalid"));

    const nombre = document.getElementById("nombre").value.trim();
    const sku = document.getElementById("sku").value.trim();
    const precio = document.getElementById("precio").value;
    const stock = document.getElementById("stock").value;
    const categoria = document.getElementById("categoria").value;

    // Validacion en el navegador antes de enviar
    let hayError = false;
    if (nombre === "") { marcarError("nombre", "Escriba el nombre"); hayError = true; }
    if (sku === "") { marcarError("sku", "Escriba el SKU"); hayError = true; }
    if (precio === "" || Number(precio) < 0) {
      marcarError("precio", "Escriba un precio válido"); hayError = true;
    }
    if (stock === "" || Number(stock) < 0 || !Number.isInteger(Number(stock))) {
      marcarError("stock", "El stock debe ser un entero positivo"); hayError = true;
    }
    if (categoria === "") { marcarError("categoria", "Elija una categoría"); hayError = true; }
    if (hayError) return;

    const datos = {
      nombre: nombre,
      sku: sku,
      precio: Number(precio),
      stock: Number(stock),
      descripcion: document.getElementById("descripcion").value,
      categoria_id: Number(categoria),
    };

    try {
      if (id) {
        await api.editarProducto(id, datos);
        mostrarAviso("Producto actualizado");
      } else {
        await api.crearProducto(datos);
        mostrarAviso("Producto creado");
      }
      location.hash = "#/productos";
    } catch (e) {
      mostrarAviso(e.message, true);
      if (e.message.includes("SKU")) marcarError("sku", e.message);
    }
  });
}

// ---------- 4. Detalle de un producto ----------
async function vistaDetalle(id) {
  const p = await api.producto(id);

  // Una fila de la lista de datos del producto
  function fila(etiqueta, valor) {
    return (
      '<li class="list-group-item d-flex justify-content-between align-items-start gap-3">' +
      '<span class="text-muted">' + etiqueta + '</span><span class="text-end">' + valor + "</span></li>"
    );
  }

  const agotado = p.stock === 0;

  contenido.innerHTML =
    '<div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-3">' +
    '<h1 class="h3 mb-0">' + limpiar(p.nombre) + "</h1>" +
    '<div class="d-flex gap-2">' +
    '<a class="btn btn-outline-secondary" href="#/productos">Volver</a>' +
    '<a class="btn btn-primary" href="#/productos/' + p.id + '/editar">Editar</a></div></div>' +
    '<div class="row g-3">' +
    '<div class="col-12 col-lg-7"><div class="card shadow-sm h-100">' +
    '<div class="card-header bg-white fw-semibold">Información</div>' +
    '<ul class="list-group list-group-flush">' +
    fila("SKU", limpiar(p.sku)) +
    fila("Categoría", limpiar(p.categoria)) +
    fila("Precio", dinero(p.precio)) +
    fila("Stock", etiquetaStock(p.stock)) +
    fila("Registrado", limpiar(p.creado)) +
    fila("Descripción", limpiar(p.descripcion) || '<span class="text-muted">Sin descripción</span>') +
    "</ul></div></div>" +
    '<div class="col-12 col-lg-5"><div class="card shadow-sm h-100">' +
    '<div class="card-header bg-white fw-semibold">Registrar venta</div>' +
    '<div class="card-body">' +
    '<p class="text-muted small">Al vender, el stock disponible se descuenta.</p>' +
    '<label for="cantidad" class="form-label fw-semibold">Cantidad</label>' +
    '<div class="input-group">' +
    '<input id="cantidad" type="number" min="1" value="1" class="form-control"' + (agotado ? " disabled" : "") + ">" +
    '<button id="btn-vender" class="btn btn-success"' + (agotado ? " disabled" : "") + ">Vender</button></div>" +
    (agotado ? '<div class="form-text text-danger">Producto agotado: no se puede vender.</div>' : "") +
    "</div></div></div></div>";

  document.getElementById("btn-vender").addEventListener("click", async () => {
    const cantidad = Number(document.getElementById("cantidad").value);
    try {
      await api.vender(id, cantidad);
      mostrarAviso("Venta registrada");
      vistaDetalle(id);
    } catch (e) {
      mostrarAviso(e.message, true);
    }
  });
}

// ---------- 5. Categorias ----------
async function vistaCategorias() {
  const categorias = await api.categorias();

  let filas = "";
  categorias.forEach((c) => {
    filas +=
      "<tr><td>" + limpiar(c.nombre) + "</td><td>" + limpiar(c.descripcion) +
      "</td><td>" + c.total_productos + '</td><td class="acciones">' +
      '<button class="boton pequeno gris" data-editar="' + c.id + '">Editar</button> ' +
      '<button class="boton pequeno rojo" data-borrar="' + c.id + '">Eliminar</button></td></tr>';
  });

  contenido.innerHTML =
    "<h1>Categorías</h1>" +
    '<div class="tarjeta"><h2 id="titulo-form">Nueva categoría</h2>' +
    '<form id="form-cat" novalidate><div class="fila-doble">' +
    '<div class="campo" id="c-nombre"><label for="nombre">Nombre</label>' +
    '<input id="nombre" type="text"></div>' +
    '<div class="campo"><label for="descripcion">Descripción</label>' +
    '<input id="descripcion" type="text"></div></div>' +
    '<button class="boton" type="submit">Guardar</button> ' +
    '<button id="cancelar" class="boton gris oculto" type="button">Cancelar edición</button>' +
    "</form></div>" +
    '<div class="tarjeta"><div class="tabla-scroll"><table><thead><tr><th>Nombre</th>' +
    "<th>Descripción</th><th>Productos</th><th></th></tr></thead><tbody>" +
    filas + "</tbody></table></div></div>";

  let editando = null;

  document.querySelectorAll("[data-editar]").forEach((boton) => {
    boton.addEventListener("click", () => {
      const c = categorias.find((x) => x.id === Number(boton.dataset.editar));
      editando = c.id;
      document.getElementById("nombre").value = c.nombre;
      document.getElementById("descripcion").value = c.descripcion;
      document.getElementById("titulo-form").textContent = "Editar categoría";
      document.getElementById("cancelar").classList.remove("oculto");
      window.scrollTo(0, 0);
    });
  });

  document.getElementById("cancelar").addEventListener("click", vistaCategorias);

  document.querySelectorAll("[data-borrar]").forEach((boton) => {
    boton.addEventListener("click", async () => {
      if (!confirm("¿Seguro que desea eliminar esta categoría?")) return;
      try {
        await api.borrarCategoria(boton.dataset.borrar);
        mostrarAviso("Categoría eliminada");
        vistaCategorias();
      } catch (e) {
        mostrarAviso(e.message, true);
      }
    });
  });

  document.getElementById("form-cat").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const nombre = document.getElementById("nombre").value.trim();
    const caja = document.getElementById("c-nombre");
    caja.classList.remove("con-error");
    caja.querySelectorAll(".mensaje-error").forEach((e) => e.remove());

    if (nombre === "") {
      caja.classList.add("con-error");
      caja.insertAdjacentHTML("beforeend", '<div class="mensaje-error">Escriba el nombre</div>');
      return;
    }

    const datos = { nombre: nombre, descripcion: document.getElementById("descripcion").value };
    try {
      if (editando) await api.editarCategoria(editando, datos);
      else await api.crearCategoria(datos);
      mostrarAviso("Categoría guardada");
      vistaCategorias();
    } catch (e) {
      mostrarAviso(e.message, true);
    }
  });
}