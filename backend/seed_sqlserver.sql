-- ============================================
-- Datos de ejemplo (Seed): inventario_db
-- Motor: SQL Server
-- ============================================

IF NOT EXISTS (SELECT 1 FROM [dbo].[categorias])
BEGIN
    INSERT INTO [dbo].[categorias] ([nombre], [descripcion]) VALUES
        (N'Celulares', N'Telefonos moviles y accesorios'),
        (N'Computadores', N'Portatiles y equipos de escritorio'),
        (N'Perifericos', N'Mouse, teclados y audifonos'),
        (N'Papeleria', N'Articulos de oficina');
END;
GO

IF NOT EXISTS (SELECT 1 FROM [dbo].[productos])
BEGIN
    INSERT INTO [dbo].[productos] ([nombre], [sku], [precio], [stock], [descripcion], [categoria_id]) VALUES
        (N'Celular Galaxy A15', N'CEL-001', 780000.00, 12, N'Pantalla de 6.5 pulgadas, 128 GB', 1),
        (N'Celular Redmi 13C', N'CEL-002', 620000.00, 3, N'Pantalla de 6.74 pulgadas, 128 GB', 1),
        (N'Cargador USB-C 20W', N'CEL-003', 45000.00, 40, N'Cargador de pared con cable', 1),
        (N'Portatil Lenovo IdeaPad', N'COM-001', 2350000.00, 6, N'Ryzen 5, 8 GB de RAM, 512 GB SSD', 2),
        (N'Portatil HP 15', N'COM-002', 2100000.00, 2, N'Core i5, 8 GB de RAM, 256 GB SSD', 2),
        (N'Mouse inalambrico Logitech', N'PER-001', 58000.00, 25, N'Mouse optico con receptor USB', 3),
        (N'Teclado mecanico Redragon', N'PER-002', 165000.00, 9, N'Teclado con luz LED', 3),
        (N'Audifonos con microfono', N'PER-003', 72000.00, 0, N'Audifonos de diadema con cable', 3),
        (N'Resma de papel carta', N'PAP-001', 18500.00, 60, N'Paquete de 500 hojas', 4),
        (N'Marcadores x12', N'PAP-002', 24000.00, 15, N'Caja de 12 colores', 4);
END;
GO