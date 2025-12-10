import pandas as pd
import sqlalchemy
from sqlalchemy import create_engine, MetaData, Table, Column, String, Integer, Float, DateTime, TEXT, text
import os
from urllib.parse import quote_plus

def excel_to_tables(excel_file_path, host='localhost', port=3306, database='excel_data', 
                    username='root', password='Nvrrnmsh@17', table_prefix=""):
    """
    Reads an Excel file with multiple sheets and creates MySQL tables.
    
    Args:
        excel_file_path: Path to the Excel file
        host: MySQL host (default: localhost)
        port: MySQL port (default: 3306)
        database: Database name (default: excel_data)
        username: MySQL username (default: root)
        password: MySQL password
        table_prefix: Optional prefix for table names
    """
    # URL encode password to handle special characters
    encoded_password = quote_plus(password)
    
    # First, connect to MySQL server (without database) to create the database
    server_url = f"mysql+pymysql://{username}:{encoded_password}@{host}:{port}/"
    
    try:
        print("Connecting to MySQL server...")
        server_engine = create_engine(server_url)
        
        # Create database if it doesn't exist
        with server_engine.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{database}`"))
            print(f"✓ Database '{database}' is ready!")
        
        # Now connect to the specific database
        database_url = f"mysql+pymysql://{username}:{encoded_password}@{host}:{port}/{database}"
        engine = create_engine(database_url)
        
        # Test connection
        print("Connecting to MySQL database...")
        with engine.connect() as conn:
            print("✓ Connected successfully!")
        
        # Check if Excel file exists
        if not os.path.exists(excel_file_path):
            print(f"Error: Excel file '{excel_file_path}' not found!")
            return
        
        # Read all sheets from Excel
        print(f"\nReading Excel file: {excel_file_path}")
        excel_file = pd.ExcelFile(excel_file_path)
        
        print(f"Found {len(excel_file.sheet_names)} sheets in the Excel file")
        
        for sheet_name in excel_file.sheet_names:
            print(f"\n{'='*60}")
            print(f"Processing sheet: {sheet_name}")
            print(f"{'='*60}")
            
            try:
                # Read the sheet
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                
                if df.empty:
                    print(f"⚠ Warning: Sheet '{sheet_name}' is empty. Skipping...")
                    continue
                
                # Clean sheet name for table name (remove special characters)
                table_name = table_prefix + clean_table_name(sheet_name)
                
                print(f"Table name: {table_name}")
                print(f"Rows: {len(df)}, Columns: {len(df.columns)}")
                print(f"Columns: {', '.join(df.columns.tolist())}")
                
                # Infer SQL types from pandas DataFrame
                dtype_mapping = infer_sql_types(df)
                
                # Create table with proper schema
                create_table_from_dataframe(engine, df, table_name, dtype_mapping)
                
                # Insert data
                df.to_sql(
                    name=table_name,
                    con=engine,
                    if_exists='replace',  # Use 'append' if you want to keep existing data
                    index=False,
                    dtype=dtype_mapping,
                    method='multi',  # Faster insertion
                    chunksize=1000
                )
                
                print(f"✓ Successfully created table '{table_name}' with {len(df)} rows")
                
            except Exception as e:
                print(f"✗ Error processing sheet '{sheet_name}': {str(e)}")
                continue
        
        print(f"\n{'='*60}")
        print(f"✓ Successfully processed all sheets!")
        print(f"{'='*60}")
        
    except sqlalchemy.exc.OperationalError as e:
        print(f"✗ Database connection error: {str(e)}")
        print("\nPlease check:")
        print("  1. MySQL server is running")
        print("  2. Credentials are correct")
        print("  3. User has proper permissions to create databases")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

def clean_table_name(name):
    """Clean sheet name to be a valid SQL table name"""
    # Replace spaces and special characters with underscores
    cleaned = "".join(c if c.isalnum() or c == '_' else '_' for c in str(name))
    # Remove consecutive underscores
    cleaned = '_'.join(filter(None, cleaned.split('_')))
    # Ensure it doesn't start with a number
    if cleaned and cleaned[0].isdigit():
        cleaned = 'table_' + cleaned
    # Limit length (MySQL table name limit is 64 characters)
    if len(cleaned) > 64:
        cleaned = cleaned[:64]
    return cleaned.lower()  # MySQL is case-insensitive on Windows/Mac

def infer_sql_types(df):
    """Infer appropriate SQL types from pandas DataFrame"""
    dtype_mapping = {}
    
    for col in df.columns:
        # Clean column name
        col_name = clean_table_name(str(col))
        
        # Get pandas dtype
        pandas_dtype = df[col].dtype
        
        # Map to SQL type
        if pandas_dtype == 'int64':
            dtype_mapping[col_name] = Integer
        elif pandas_dtype == 'float64':
            dtype_mapping[col_name] = Float
        elif pandas_dtype == 'datetime64[ns]':
            dtype_mapping[col_name] = DateTime
        elif pandas_dtype == 'bool':
            dtype_mapping[col_name] = Integer  # MySQL uses TINYINT for boolean
        else:
            # For strings, check max length
            max_length = df[col].astype(str).str.len().max()
            if pd.isna(max_length) or max_length == 0:
                dtype_mapping[col_name] = String(255)
            elif max_length < 255:
                dtype_mapping[col_name] = String(int(max_length * 1.2))  # Add 20% buffer
            elif max_length < 65535:
                dtype_mapping[col_name] = TEXT
            else:
                dtype_mapping[col_name] = TEXT  # Use TEXT for very long strings
    
    return dtype_mapping

def create_table_from_dataframe(engine, df, table_name, dtype_mapping):
    """Create table schema before inserting data"""
    metadata = MetaData()
    
    columns = []
    for col in df.columns:
        col_name = clean_table_name(str(col))
        sql_type = dtype_mapping.get(col_name, String(255))
        columns.append(Column(col_name, sql_type))
    
    table = Table(table_name, metadata, *columns)
    metadata.create_all(engine)

# Main execution
if __name__ == "__main__":
    # Configuration
    EXCEL_FILE = "ECOM_all_sheets_combined.xlsx"# Change this to your Excel file path
    MYSQL_HOST = "localhost"
    MYSQL_PORT = 3306
    MYSQL_DATABASE = "ECOM_Sales"  # Database will be created if it doesn't exist
    MYSQL_USERNAME = "root"
    MYSQL_PASSWORD = "Nvrrnmsh@17"
    
    # Run the conversion
    excel_to_tables(
        excel_file_path=EXCEL_FILE,
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        database=MYSQL_DATABASE,
        username=MYSQL_USERNAME,
        password=MYSQL_PASSWORD
    )

