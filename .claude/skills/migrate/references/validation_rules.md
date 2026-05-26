# Validation Rules Reference

This document defines the validation rules Claude should apply after running the migrate skill.

## Expected Files
After migration, the output folder must contain exactly these 6 files:
- `dim_customer.csv`
- `dim_store.csv`
- `dim_date.csv`
- `dim_product.csv`
- `fact_sales.csv`
- `fact_returns.csv`

## Validation Checks
Run these checks on the migrated folder:

### 1. File Existence
- All 6 files must be present
- If any file is missing → log as ERROR and report to user

### 2. File Size
- No file should be 0 bytes
- If a file is empty → log as WARNING

### 3. Row Count
- Each file must have at least 1 row of data (excluding header)
- If row count is 0 → log as WARNING

### 4. Column Check
Expected columns per file:
| File | Expected Columns |
|------|-----------------|
| dim_customer | customer_id, customer_name |
| dim_store | store_id, store_name |
| dim_date | date_id, date |
| dim_product | product_id, product_name |
| fact_sales | sale_id, customer_id, product_id, store_id, date_id, amount |
| fact_returns | return_id, sale_id, reason |

### 5. Timestamp Folder
- Output folder name must match format: `YYYY-MM-DD_HH-MM-SS`
- If format is wrong → log as WARNING

## Validation Result
After all checks, print a summary:
```
=== Validation Report ===
Files found    : 6/6
Empty files    : 0
Row count OK   : 6/6
Columns OK     : 6/6
Status         : PASSED ✅
```
