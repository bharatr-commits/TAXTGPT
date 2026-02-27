"""
Tax Data Ingestion Script - Load CSV into SQLite Database

This script:
1. Creates a SQLite database with proper schema
2. Loads CSV data into the database
3. Creates indexes for efficient querying
4. Validates data integrity
"""

import pandas as pd
import sqlite3
from pathlib import Path
from datetime import datetime

# Paths
BASE_DIR = Path(__file__).parent.parent
CSV_PATH = BASE_DIR / "data" / "raw" / "tax_data.csv"
DB_PATH = BASE_DIR / "database" / "tax_data.db"

# Create database directory if it doesn't exist
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def create_database_schema(conn):
    """Create the database schema with proper types and constraints"""
    cursor = conn.cursor()
    
    print("📋 Creating database schema...")
    
    # Drop existing table if it exists
    cursor.execute("DROP TABLE IF EXISTS tax_transactions")
    
    # Create main transactions table
    cursor.execute("""
        CREATE TABLE tax_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            taxpayer_type TEXT NOT NULL,
            tax_year INTEGER NOT NULL,
            transaction_date DATE NOT NULL,
            income_source TEXT NOT NULL,
            deduction_type TEXT NOT NULL,
            state TEXT NOT NULL,
            income REAL NOT NULL CHECK (income >= 0),
            deductions REAL NOT NULL CHECK (deductions >= 0),
            taxable_income REAL NOT NULL,
            tax_rate REAL NOT NULL CHECK (tax_rate >= 0 AND tax_rate <= 1),
            tax_owed REAL NOT NULL CHECK (tax_owed >= 0),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create indexes for fast queries
    cursor.execute("CREATE INDEX idx_taxpayer_type ON tax_transactions(taxpayer_type)")
    cursor.execute("CREATE INDEX idx_tax_year ON tax_transactions(tax_year)")
    cursor.execute("CREATE INDEX idx_state ON tax_transactions(state)")
    cursor.execute("CREATE INDEX idx_income_source ON tax_transactions(income_source)")
    cursor.execute("CREATE INDEX idx_deduction_type ON tax_transactions(deduction_type)")
    cursor.execute("CREATE INDEX idx_transaction_date ON tax_transactions(transaction_date)")
    
    # Create reference tables for categorical data
    cursor.execute("""
        CREATE TABLE taxpayer_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE income_sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE deduction_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE states (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT
        )
    """)
    
    conn.commit()
    print("✅ Schema created successfully!")

def populate_reference_tables(conn, df):
    """Populate reference tables with unique values"""
    cursor = conn.cursor()
    
    print("\n📊 Populating reference tables...")
    
    # Taxpayer types
    taxpayer_types = df['Taxpayer Type'].unique()
    for tp in sorted(taxpayer_types):
        cursor.execute("INSERT INTO taxpayer_types (name) VALUES (?)", (tp,))
    print(f"  ✓ Added {len(taxpayer_types)} taxpayer types")
    
    # Income sources
    income_sources = df['Income Source'].unique()
    for src in sorted(income_sources):
        cursor.execute("INSERT INTO income_sources (name) VALUES (?)", (src,))
    print(f"  ✓ Added {len(income_sources)} income sources")
    
    # Deduction types
    deduction_types = df['Deduction Type'].unique()
    for dt in sorted(deduction_types):
        cursor.execute("INSERT INTO deduction_types (name) VALUES (?)", (dt,))
    print(f"  ✓ Added {len(deduction_types)} deduction types")
    
    # States
    state_names = {
        'CA': 'California', 'FL': 'Florida', 'GA': 'Georgia',
        'IL': 'Illinois', 'MI': 'Michigan', 'NC': 'North Carolina',
        'NY': 'New York', 'OH': 'Ohio', 'PA': 'Pennsylvania', 'TX': 'Texas'
    }
    states = df['State'].unique()
    for state in sorted(states):
        cursor.execute("INSERT INTO states (code, name) VALUES (?, ?)", 
                      (state, state_names.get(state, state)))
    print(f"  ✓ Added {len(states)} states")
    
    conn.commit()

def load_csv_data(conn, df):
    """Load CSV data into the database"""
    cursor = conn.cursor()
    
    print(f"\n📥 Loading {len(df):,} transactions into database...")
    
    # Prepare data for insertion
    records = []
    for _, row in df.iterrows():
        records.append((
            row['Taxpayer Type'],
            int(row['Tax Year']),
            row['Transaction Date'],
            row['Income Source'],
            row['Deduction Type'],
            row['State'],
            float(row['Income']),
            float(row['Deductions']),
            float(row['Taxable Income']),
            float(row['Tax Rate']),
            float(row['Tax Owed'])
        ))
    
    # Batch insert
    cursor.executemany("""
        INSERT INTO tax_transactions (
            taxpayer_type, tax_year, transaction_date, income_source,
            deduction_type, state, income, deductions, taxable_income,
            tax_rate, tax_owed
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, records)
    
    conn.commit()
    print(f"✅ Loaded {len(records):,} records successfully!")

def validate_data(conn):
    """Validate the loaded data"""
    cursor = conn.cursor()
    
    print("\n🔍 Validating data...")
    
    # Count records
    cursor.execute("SELECT COUNT(*) FROM tax_transactions")
    count = cursor.fetchone()[0]
    print(f"  ✓ Total records: {count:,}")
    
    # Check for nulls
    cursor.execute("SELECT COUNT(*) FROM tax_transactions WHERE taxpayer_type IS NULL")
    nulls = cursor.fetchone()[0]
    print(f"  ✓ NULL values: {nulls}")
    
    # Validate calculations
    cursor.execute("""
        SELECT COUNT(*) 
        FROM tax_transactions 
        WHERE ABS((income - deductions) - taxable_income) > 0.01
    """)
    calc_errors = cursor.fetchone()[0]
    print(f"  ✓ Taxable income calculation errors: {calc_errors}")
    
    cursor.execute("""
        SELECT COUNT(*) 
        FROM tax_transactions 
        WHERE ABS((taxable_income * tax_rate) - tax_owed) > 0.01
    """)
    tax_errors = cursor.fetchone()[0]
    print(f"  ✓ Tax owed calculation errors: {tax_errors}")
    
    # Show statistics
    cursor.execute("""
        SELECT 
            MIN(income), MAX(income), AVG(income),
            MIN(tax_owed), MAX(tax_owed), AVG(tax_owed)
        FROM tax_transactions
    """)
    stats = cursor.fetchone()
    print(f"\n  Income: Min=${stats[0]:,.2f}, Max=${stats[1]:,.2f}, Avg=${stats[2]:,.2f}")
    print(f"  Tax Owed: Min=${stats[3]:,.2f}, Max=${stats[4]:,.2f}, Avg=${stats[5]:,.2f}")

def print_summary(conn):
    """Print database summary"""
    cursor = conn.cursor()
    
    print("\n" + "=" * 80)
    print("DATABASE SUMMARY")
    print("=" * 80)
    
    # Transactions by taxpayer type
    print("\n📊 Transactions by Taxpayer Type:")
    cursor.execute("""
        SELECT taxpayer_type, COUNT(*) as count, 
               ROUND(AVG(income), 2) as avg_income,
               ROUND(AVG(tax_owed), 2) as avg_tax
        FROM tax_transactions
        GROUP BY taxpayer_type
        ORDER BY count DESC
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]:15s}: {row[1]:4d} transactions | Avg Income: ${row[2]:>12,.2f} | Avg Tax: ${row[3]:>10,.2f}")
    
    # Transactions by state
    print("\n🗺️  Transactions by State:")
    cursor.execute("""
        SELECT state, COUNT(*) as count,
               ROUND(SUM(income), 2) as total_income,
               ROUND(SUM(tax_owed), 2) as total_tax
        FROM tax_transactions
        GROUP BY state
        ORDER BY count DESC
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]:4d} transactions | Total Income: ${row[2]:>14,.2f} | Total Tax: ${row[3]:>12,.2f}")
    
    # Transactions by year
    print("\n📅 Transactions by Year:")
    cursor.execute("""
        SELECT tax_year, COUNT(*) as count
        FROM tax_transactions
        GROUP BY tax_year
        ORDER BY tax_year
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]:,} transactions")

def main():
    """Main execution function"""
    print("=" * 80)
    print("TAX DATA INGESTION - CSV TO SQLITE")
    print("=" * 80)
    print(f"\nCSV File: {CSV_PATH}")
    print(f"Database: {DB_PATH}\n")
    
    # Load CSV
    print("📂 Loading CSV file...")
    df = pd.read_csv(CSV_PATH)
    print(f"✅ Loaded {len(df):,} rows with {len(df.columns)} columns")
    
    # Convert date column
    df['Transaction Date'] = pd.to_datetime(df['Transaction Date']).dt.strftime('%Y-%m-%d')
    
    # Connect to database
    conn = sqlite3.connect(DB_PATH)
    
    try:
        # Create schema
        create_database_schema(conn)
        
        # Populate reference tables
        populate_reference_tables(conn, df)
        
        # Load data
        load_csv_data(conn, df)
        
        # Validate
        validate_data(conn)
        
        # Print summary
        print_summary(conn)
        
        print("\n" + "=" * 80)
        print("✅ DATABASE CREATED SUCCESSFULLY!")
        print("=" * 80)
        print(f"\n📍 Database location: {DB_PATH}")
        print(f"📊 Total records: {len(df):,}")
        print(f"💾 File size: {DB_PATH.stat().st_size / 1024:.2f} KB")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()
