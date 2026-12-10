def validar_categoria(datos):
    """Devuelve una lista con los errores que tenga la categoria."""
    errores = []
    if not isinstance(datos, dict):
        return ["El cuerpo de la peticion debe ser un JSON"]

    nombre = datos.get("nombre")
    if not isinstance(nombre, str) or not nombre.strip():
        errores.append("El nombre es obligatorio")
    elif len(nombre.strip()) > 50:
        errores.append("El nombre no puede tener mas de 50 caracteres")
    return errores


def validar_producto(datos):
    """Devuelve una lista con los errores que tenga el producto."""
    errores = []
    if not isinstance(datos, dict):
        return ["El cuerpo de la peticion debe ser un JSON"]

    nombre = datos.get("nombre")
    if not isinstance(nombre, str) or not nombre.strip():
        errores.append("El nombre es obligatorio")
    elif len(nombre.strip()) > 100:
        errores.append("El nombre no puede tener mas de 100 caracteres")

    sku = datos.get("sku")
    if not isinstance(sku, str) or not sku.strip():
        errores.append("El SKU es obligatorio")

    precio = datos.get("precio")
    if isinstance(precio, bool) or not isinstance(precio, (int, float)):
        errores.append("El precio debe ser un numero")
    elif precio < 0:
        errores.append("El precio no puede ser negativo")

    stock = datos.get("stock", 0)
    if isinstance(stock, bool) or not isinstance(stock, int):
        errores.append("El stock debe ser un numero entero")
    elif stock < 0:
        errores.append("El stock no puede ser negativo")

    categoria_id = datos.get("categoria_id")
    if isinstance(categoria_id, bool) or not isinstance(categoria_id, int):
        errores.append("Debe elegir una categoria")
    return errores
