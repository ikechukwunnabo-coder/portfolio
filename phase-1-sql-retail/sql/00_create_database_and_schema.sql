/*
=============================================================================
 RetailPro Stores Ltd. — Project 1
 00_create_database_and_schema.sql
-----------------------------------------------------------------------------
 Purpose : Create the analytics database, schemas and final relational model.
 Database: RetailProAnalytics
 Period  : 1 Jan 2025 – 31 Dec 2025
 Currency: Nigerian Naira (NGN)
 Notes   : Raw CSVs are loaded ONLY into stg.* staging tables (see 01).
           Cleaned, validated data is loaded into dbo.* by 02_etl.
=============================================================================
*/

IF DB_ID('RetailProAnalytics') IS NULL
    CREATE DATABASE RetailProAnalytics;
GO

USE RetailProAnalytics;
GO

IF SCHEMA_ID('stg') IS NULL EXEC('CREATE SCHEMA stg');
IF SCHEMA_ID('rpt') IS NULL EXEC('CREATE SCHEMA rpt');
GO

/* --------------------------------------------------------------------------
   Final dimensional / transactional model
   Load order (parents first): Categories, Branches, Customers, Products,
   Orders, OrderDetails.
-------------------------------------------------------------------------- */

DROP TABLE IF EXISTS dbo.OrderDetails;
DROP TABLE IF EXISTS dbo.Orders;
DROP TABLE IF EXISTS dbo.Products;
DROP TABLE IF EXISTS dbo.Categories;
DROP TABLE IF EXISTS dbo.Branches;
DROP TABLE IF EXISTS dbo.Customers;
GO

CREATE TABLE dbo.Categories (
    CategoryID   INT           NOT NULL CONSTRAINT PK_Categories PRIMARY KEY,
    CategoryName NVARCHAR(100) NOT NULL
);

CREATE TABLE dbo.Branches (
    BranchID   INT           NOT NULL CONSTRAINT PK_Branches PRIMARY KEY,
    BranchName NVARCHAR(100) NOT NULL,
    City       NVARCHAR(100) NULL,
    Region     NVARCHAR(50)  NULL
);

CREATE TABLE dbo.Customers (
    CustomerID       INT           NOT NULL CONSTRAINT PK_Customers PRIMARY KEY,
    FirstName        NVARCHAR(100) NOT NULL,
    LastName         NVARCHAR(100) NOT NULL,
    Gender           NVARCHAR(20)  NULL,          -- Normalised: Female / Male / Unknown
    City             NVARCHAR(100) NULL,          -- Blank retained as NULL
    RegistrationDate DATE          NULL
);

CREATE TABLE dbo.Products (
    ProductID   INT            NOT NULL CONSTRAINT PK_Products PRIMARY KEY,
    ProductName NVARCHAR(150)  NOT NULL,
    CategoryID  INT            NOT NULL,
    UnitPrice   DECIMAL(12,2)  NOT NULL,
    CostPrice   DECIMAL(12,2)  NOT NULL,
    CONSTRAINT FK_Products_Categories
        FOREIGN KEY (CategoryID) REFERENCES dbo.Categories(CategoryID)
);

CREATE TABLE dbo.Orders (
    OrderID       INT           NOT NULL CONSTRAINT PK_Orders PRIMARY KEY,
    CustomerID    INT           NOT NULL,
    BranchID      INT           NOT NULL,
    OrderDate     DATE          NOT NULL,
    OrderStatus   NVARCHAR(20)  NOT NULL,         -- Completed / Pending / Cancelled / Returned
    PaymentMethod NVARCHAR(40)  NULL,             -- Normalised casing
    CONSTRAINT FK_Orders_Customers
        FOREIGN KEY (CustomerID) REFERENCES dbo.Customers(CustomerID),
    CONSTRAINT FK_Orders_Branches
        FOREIGN KEY (BranchID) REFERENCES dbo.Branches(BranchID)
);

CREATE TABLE dbo.OrderDetails (
    OrderDetailID INT           NOT NULL CONSTRAINT PK_OrderDetails PRIMARY KEY,
    OrderID       INT           NOT NULL,
    ProductID     INT           NOT NULL,
    Quantity      INT           NOT NULL,
    UnitPrice     DECIMAL(12,2) NOT NULL,
    DiscountPct   DECIMAL(5,2)  NULL,             -- NULL = no discount recorded (not 0)
    CONSTRAINT FK_OrderDetails_Orders
        FOREIGN KEY (OrderID) REFERENCES dbo.Orders(OrderID),
    CONSTRAINT FK_OrderDetails_Products
        FOREIGN KEY (ProductID) REFERENCES dbo.Products(ProductID)
);
GO

/* Helpful analysis indexes */
CREATE INDEX IX_Orders_OrderDate     ON dbo.Orders(OrderDate);
CREATE INDEX IX_Orders_Status        ON dbo.Orders(OrderStatus);
CREATE INDEX IX_Orders_Customer      ON dbo.Orders(CustomerID);
CREATE INDEX IX_OrderDetails_Order   ON dbo.OrderDetails(OrderID);
CREATE INDEX IX_OrderDetails_Product ON dbo.OrderDetails(ProductID);
GO

/* Reusable reporting view: one row per order line, fully enriched.
   Revenue basis: Completed orders only.
     GrossRevenue   = Quantity * UnitPrice
     DiscountAmount = Quantity * UnitPrice * DiscountPct / 100
     NetRevenue     = GrossRevenue - DiscountAmount                         */
CREATE OR ALTER VIEW rpt.vw_SalesLines
AS
SELECT
    od.OrderDetailID,
    o.OrderID,
    o.OrderDate,
    o.OrderStatus,
    o.PaymentMethod,
    c.CustomerID,
    c.FirstName + ' ' + c.LastName                         AS CustomerName,
    c.Gender,
    COALESCE(NULLIF(c.City,''), 'Unknown City')            AS CustomerCity,
    b.BranchID,
    b.BranchName,
    b.Region,
    p.ProductID,
    p.ProductName,
    cat.CategoryID,
    cat.CategoryName,
    od.Quantity,
    od.UnitPrice,
    COALESCE(od.DiscountPct, 0)                            AS DiscountPct,
    od.Quantity * od.UnitPrice                             AS GrossRevenue,
    od.Quantity * od.UnitPrice * COALESCE(od.DiscountPct,0) / 100.0 AS DiscountAmount,
    od.Quantity * od.UnitPrice * (1 - COALESCE(od.DiscountPct,0) / 100.0) AS NetRevenue,
    od.Quantity * p.CostPrice                              AS CostOfGoods,
    od.Quantity * od.UnitPrice * (1 - COALESCE(od.DiscountPct,0) / 100.0)
        - od.Quantity * p.CostPrice                        AS GrossProfit
FROM dbo.OrderDetails od
JOIN dbo.Orders     o   ON o.OrderID    = od.OrderID
JOIN dbo.Customers  c   ON c.CustomerID = o.CustomerID
JOIN dbo.Branches   b   ON b.BranchID   = o.BranchID
JOIN dbo.Products   p   ON p.ProductID  = od.ProductID
JOIN dbo.Categories cat ON cat.CategoryID = p.CategoryID;
GO

PRINT 'Schema created: stg, dbo, rpt.vw_SalesLines';
GO
