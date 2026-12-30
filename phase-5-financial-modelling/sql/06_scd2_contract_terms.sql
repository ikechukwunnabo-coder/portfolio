/* =====================================================================
   06_scd2_contract_terms.sql
   SCD Type 2 demonstration on contract commercial scope (Phase 5 demo only).
   T-SQL for SQL Server. Uses a dedicated schema dbo_scd2_demo to avoid
   touching validated production-shaped tables in MeridianFinance.
   ===================================================================== */
USE MeridianFinance;
GO

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'scd2_demo')
    EXEC('CREATE SCHEMA scd2_demo');
GO

IF OBJECT_ID('scd2_demo.DimContractTerms', 'U') IS NULL
BEGIN
    CREATE TABLE scd2_demo.DimContractTerms (
        ContractSK     INT IDENTITY(1,1) NOT NULL PRIMARY KEY,  -- surrogate key
        ContractID     VARCHAR(30) NOT NULL,                    -- business key
        ScopeTier      NVARCHAR(50) NOT NULL,
        MonthlyFeeNgn  DECIMAL(18,2) NOT NULL,
        SLA_Tier       NVARCHAR(50) NOT NULL,
        ValidFrom      DATE NOT NULL,
        ValidTo        DATE NOT NULL DEFAULT '9999-12-31',
        IsCurrent      BIT NOT NULL DEFAULT 1,
        ChangeReason   NVARCHAR(200) NULL
    );
END
GO

IF OBJECT_ID('scd2_demo.FactInvoiceDemo', 'U') IS NULL
BEGIN
    CREATE TABLE scd2_demo.FactInvoiceDemo (
        FactInvoiceNo   VARCHAR(30) NOT NULL PRIMARY KEY,
        ContractID      VARCHAR(30) NOT NULL,
        InvoiceDate     DATE NOT NULL,
        InvoiceAmountNgn DECIMAL(18,2) NOT NULL
    );
END
GO

/* Optional unique filtered index for current-record uniqueness at DB level */
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE name = 'ux_DimContractTerms_Current' AND object_id = OBJECT_ID('scd2_demo.DimContractTerms')
)
    CREATE UNIQUE INDEX ux_DimContractTerms_Current
    ON scd2_demo.DimContractTerms (ContractID)
    WHERE IsCurrent = 1;
GO

TRUNCATE TABLE scd2_demo.FactInvoiceDemo;
TRUNCATE TABLE scd2_demo.DimContractTerms;
GO

/* 1. Initial snapshot load (2025-01-01) */
INSERT INTO scd2_demo.DimContractTerms (ContractID, ScopeTier, MonthlyFeeNgn, SLA_Tier, ValidFrom, ValidTo, IsCurrent, ChangeReason)
VALUES
('C-SCD2-001', 'Standard', 1200000, 'Standard', '2025-01-01', '9999-12-31', 1, 'Initial contract scope'),
('C-SCD2-002', 'Basic',      800000, 'Standard', '2025-01-01', '9999-12-31', 1, 'Initial contract scope');

INSERT INTO scd2_demo.FactInvoiceDemo (FactInvoiceNo, ContractID, InvoiceDate, InvoiceAmountNgn)
VALUES
('INV-DEMO-001', 'C-SCD2-001', '2025-02-15', 1200000),
('INV-DEMO-002', 'C-SCD2-001', '2025-08-15', 1650000),
('INV-DEMO-003', 'C-SCD2-001', '2025-12-15', 2400000),
('INV-DEMO-004', 'C-SCD2-002', '2025-08-15',  800000);
GO

/* Helper pattern applied per change: close current row + insert new version */
DECLARE @EffectiveDate DATE;
DECLARE @PrevDay DATE;

/* Change 1: 2025-06-01 upgrade */
SET @EffectiveDate = '2025-06-01';
SET @PrevDay = DATEADD(DAY, -1, @EffectiveDate);

UPDATE scd2_demo.DimContractTerms
SET ValidTo = @PrevDay, IsCurrent = 0
WHERE ContractID = 'C-SCD2-001' AND IsCurrent = 1 AND ValidFrom < @EffectiveDate;

INSERT INTO scd2_demo.DimContractTerms (ContractID, ScopeTier, MonthlyFeeNgn, SLA_Tier, ValidFrom, ValidTo, IsCurrent, ChangeReason)
VALUES ('C-SCD2-001', 'Premium', 1650000, 'Priority', @EffectiveDate, '9999-12-31', 1, 'Client upgraded scope and SLA');

/* Change 2: 2025-11-01 expansion */
SET @EffectiveDate = '2025-11-01';
SET @PrevDay = DATEADD(DAY, -1, @EffectiveDate);

UPDATE scd2_demo.DimContractTerms
SET ValidTo = @PrevDay, IsCurrent = 0
WHERE ContractID = 'C-SCD2-001' AND IsCurrent = 1 AND ValidFrom < @EffectiveDate;

INSERT INTO scd2_demo.DimContractTerms (ContractID, ScopeTier, MonthlyFeeNgn, SLA_Tier, ValidFrom, ValidTo, IsCurrent, ChangeReason)
VALUES ('C-SCD2-001', 'Enterprise', 2400000, 'Enterprise', @EffectiveDate, '9999-12-31', 1, 'Client expanded analytics scope');
GO

/* 2. Current-state query */
SELECT ContractSK, ContractID, ScopeTier, MonthlyFeeNgn, SLA_Tier, ValidFrom, ValidTo
FROM scd2_demo.DimContractTerms
WHERE IsCurrent = 1
ORDER BY ContractID;
GO

/* 3. Historical-as-of query (point-in-time) */
DECLARE @AsOf DATE = '2025-08-15';
SELECT ContractSK, ContractID, ScopeTier, MonthlyFeeNgn, SLA_Tier, ValidFrom, ValidTo
FROM scd2_demo.DimContractTerms
WHERE ContractID = 'C-SCD2-001' AND ValidFrom <= @AsOf AND ValidTo >= @AsOf;
GO

/* 4. Historical fact-to-dimension lookup (correct version at invoice date) */
SELECT f.FactInvoiceNo, f.InvoiceDate, f.InvoiceAmountNgn,
       d.ContractSK, d.ScopeTier, d.SLA_Tier, d.ValidFrom, d.ValidTo
FROM scd2_demo.FactInvoiceDemo f
JOIN scd2_demo.DimContractTerms d
  ON d.ContractID = f.ContractID
 AND f.InvoiceDate >= d.ValidFrom
 AND f.InvoiceDate <= d.ValidTo
ORDER BY f.FactInvoiceNo;
GO

/* 5. Automated audit checks (expected 0 violations) */
SELECT
  (SELECT COUNT(*) FROM (
      SELECT ContractID FROM scd2_demo.DimContractTerms WHERE IsCurrent=1 GROUP BY ContractID HAVING COUNT(*) > 1
   ) c) AS MultipleCurrentKeys,
  (SELECT COUNT(*) FROM (
      SELECT a.ContractID
      FROM scd2_demo.DimContractTerms a
      JOIN scd2_demo.DimContractTerms b
        ON a.ContractID = b.ContractID AND a.ContractSK < b.ContractSK
       AND a.ValidFrom <= b.ValidTo AND b.ValidFrom <= a.ValidTo
   ) o) AS OverlappingPeriodPairs;
GO
