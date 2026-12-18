-- Export de inventario_db (localhost)
SET NOCOUNT ON;

-- Tabla: dbo.categorias
IF OBJECT_ID(N'dbo.categorias', N'U') IS NULL
BEGIN
CREATE TABLE [dbo].[categorias] (
    [id] INT NOT NULL,
    [nombre] NVARCHAR(120) NOT NULL,
    [descripcion] NVARCHAR(500) NOT NULL
);
END;
INSERT INTO [dbo].[categorias] ([id], [nombre], [descripcion]) VALUES (1, N'Celulares', N'Telefonos moviles y accesorios');
INSERT INTO [dbo].[categorias] ([id], [nombre], [descripcion]) VALUES (2, N'Computadores', N'Portatiles y equipos de escritorio');
INSERT INTO [dbo].[categorias] ([id], [nombre], [descripcion]) VALUES (3, N'Perifericos', N'Mouse, teclados y audifonos');
INSERT INTO [dbo].[categorias] ([id], [nombre], [descripcion]) VALUES (4, N'Papeleria', N'Articulos de oficina');
GO

-- Tabla: dbo.productos
IF OBJECT_ID(N'dbo.productos', N'U') IS NULL
BEGIN
CREATE TABLE [dbo].[productos] (
    [id] INT NOT NULL,
    [nombre] NVARCHAR(150) NOT NULL,
    [sku] NVARCHAR(60) NOT NULL,
    [precio] DECIMAL NOT NULL,
    [stock] INT NOT NULL,
    [descripcion] NVARCHAR(500) NOT NULL,
    [categoria_id] INT NOT NULL,
    [creado] DATETIME2 NOT NULL
);
END;
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (1, N'Celular Galaxy A15', N'CEL-001', N'780000.00', 40, N'Pantalla de 6.5 pulgadas, 128 GB', 1, N'2026-12-18 09:11:04');
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (2, N'Celular Redmi 13C', N'CEL-002', N'620000.00', 3, N'Pantalla de 6.74 pulgadas, 128 GB', 1, N'2026-12-18 09:11:04');
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (3, N'Cargador USB-C 20W', N'CEL-003', N'45000.00', 40, N'Cargador de pared con cable', 1, N'2026-12-18 09:11:04');
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (4, N'Portatil Lenovo IdeaPad', N'COM-001', N'2350000.00', 6, N'Ryzen 5, 8 GB de RAM, 512 GB SSD', 2, N'2026-12-18 09:11:04');
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (5, N'Portatil HP 15', N'COM-002', N'2100000.00', 2, N'Core i5, 8 GB de RAM, 256 GB SSD', 2, N'2026-12-18 09:11:04');
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (6, N'Mouse inalambrico Logitech', N'PER-001', N'58000.00', 25, N'Mouse optico con receptor USB', 3, N'2026-12-18 09:11:04');
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (7, N'Teclado mecanico Redragon', N'PER-002', N'165000.00', 9, N'Teclado con luz LED', 3, N'2026-12-18 09:11:04');
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (8, N'Audifonos con microfono', N'PER-003', N'72000.00', 0, N'Audifonos de diadema con cable', 3, N'2026-12-18 09:11:04');
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (9, N'Resma de papel carta', N'PAP-001', N'18500.00', 60, N'Paquete de 500 hojas', 4, N'2026-12-18 09:11:04');
INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES (10, N'Marcadores x12', N'PAP-002', N'24000.00', 15, N'Caja de 12 colores', 4, N'2026-12-18 09:11:04');
GO
