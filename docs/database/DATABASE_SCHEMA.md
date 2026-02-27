# SQLite Database Schema for LLM Tool Calling

## 📍 Database Information

- **Location:** `/Users/praveen/taxgpt/backend/database/tax_data.db`
- **Type:** SQLite 3
- **Size:** ~1.3 MB
- **Total Records:** 5,000 transactions
- **Status:** ✅ Ready for queries

---

## 🗄️ Database Tables

### 1. `tax_transactions` (Main Table)
**Records:** 5,000  
**Description:** Core table containing all tax transaction records

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique transaction ID |
| `taxpayer_type` | TEXT | NOT NULL, INDEXED | Corporation, Individual, Non-Profit, Partnership, Trust |
| `tax_year` | INTEGER | NOT NULL, INDEXED | Year: 2019-2023 |
| `transaction_date` | DATE | NOT NULL, INDEXED | Transaction date (YYYY-MM-DD) |
| `income_source` | TEXT | NOT NULL, INDEXED | Business Income, Capital Gains, Investment, Rental, Royalties, Salary |
| `deduction_type` | TEXT | NOT NULL, INDEXED | Business Expenses, Charitable Contributions, Education Expenses, Medical Expenses, Mortgage Interest |
| `state` | TEXT | NOT NULL, INDEXED | 2-letter state code: CA, FL, GA, IL, MI, NC, NY, OH, PA, TX |
| `income` | REAL | NOT NULL, CHECK >= 0 | Total income amount ($) |
| `deductions` | REAL | NOT NULL, CHECK >= 0 | Total deductions amount ($) |
| `taxable_income` | REAL | NOT NULL | Calculated: income - deductions |
| `tax_rate` | REAL | NOT NULL, CHECK 0-1 | Tax rate as decimal (0.10 = 10%) |
| `tax_owed` | REAL | NOT NULL, CHECK >= 0 | Calculated: taxable_income × tax_rate |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Record creation time |

**Indexes:**
- `idx_taxpayer_type` on `taxpayer_type`
- `idx_tax_year` on `tax_year`
- `idx_state` on `state`
- `idx_income_source` on `income_source`
- `idx_deduction_type` on `deduction_type`
- `idx_transaction_date` on `transaction_date`

### 2. `taxpayer_types` (Reference Table)
**Records:** 5

| id | name |
|----|------|
| 1 | Corporation |
| 2 | Individual |
| 3 | Non-Profit |
| 4 | Partnership |
| 5 | Trust |

### 3. `income_sources` (Reference Table)
**Records:** 6

| id | name |
|----|------|
| 1 | Business Income |
| 2 | Capital Gains |
| 3 | Investment |
| 4 | Rental |
| 5 | Royalties |
| 6 | Salary |

### 4. `deduction_types` (Reference Table)
**Records:** 5

| id | name |
|----|------|
| 1 | Business Expenses |
| 2 | Charitable Contributions |
| 3 | Education Expenses |
| 4 | Medical Expenses |
| 5 | Mortgage Interest |

### 5. `states` (Reference Table)
**Records:** 10

| code | name |
|------|------|
| CA | California |
| FL | Florida |
| GA | Georgia |
| IL | Illinois |
| MI | Michigan |
| NC | North Carolina |
| NY | New York |
| OH | Ohio |
| PA | Pennsylvania |
| TX | Texas |

---

## 🛠️ Available Query Tools (LLM Functions)

### Function 1: `get_transactions`
**Purpose:** Retrieve specific transactions with filters

```python
get_transactions(
    taxpayer_type: Optional[str] = None,  # "Corporation", "Individual", etc.
    state: Optional[str] = None,           # "CA", "NY", etc.
    income_source: Optional[str] = None,   # "Salary", "Business Income", etc.
    deduction_type: Optional[str] = None,  # "Mortgage Interest", etc.
    tax_year: Optional[int] = None,        # 2019-2023
    min_income: Optional[float] = None,    # Minimum income filter
    max_income: Optional[float] = None,    # Maximum income filter
    limit: int = 10                        # Max results
) -> List[Dict]
```

**Example Queries:**
- "Show me Corporation transactions in California"
  → `get_transactions(taxpayer_type="Corporation", state="CA")`
- "Find high-income individuals (over $800k)"
  → `get_transactions(taxpayer_type="Individual", min_income=800000)`
- "Get recent transactions with mortgage deductions"
  → `get_transactions(deduction_type="Mortgage Interest", limit=5)`

---

### Function 2: `get_statistics`
**Purpose:** Get aggregated statistics grouped by a field

```python
get_statistics(
    group_by: str,                         # Required: "taxpayer_type", "state", "income_source", "deduction_type", "tax_year"
    taxpayer_type: Optional[str] = None,   # Optional filter
    state: Optional[str] = None,           # Optional filter
    tax_year: Optional[int] = None         # Optional filter
) -> List[Dict]
```

**Returns:**
- `transaction_count`: Number of transactions
- `total_income`: Sum of income
- `avg_income`: Average income
- `total_deductions`: Sum of deductions
- `avg_deductions`: Average deductions
- `total_tax_owed`: Sum of tax owed
- `avg_tax_owed`: Average tax owed
- `avg_tax_rate`: Average tax rate

**Example Queries:**
- "Compare income by state"
  → `get_statistics(group_by="state")`
- "Show deduction patterns for Corporations"
  → `get_statistics(group_by="deduction_type", taxpayer_type="Corporation")`
- "Analyze income sources in California"
  → `get_statistics(group_by="income_source", state="CA")`

---

### Function 3: `compare_taxpayer_types`
**Purpose:** Compare all taxpayer types side-by-side

```python
compare_taxpayer_types() -> List[Dict]
```

**Returns statistics for each taxpayer type:**
- Transaction count
- Average income, deductions, taxable income
- Average tax rate (%)
- Average tax owed
- Min/max income

**Example Queries:**
- "Compare tax rates across taxpayer types"
- "Which taxpayer type pays the most tax on average?"
- "Show me statistics for all entity types"

---

### Function 4: `get_top_transactions`
**Purpose:** Get highest/lowest transactions by a metric

```python
get_top_transactions(
    order_by: str = "income",              # "income", "tax_owed", "tax_rate", "deductions", "taxable_income"
    limit: int = 10,                       # Number of results
    ascending: bool = False                # False = highest first, True = lowest first
) -> List[Dict]
```

**Example Queries:**
- "Show the 10 highest income transactions"
  → `get_top_transactions(order_by="income", limit=10)`
- "Find transactions with lowest tax rates"
  → `get_top_transactions(order_by="tax_rate", limit=10, ascending=True)`
- "Top 20 transactions by tax owed"
  → `get_top_transactions(order_by="tax_owed", limit=20)`

---

### Function 5: `analyze_deductions`
**Purpose:** Analyze deduction patterns and usage

```python
analyze_deductions(
    taxpayer_type: Optional[str] = None,   # Optional filter
    income_source: Optional[str] = None    # Optional filter
) -> List[Dict]
```

**Returns for each deduction type:**
- Usage count
- Average deduction amount
- Total deductions
- Average deduction as % of income

**Example Queries:**
- "What deductions do Corporations use most?"
  → `analyze_deductions(taxpayer_type="Corporation")`
- "Analyze deductions for Salary income"
  → `analyze_deductions(income_source="Salary")`
- "Show all deduction patterns"
  → `analyze_deductions()`

---

### Function 6: `compare_states`
**Purpose:** Compare tax statistics across all states

```python
compare_states() -> List[Dict]
```

**Returns for each state:**
- Transaction count
- Average income
- Average tax rate (%)
- Average tax owed
- Total tax collected

**Example Queries:**
- "Which state has the highest average tax rate?"
- "Compare tax collection by state"
- "Show state-by-state tax statistics"

---

### Function 7: `analyze_income_sources`
**Purpose:** Analyze income patterns by source

```python
analyze_income_sources(
    taxpayer_type: Optional[str] = None    # Optional filter
) -> List[Dict]
```

**Returns for each income source:**
- Transaction count
- Average income
- Total income
- Average tax rate (%)

**Example Queries:**
- "What income sources do Individuals use?"
  → `analyze_income_sources(taxpayer_type="Individual")`
- "Compare income by source"
  → `analyze_income_sources()`
- "Which income source has highest tax rates?"
  → `analyze_income_sources()`

---

### Function 8: `get_filter_options`
**Purpose:** Get all available values for filters

```python
get_filter_options() -> Dict[str, List]
```

**Returns:**
```json
{
  "taxpayer_types": ["Corporation", "Individual", ...],
  "income_sources": ["Business Income", "Capital Gains", ...],
  "deduction_types": ["Business Expenses", ...],
  "states": ["CA", "FL", ...],
  "tax_years": [2019, 2020, 2021, 2022, 2023]
}
```

**Example Queries:**
- "What taxpayer types are available?"
- "Show me all possible filter values"
- "What states are in the database?"

---

### Function 9: `search_transactions`
**Purpose:** Flexible search across multiple fields

```python
search_transactions(
    search_query: str,                     # Search term
    limit: int = 10                        # Max results
) -> List[Dict]
```

**Searches in:**
- taxpayer_type
- income_source
- deduction_type
- state

**Example Queries:**
- "Find anything related to California"
  → `search_transactions(search_query="California")`
- "Search for mortgage"
  → `search_transactions(search_query="Mortgage")`

---

## 📊 Sample SQL Queries

### Query 1: Find high-income Corporations in NY
```sql
SELECT * FROM tax_transactions
WHERE taxpayer_type = 'Corporation'
  AND state = 'NY'
  AND income > 800000
ORDER BY income DESC
LIMIT 10;
```

### Query 2: Average tax rate by state
```sql
SELECT 
    state,
    COUNT(*) as count,
    ROUND(AVG(tax_rate) * 100, 2) as avg_tax_rate_percent,
    ROUND(AVG(tax_owed), 2) as avg_tax_owed
FROM tax_transactions
GROUP BY state
ORDER BY avg_tax_rate_percent DESC;
```

### Query 3: Most used deductions by taxpayer type
```sql
SELECT 
    taxpayer_type,
    deduction_type,
    COUNT(*) as usage_count
FROM tax_transactions
GROUP BY taxpayer_type, deduction_type
ORDER BY taxpayer_type, usage_count DESC;
```

### Query 4: Income source analysis
```sql
SELECT 
    income_source,
    COUNT(*) as transaction_count,
    ROUND(AVG(income), 2) as avg_income,
    ROUND(SUM(income), 2) as total_income
FROM tax_transactions
GROUP BY income_source
ORDER BY total_income DESC;
```

---

## 🎯 Query Strategy for LLM

### When user asks about:

**1. Specific transactions** → Use `get_transactions()`
- "Show me transactions for..."
- "Find records where..."
- "Get examples of..."

**2. Comparisons/Statistics** → Use `get_statistics()` or comparison functions
- "Compare..."
- "What's the average..."
- "How do X and Y differ..."

**3. Rankings/Top results** → Use `get_top_transactions()`
- "Highest..."
- "Lowest..."
- "Top 10..."

**4. Patterns/Trends** → Use analysis functions
- "What deductions do..."
- "Income patterns for..."
- "Tax trends..."

**5. General exploration** → Start with `get_filter_options()`
- "What's available..."
- "Show me options..."
- "What data do you have..."

---

## ✅ Database Status

- **Created:** February 23, 2026
- **Last Updated:** February 23, 2026
- **Data Quality:** ✅ Validated (no nulls, calculations verified)
- **Query Performance:** ✅ Optimized with indexes
- **LLM Ready:** ✅ 9 query functions available

---

## 🚀 Usage in LLM System

```python
from backend.database.query_tools import TaxDatabaseTools, TOOL_DEFINITIONS

# Initialize tools
db_tools = TaxDatabaseTools()

# LLM can call these functions:
# 1. db_tools.get_transactions(taxpayer_type="Corporation", state="CA")
# 2. db_tools.get_statistics(group_by="state")
# 3. db_tools.compare_taxpayer_types()
# ... and so on

# Tool definitions for LLM function calling are in TOOL_DEFINITIONS
```

**Next Steps:**
1. ✅ SQLite database created and populated
2. ✅ Query tools implemented for LLM
3. ⏳ Integrate with chatbot API
4. ⏳ Add to hybrid search system
5. ⏳ Test with real queries
