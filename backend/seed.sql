-- Datos de ejemplo para probar el sistema

INSERT INTO categorias (nombre, descripcion) VALUES
    ('Celulares', 'Telefonos moviles y accesorios'),
    ('Computadores', 'Portatiles y equipos de escritorio'),
    ('Perifericos', 'Mouse, teclados y audifonos'),
    ('Papeleria', 'Articulos de oficina');

INSERT INTO productos (nombre, sku, precio, stock, descripcion, categoria_id) VALUES
    ('Celular Galaxy A15', 'CEL-001', 780000, 12, 'Pantalla de 6.5 pulgadas, 128 GB', 1),
    ('Celular Redmi 13C', 'CEL-002', 620000, 3, 'Pantalla de 6.74 pulgadas, 128 GB', 1),
    ('Cargador USB-C 20W', 'CEL-003', 45000, 40, 'Cargador de pared con cable', 1),
    ('Portatil Lenovo IdeaPad', 'COM-001', 2350000, 6, 'Ryzen 5, 8 GB de RAM, 512 GB SSD', 2),
    ('Portatil HP 15', 'COM-002', 2100000, 2, 'Core i5, 8 GB de RAM, 256 GB SSD', 2),
    ('Mouse inalambrico Logitech', 'PER-001', 58000, 25, 'Mouse optico con receptor USB', 3),
    ('Teclado mecanico Redragon', 'PER-002', 165000, 9, 'Teclado con luz LED', 3),
    ('Audifonos con microfono', 'PER-003', 72000, 0, 'Audifonos de diadema con cable', 3),
    ('Resma de papel carta', 'PAP-001', 18500, 60, 'Paquete de 500 hojas', 4),
    ('Marcadores x12', 'PAP-002', 24000, 15, 'Caja de 12 colores', 4);
