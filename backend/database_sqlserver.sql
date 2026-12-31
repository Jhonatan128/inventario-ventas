-- ============================================
-- Script de base de datos: inventario_db
-- Motor: SQL Server
-- ============================================

IF DB_ID(N'inventario_db') IS NULL
BEGIN
    CREATE DATABASE [inventario_db];
END;
GO

USE [inventario_db];
GO

SET NOCOUNT ON;
GO

-- ============================================
-- Tabla: dbo.categorias
-- ============================================
IF OBJECT_ID(N'dbo.categorias', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[categorias] (
        [id] INT IDENTITY(1,1) NOT NULL,
        [nombre] NVARCHAR(120) NOT NULL,
        [descripcion] NVARCHAR(500) NOT NULL DEFAULT N'',
        CONSTRAINT [PK_categorias] PRIMARY KEY CLUSTERED ([id]),
        CONSTRAINT [UQ_categorias_nombre] UNIQUE ([nombre])
    );
END;
GO

-- ============================================
-- Tabla: dbo.productos
-- ============================================
IF OBJECT_ID(N'dbo.productos', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[productos] (
        [id] INT IDENTITY(1,1) NOT NULL,
        [nombre] NVARCHAR(150) NOT NULL,
        [sku] NVARCHAR(60) NOT NULL,
        [precio] DECIMAL(12, 2) NOT NULL,
        [stock] INT NOT NULL DEFAULT 0,
        [descripcion] NVARCHAR(500) NOT NULL DEFAULT N'',
        [categoria_id] INT NOT NULL,
        [creado] DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
        CONSTRAINT [PK_productos] PRIMARY KEY CLUSTERED ([id]),
        CONSTRAINT [UQ_productos_sku] UNIQUE ([sku]),
        CONSTRAINT [CK_productos_precio] CHECK ([precio] >= 0),
        CONSTRAINT [CK_productos_stock] CHECK ([stock] >= 0),
        CONSTRAINT [FK_productos_categorias] FOREIGN KEY ([categoria_id])
            REFERENCES [dbo].[categorias]([id])
    );
END;
GO

-- ============================================
-- Datos de ejemplo: dbo.categorias
-- ============================================
IF NOT EXISTS (SELECT 1 FROM [dbo].[categorias])
BEGIN
    SET IDENTITY_INSERT [dbo].[categorias] ON;

    INSERT INTO [dbo].[categorias] ([id], [nombre], [descripcion]) VALUES
        (1, N'Celulares', N'Telefonos moviles y accesorios'),
        (2, N'Computadores', N'Portatiles y equipos de escritorio'),
        (3, N'Perifericos', N'Mouse, teclados y audifonos'),
        (4, N'Papeleria', N'Articulos de oficina');

    SET IDENTITY_INSERT [dbo].[categorias] OFF;
END;
GO

-- ============================================
-- Datos de ejemplo: dbo.productos
-- ============================================
IF NOT EXISTS (SELECT 1 FROM [dbo].[productos])
BEGIN
    SET IDENTITY_INSERT [dbo].[productos] ON;

    INSERT INTO [dbo].[productos] ([id], [nombre], [sku], [precio], [stock], [descripcion], [categoria_id], [creado]) VALUES
        (1, N'Celular Galaxy A15', N'CEL-001', 780000.00, 40, N'Pantalla de 6.5 pulgadas, 128 GB', 1, '2026-12-18 09:11:04'),
        (2, N'Celular Redmi 13C', N'CEL-002', 620000.00, 3, N'Pantalla de 6.74 pulgadas, 128 GB', 1, '2026-12-18 09:11:04'),
        (3, N'Cargador USB-C 20W', N'CEL-003', 45000.00, 40, N'Cargador de pared con cable', 1, '2026-12-18 09:11:04'),
        (4, N'Portatil Lenovo IdeaPad', N'COM-001', 2350000.00, 6, N'Ryzen 5, 8 GB de RAM, 512 GB SSD', 2, '2026-12-18 09:11:04'),
        (5, N'Portatil HP 15', N'COM-002', 2100000.00, 2, N'Core i5, 8 GB de RAM, 256 GB SSD', 2, '2026-12-18 09:11:04'),
        (6, N'Mouse inalambrico Logitech', N'PER-001', 58000.00, 25, N'Mouse optico con receptor USB', 3, '2026-12-18 09:11:04'),
        (7, N'Teclado mecanico Redragon', N'PER-002', 165000.00, 9, N'Teclado con luz LED', 3, '2026-12-18 09:11:04'),
        (8, N'Audifonos con microfono', N'PER-003', 72000.00, 0, N'Audifonos de diadema con cable', 3, '2026-12-18 09:11:04'),
        (9, N'Resma de papel carta', N'PAP-001', 18500.00, 60, N'Paquete de 500 hojas', 4, '2026-12-18 09:11:04'),
        (10, N'Marcadores x12', N'PAP-002', 24000.00, 15, N'Caja de 12 colores', 4, '2026-12-18 09:11:04');

    SET IDENTITY_INSERT [dbo].[productos] OFF;
END;
GO