from excel_to_mysql import excel_to_tables

# Example 1: Basic usage with default settings
excel_to_tables(
    excel_file_path="your_file.xlsx",
    database="excel_data"
)

# Example 2: Custom database name
excel_to_tables(
    excel_file_path="sales_data.xlsx",
    host="localhost",
    port=3306,
    database="sales_db",
    username="root",
    password="NewStrongPassword@123"
)

# Example 3: With table prefix
excel_to_tables(
    excel_file_path="inventory.xlsx",
    database="inventory_db",
    table_prefix="inv_"
)


