# Tax Data CSV Schema Documentation

**File:** `tax_data.csv`  
**Location:** `/backend/data/raw/tax_data.csv`  
**Total Records:** 5,000  
**Columns:** 11  
**Data Quality:** ✅ No missing values, clean data

---

## 📋 Column Structure

| # | Column Name | Data Type | Unique Values | Nulls | Description |
|---|-------------|-----------|---------------|-------|-------------|
| 1 | **Taxpayer Type** | String | 5 | 0 | Type of taxpayer entity |
| 2 | **Tax Year** | Integer | 5 | 0 | Tax year (2019-2023) |
| 3 | **Transaction Date** | Date | 1,689 | 0 | Date of transaction |
| 4 | **Income Source** | String | 6 | 0 | Source of income |
| 5 | **Deduction Type** | String | 5 | 0 | Type of deduction claimed |
| 6 | **State** | String (2 chars) | 10 | 0 | US State code |
| 7 | **Income** | Float | 5,000 | 0 | Total income amount ($) |
| 8 | **Deductions** | Float | 4,999 | 0 | Total deductions amount ($) |
| 9 | **Taxable Income** | Float | 5,000 | 0 | Income - Deductions ($) |
| 10 | **Tax Rate** | Float | 5,000 | 0 | Applied tax rate (decimal) |
| 11 | **Tax Owed** | Float | 4,999 | 0 | Final tax owed ($) |

---

## 🏷️ Categorical Columns - Reference Values

### 1. Taxpayer Type (5 types)
```
• Corporation
• Individual
• Non-Profit
• Partnership
• Trust
```

### 2. Income Source (6 types)
```
• Business Income
• Capital Gains
• Investment
• Rental
• Royalties
• Salary
```

### 3. Deduction Type (5 types)
```
• Business Expenses
• Charitable Contributions
• Education Expenses
• Medical Expenses
• Mortgage Interest
```

### 4. State (10 states)
```
• CA (California)
• FL (Florida)
• GA (Georgia)
• IL (Illinois)
• MI (Michigan)
• NC (North Carolina)
• NY (New York)
• OH (Ohio)
• PA (Pennsylvania)
• TX (Texas)
```

### 5. Tax Year (5 years)
```
• 2019: 1,010 transactions
• 2020: 1,027 transactions
• 2021: 1,004 transactions
• 2022: 1,029 transactions
• 2023: 930 transactions
```

---

## 💰 Numeric Columns - Statistical Summary

### Income
- **Min:** $20,382.24
- **Max:** $999,671.67
- **Mean:** $505,379.79
- **Range:** ~$980K

### Deductions
- **Min:** $12.62
- **Max:** $296,988.89
- **Mean:** $75,718.70
- **Range:** ~$297K

### Taxable Income
- **Min:** $14,575.17
- **Max:** $988,260.32
- **Mean:** $429,661.09
- **Formula:** `Income - Deductions`

### Tax Rate
- **Min:** 10.00%
- **Max:** 36.98%
- **Mean:** 23.53%
- **Format:** Decimal (0.1000 to 0.3698)

### Tax Owed
- **Min:** $1,829.27
- **Max:** $349,471.51
- **Mean:** $101,078.62
- **Formula:** `Taxable Income × Tax Rate`

---

## 🗄️ Database Schema Design

### Relational Schema (SQL)

```sql
CREATE TABLE tax_transactions (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    taxpayer_type VARCHAR(50) NOT NULL,
    tax_year INTEGER NOT NULL,
    transaction_date DATE NOT NULL,
    income_source VARCHAR(100) NOT NULL,
    deduction_type VARCHAR(100) NOT NULL,
    state CHAR(2) NOT NULL,
    income DECIMAL(12,2) NOT NULL CHECK (income >= 0),
    deductions DECIMAL(12,2) NOT NULL CHECK (deductions >= 0),
    taxable_income DECIMAL(12,2) NOT NULL,
    tax_rate DECIMAL(8,6) NOT NULL CHECK (tax_rate >= 0 AND tax_rate <= 1),
    tax_owed DECIMAL(12,2) NOT NULL CHECK (tax_owed >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_taxpayer_type (taxpayer_type),
    INDEX idx_tax_year (tax_year),
    INDEX idx_state (state),
    INDEX idx_transaction_date (transaction_date),
    INDEX idx_income_source (income_source)
);
```

### Graph Schema (Neo4j)

```cypher
// Node Labels
(:Transaction) - Individual tax transaction record
(:TaxpayerType) - Type of taxpayer (5 types)
(:State) - US State (10 states)
(:IncomeSource) - Source of income (6 types)
(:DeductionType) - Type of deduction (5 types)

// Relationships
(Transaction)-[:IS_TYPE]->(TaxpayerType)
(Transaction)-[:LOCATED_IN]->(State)
(Transaction)-[:HAS_INCOME_FROM {amount: float}]->(IncomeSource)
(Transaction)-[:CLAIMS_DEDUCTION {amount: float}]->(DeductionType)

// Indexes
CREATE CONSTRAINT transaction_id FOR (t:Transaction) REQUIRE t.id IS UNIQUE;
CREATE INDEX transaction_year FOR (t:Transaction) ON (t.tax_year);
CREATE INDEX transaction_date FOR (t:Transaction) ON (t.transaction_date);
```

---

## 🔍 Entity Relationships

```
Transaction (5,000 records)
    ├── belongs to → TaxpayerType (5 entities)
    ├── located in → State (10 entities)
    ├── has income from → IncomeSource (6 entities)
    └── claims → DeductionType (5 entities)

Total Nodes: 5,000 + 5 + 10 + 6 + 5 = 5,026
Total Relationships: 5,000 × 4 = 20,000
```

---

## 🎯 Use Cases for Search

### Vector Search Queries (Semantic)
```
1. "What deductions are available for corporations in California?"
2. "How do tax rates vary for different income sources?"
3. "What is the average tax owed for partnerships?"
4. "Which states have the highest income transactions?"
```

### Graph Search Queries (Relationship-based)
```
1. Find all transactions for Non-Profits with Charitable Contributions
2. Analyze income sources commonly used by Corporations
3. Compare deduction patterns across different taxpayer types
4. Identify state-specific tax patterns
```

### Hybrid Search (Vector + Graph)
```
1. "Show me high-income transactions in NY with mortgage deductions"
   - Vector: semantic understanding of "high-income"
   - Graph: relationships (State=NY, DeductionType=Mortgage)

2. "What tax strategies do partnerships use for capital gains?"
   - Vector: understand "tax strategies"
   - Graph: connect Partnership → Capital Gains → Deductions
```

---

## 📊 Data Ingestion Strategy

### Step 1: Load to Pandas DataFrame
```python
df = pd.read_csv('tax_data.csv')
df['Transaction Date'] = pd.to_datetime(df['Transaction Date'])
```

### Step 2: Store in ChromaDB (Vector Database)
```python
# Create embeddings for each transaction
# Combine relevant fields into text chunks
chunks = []
for _, row in df.iterrows():
    text = f"{row['Taxpayer Type']} transaction in {row['State']} with {row['Income Source']} income of ${row['Income']:,.2f} and {row['Deduction Type']} deduction of ${row['Deductions']:,.2f} in {row['Tax Year']}"
    chunks.append(text)

# Store in ChromaDB with metadata
collection.add(
    documents=chunks,
    metadatas=metadata_list,
    ids=id_list
)
```

### Step 3: Store in Neo4j (Graph Database)
```python
# Create nodes
CREATE (t:Transaction {id: $id, income: $income, ...})
CREATE (tp:TaxpayerType {name: $taxpayer_type})
CREATE (s:State {code: $state})
CREATE (i:IncomeSource {name: $income_source})
CREATE (d:DeductionType {name: $deduction_type})

# Create relationships
CREATE (t)-[:IS_TYPE]->(tp)
CREATE (t)-[:LOCATED_IN]->(s)
CREATE (t)-[:HAS_INCOME_FROM {amount: $income}]->(i)
CREATE (t)-[:CLAIMS_DEDUCTION {amount: $deductions}]->(d)
```

---

## ✅ Data Validation Rules

1. **No NULL values** - All fields are required
2. **Income >= 0** - Cannot have negative income
3. **Deductions >= 0** - Cannot have negative deductions
4. **Taxable Income = Income - Deductions** (validated ✅)
5. **Tax Owed = Taxable Income × Tax Rate** (validated ✅)
6. **Tax Rate between 0.10 and 0.37** (10% to 37%)
7. **State codes must be valid US states**
8. **Tax Year between 2019-2023**

---

## 🚀 Next Steps

1. ✅ **CSV Structure Understood**
2. ⏳ Create data ingestion pipeline
3. ⏳ Load data into ChromaDB
4. ⏳ Load data into Neo4j
5. ⏳ Implement hybrid search
6. ⏳ Build chatbot API

---

**Generated:** February 23, 2026  
**Status:** Schema validated and ready for implementation
