// Enrutador sencillo basado en el hash de la URL (#/productos, etc.)

async function navegar() {
  const ruta = location.hash.replace("#", "") || "/";
  const partes = ruta.split("/").filter((x) => x !== "");

  let activo = "inicio";
  try {
    if (partes.length === 0) {
      await vistaInicio();
    } else if (partes[0] === "categorias") {
      activo = "categorias";
      await vistaCategorias();
    } else if (partes[0] === "productos" && partes.length === 1) {
      activo = "productos";
      await vistaProductos();
    } else if (partes[0] === "productos" && partes[1] === "nuevo") {
      activo = "nuevo";
      await vistaFormulario(null);
    } else if (partes[0] === "productos" && partes[2] === "editar") {
      activo = "productos";
      await vistaFormulario(partes[1]);
    } else if (partes[0] === "productos" && partes.length === 2) {
      activo = "productos";
      await vistaDetalle(partes[1]);
    } else {
      contenido.innerHTML = '<div class="tarjeta vacio">Página no encontrada</div>';
    }
  } catch (e) {
    contenido.innerHTML = '<div class="tarjeta vacio">' + limpiar(e.message) + "</div>";
  }

  document.querySelectorAll(".menu a").forEach((a) => {
    a.classList.toggle("activo", a.dataset.ruta === activo && !a.classList.contains("destacado"));
  });
  document.getElementById("menu").classList.remove("abierto");
}

document.getElementById("btn-menu").addEventListener("click", () => {
  document.getElementById("menu").classList.toggle("abierto");
});

window.addEventListener("hashchange", navegar);
navegar();
