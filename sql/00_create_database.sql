/* =====================================================================
   Project : Electronic Sales - Customer Analysis
   File    : 00_create_database.sql
   Engine  : Microsoft SQL Server (T-SQL)
   Purpose : Create the analysis database.
             The Fact_Sales table itself is created and loaded by
             src/load_to_sql_server.py (pandas -> SQL Server).
   ===================================================================== */
IF DB_ID('Customer_Analysis') IS NULL
    CREATE DATABASE Customer_Analysis;
GO

USE Customer_Analysis;
GO

-- Sanity check after loading (expected: 19,999 rows)
-- SELECT COUNT(*) AS row_count FROM Fact_Sales;
