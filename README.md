# Excel to MySQL Converter

This tool reads Excel files with multiple sheets and creates MySQL tables for each sheet.

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure MySQL server is running and accessible.

## Usage

1. Place your Excel file in the same directory (or provide full path)
2. Update the `EXCEL_FILE` variable in `excel_to_mysql.py` with your file name
3. Run the script:
```bash
python excel_to_mysql.py
```

## Configuration

Edit these variables in `excel_to_mysql.py`:
- `EXCEL_FILE`: Path to your Excel file
- `MYSQL_HOST`: MySQL server host (default: localhost)
- `MYSQL_PORT`: MySQL port (default: 3306)
- `MYSQL_DATABASE`: Database name (default: excel_data)
- `MYSQL_USERNAME`: MySQL username (default: root)
- `MYSQL_PASSWORD`: MySQL password

## Features

- ✅ Reads all sheets from Excel file
- ✅ Creates MySQL tables with sheet names
- ✅ Preserves column names
- ✅ Auto-detects data types (integer, float, string, datetime)
- ✅ Handles special characters in names
- ✅ Creates database if it doesn't exist
- ✅ Error handling for each sheet

## Notes

- Table names are cleaned (spaces → underscores, special chars removed)
- If a table already exists, it will be replaced (use 'append' mode to keep data)
- Column names are also cleaned for SQL compatibility


