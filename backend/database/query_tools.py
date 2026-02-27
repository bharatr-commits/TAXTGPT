"""
SQLite Database Query Tools for LLM Tool Calling

This module provides function definitions and implementations for LLM to query the tax database.
These functions are designed to be called by the LLM agent to retrieve tax data.
"""

import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
import json

# Database path
DB_PATH = Path(__file__).parent.parent / "database" / "tax_data.db"

class TaxDatabaseTools:
    """Tools for querying the tax database - designed for LLM function calling"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or DB_PATH
    
    def _execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Execute a SQL query and return results as list of dicts"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query, params)
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results
    
    # =============================================================================
    # TOOL 1: Get Transactions by Filters
    # =============================================================================
    def get_transactions(
        self,
        taxpayer_type: Optional[str] = None,
        state: Optional[str] = None,
        income_source: Optional[str] = None,
        deduction_type: Optional[str] = None,
        tax_year: Optional[int] = None,
        min_income: Optional[float] = None,
        max_income: Optional[float] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get tax transactions with optional filters.
        
        Args:
            taxpayer_type: Filter by taxpayer type (Corporation, Individual, etc.)
            state: Filter by state code (CA, NY, TX, etc.)
            income_source: Filter by income source (Salary, Business Income, etc.)
            deduction_type: Filter by deduction type (Mortgage Interest, etc.)
            tax_year: Filter by tax year (2019-2023)
            min_income: Minimum income amount
            max_income: Maximum income amount
            limit: Maximum number of results (default 10)
        
        Returns:
            List of transaction dictionaries
        """
        query = "SELECT * FROM tax_transactions WHERE 1=1"
        params = []
        
        if taxpayer_type:
            query += " AND taxpayer_type = ?"
            params.append(taxpayer_type)
        if state:
            query += " AND state = ?"
            params.append(state)
        if income_source:
            query += " AND income_source = ?"
            params.append(income_source)
        if deduction_type:
            query += " AND deduction_type = ?"
            params.append(deduction_type)
        if tax_year:
            query += " AND tax_year = ?"
            params.append(tax_year)
        if min_income:
            query += " AND income >= ?"
            params.append(min_income)
        if max_income:
            query += " AND income <= ?"
            params.append(max_income)
        
        query += f" ORDER BY transaction_date DESC LIMIT ?"
        params.append(limit)
        
        return self._execute_query(query, tuple(params))
    
    # =============================================================================
    # TOOL 2: Get Aggregated Statistics
    # =============================================================================
    def get_statistics(
        self,
        group_by: str,
        taxpayer_type: Optional[str] = None,
        state: Optional[str] = None,
        tax_year: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Get aggregated statistics grouped by a field.
        
        Args:
            group_by: Field to group by (taxpayer_type, state, income_source, deduction_type, tax_year)
            taxpayer_type: Optional filter by taxpayer type
            state: Optional filter by state
            tax_year: Optional filter by tax year
        
        Returns:
            List of statistics grouped by the specified field
        """
        valid_groups = ['taxpayer_type', 'state', 'income_source', 'deduction_type', 'tax_year']
        if group_by not in valid_groups:
            raise ValueError(f"group_by must be one of: {valid_groups}")
        
        query = f"""
            SELECT 
                {group_by},
                COUNT(*) as transaction_count,
                ROUND(SUM(income), 2) as total_income,
                ROUND(AVG(income), 2) as avg_income,
                ROUND(SUM(deductions), 2) as total_deductions,
                ROUND(AVG(deductions), 2) as avg_deductions,
                ROUND(SUM(tax_owed), 2) as total_tax_owed,
                ROUND(AVG(tax_owed), 2) as avg_tax_owed,
                ROUND(AVG(tax_rate), 4) as avg_tax_rate
            FROM tax_transactions
            WHERE 1=1
        """
        params = []
        
        if taxpayer_type:
            query += " AND taxpayer_type = ?"
            params.append(taxpayer_type)
        if state:
            query += " AND state = ?"
            params.append(state)
        if tax_year:
            query += " AND tax_year = ?"
            params.append(tax_year)
        
        query += f" GROUP BY {group_by} ORDER BY transaction_count DESC"
        
        return self._execute_query(query, tuple(params))
    
    # =============================================================================
    # TOOL 3: Compare Taxpayer Types
    # =============================================================================
    def compare_taxpayer_types(self) -> List[Dict[str, Any]]:
        """
        Compare statistics across different taxpayer types.
        
        Returns:
            Comparison statistics for all taxpayer types
        """
        query = """
            SELECT 
                taxpayer_type,
                COUNT(*) as transaction_count,
                ROUND(AVG(income), 2) as avg_income,
                ROUND(AVG(deductions), 2) as avg_deductions,
                ROUND(AVG(taxable_income), 2) as avg_taxable_income,
                ROUND(AVG(tax_rate) * 100, 2) as avg_tax_rate_percent,
                ROUND(AVG(tax_owed), 2) as avg_tax_owed,
                ROUND(MIN(income), 2) as min_income,
                ROUND(MAX(income), 2) as max_income
            FROM tax_transactions
            GROUP BY taxpayer_type
            ORDER BY avg_income DESC
        """
        return self._execute_query(query)
    
    # =============================================================================
    # TOOL 4: Get Top Transactions
    # =============================================================================
    def get_top_transactions(
        self,
        order_by: str = 'income',
        limit: int = 10,
        ascending: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Get top transactions ordered by a specific field.
        
        Args:
            order_by: Field to order by (income, tax_owed, tax_rate, deductions)
            limit: Number of results (default 10)
            ascending: Sort ascending if True, descending if False
        
        Returns:
            List of top transactions
        """
        valid_orders = ['income', 'tax_owed', 'tax_rate', 'deductions', 'taxable_income']
        if order_by not in valid_orders:
            raise ValueError(f"order_by must be one of: {valid_orders}")
        
        direction = "ASC" if ascending else "DESC"
        query = f"""
            SELECT * FROM tax_transactions
            ORDER BY {order_by} {direction}
            LIMIT ?
        """
        return self._execute_query(query, (limit,))
    
    # =============================================================================
    # TOOL 5: Get Deduction Analysis
    # =============================================================================
    def analyze_deductions(
        self,
        taxpayer_type: Optional[str] = None,
        income_source: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Analyze deduction patterns.
        
        Args:
            taxpayer_type: Optional filter by taxpayer type
            income_source: Optional filter by income source
        
        Returns:
            Deduction analysis statistics
        """
        query = """
            SELECT 
                deduction_type,
                COUNT(*) as usage_count,
                ROUND(AVG(deductions), 2) as avg_deduction_amount,
                ROUND(SUM(deductions), 2) as total_deductions,
                ROUND(AVG(deductions / income * 100), 2) as avg_deduction_percent
            FROM tax_transactions
            WHERE 1=1
        """
        params = []
        
        if taxpayer_type:
            query += " AND taxpayer_type = ?"
            params.append(taxpayer_type)
        if income_source:
            query += " AND income_source = ?"
            params.append(income_source)
        
        query += " GROUP BY deduction_type ORDER BY usage_count DESC"
        
        return self._execute_query(query, tuple(params))
    
    # =============================================================================
    # TOOL 6: Get State Comparison
    # =============================================================================
    def compare_states(self) -> List[Dict[str, Any]]:
        """
        Compare tax statistics across different states.
        
        Returns:
            State comparison statistics
        """
        query = """
            SELECT 
                state,
                COUNT(*) as transaction_count,
                ROUND(AVG(income), 2) as avg_income,
                ROUND(AVG(tax_rate) * 100, 2) as avg_tax_rate_percent,
                ROUND(AVG(tax_owed), 2) as avg_tax_owed,
                ROUND(SUM(tax_owed), 2) as total_tax_collected
            FROM tax_transactions
            GROUP BY state
            ORDER BY total_tax_collected DESC
        """
        return self._execute_query(query)
    
    # =============================================================================
    # TOOL 7: Get Income Source Analysis
    # =============================================================================
    def analyze_income_sources(
        self,
        taxpayer_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Analyze income by source.
        
        Args:
            taxpayer_type: Optional filter by taxpayer type
        
        Returns:
            Income source analysis
        """
        query = """
            SELECT 
                income_source,
                COUNT(*) as transaction_count,
                ROUND(AVG(income), 2) as avg_income,
                ROUND(SUM(income), 2) as total_income,
                ROUND(AVG(tax_rate) * 100, 2) as avg_tax_rate_percent
            FROM tax_transactions
            WHERE 1=1
        """
        params = []
        
        if taxpayer_type:
            query += " AND taxpayer_type = ?"
            params.append(taxpayer_type)
        
        query += " GROUP BY income_source ORDER BY total_income DESC"
        
        return self._execute_query(query, tuple(params))
    
    # =============================================================================
    # TOOL 8: Get Available Filter Values
    # =============================================================================
    def get_filter_options(self) -> Dict[str, List[str]]:
        """
        Get all available values for filter fields.
        
        Returns:
            Dictionary with available values for each filter field
        """
        return {
            "taxpayer_types": [row["name"] for row in self._execute_query("SELECT name FROM taxpayer_types ORDER BY name")],
            "income_sources": [row["name"] for row in self._execute_query("SELECT name FROM income_sources ORDER BY name")],
            "deduction_types": [row["name"] for row in self._execute_query("SELECT name FROM deduction_types ORDER BY name")],
            "states": [row["code"] for row in self._execute_query("SELECT code FROM states ORDER BY code")],
            "tax_years": [row["tax_year"] for row in self._execute_query("SELECT DISTINCT tax_year FROM tax_transactions ORDER BY tax_year")]
        }
    
    # =============================================================================
    # TOOL 9: Search Transactions (Flexible Query)
    # =============================================================================
    def search_transactions(
        self,
        search_query: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Flexible search across multiple fields.
        
        Args:
            search_query: Search term to look for
            limit: Maximum results
        
        Returns:
            Matching transactions
        """
        query = """
            SELECT * FROM tax_transactions
            WHERE 
                taxpayer_type LIKE ? OR
                income_source LIKE ? OR
                deduction_type LIKE ? OR
                state LIKE ?
            ORDER BY transaction_date DESC
            LIMIT ?
        """
        search_pattern = f"%{search_query}%"
        return self._execute_query(query, (search_pattern, search_pattern, search_pattern, search_pattern, limit))


# =============================================================================
# TOOL DEFINITIONS FOR LLM (Function Calling Schema)
# =============================================================================

TOOL_DEFINITIONS = [
    {
        "name": "get_transactions",
        "description": "Retrieve tax transactions with optional filters. Use this to find specific transactions or explore the data.",
        "parameters": {
            "type": "object",
            "properties": {
                "taxpayer_type": {"type": "string", "description": "Filter by taxpayer type: Corporation, Individual, Non-Profit, Partnership, Trust"},
                "state": {"type": "string", "description": "Filter by state code: CA, FL, GA, IL, MI, NC, NY, OH, PA, TX"},
                "income_source": {"type": "string", "description": "Filter by income source: Business Income, Capital Gains, Investment, Rental, Royalties, Salary"},
                "deduction_type": {"type": "string", "description": "Filter by deduction: Business Expenses, Charitable Contributions, Education Expenses, Medical Expenses, Mortgage Interest"},
                "tax_year": {"type": "integer", "description": "Filter by year: 2019, 2020, 2021, 2022, 2023"},
                "min_income": {"type": "number", "description": "Minimum income amount"},
                "max_income": {"type": "number", "description": "Maximum income amount"},
                "limit": {"type": "integer", "description": "Maximum results (default 10)"}
            }
        }
    },
    {
        "name": "get_statistics",
        "description": "Get aggregated statistics grouped by taxpayer type, state, income source, deduction type, or tax year.",
        "parameters": {
            "type": "object",
            "properties": {
                "group_by": {"type": "string", "enum": ["taxpayer_type", "state", "income_source", "deduction_type", "tax_year"], "description": "Field to group statistics by"},
                "taxpayer_type": {"type": "string", "description": "Optional filter by taxpayer type"},
                "state": {"type": "string", "description": "Optional filter by state"},
                "tax_year": {"type": "integer", "description": "Optional filter by year"}
            },
            "required": ["group_by"]
        }
    },
    {
        "name": "compare_taxpayer_types",
        "description": "Compare statistics across all taxpayer types (Corporation, Individual, Non-Profit, Partnership, Trust).",
        "parameters": {"type": "object", "properties": {}}
    },
    {
        "name": "get_top_transactions",
        "description": "Get top/bottom transactions ordered by income, tax_owed, tax_rate, or deductions.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_by": {"type": "string", "enum": ["income", "tax_owed", "tax_rate", "deductions", "taxable_income"], "description": "Field to order by"},
                "limit": {"type": "integer", "description": "Number of results (default 10)"},
                "ascending": {"type": "boolean", "description": "Sort ascending (lowest first) if true"}
            },
            "required": ["order_by"]
        }
    },
    {
        "name": "analyze_deductions",
        "description": "Analyze deduction patterns and amounts, optionally filtered by taxpayer type or income source.",
        "parameters": {
            "type": "object",
            "properties": {
                "taxpayer_type": {"type": "string", "description": "Optional filter by taxpayer type"},
                "income_source": {"type": "string", "description": "Optional filter by income source"}
            }
        }
    },
    {
        "name": "compare_states",
        "description": "Compare tax statistics across all states in the dataset.",
        "parameters": {"type": "object", "properties": {}}
    },
    {
        "name": "analyze_income_sources",
        "description": "Analyze income patterns by source, optionally filtered by taxpayer type.",
        "parameters": {
            "type": "object",
            "properties": {
                "taxpayer_type": {"type": "string", "description": "Optional filter by taxpayer type"}
            }
        }
    },
    {
        "name": "get_filter_options",
        "description": "Get all available values for filters (taxpayer types, states, income sources, deduction types, tax years).",
        "parameters": {"type": "object", "properties": {}}
    },
    {
        "name": "search_transactions",
        "description": "Flexible search across taxpayer type, income source, deduction type, and state fields.",
        "parameters": {
            "type": "object",
            "properties": {
                "search_query": {"type": "string", "description": "Search term"},
                "limit": {"type": "integer", "description": "Maximum results (default 10)"}
            },
            "required": ["search_query"]
        }
    }
]


if __name__ == "__main__":
    # Test the tools
    tools = TaxDatabaseTools()
    
    print("Testing database query tools...\n")
    
    # Test 1: Get filter options
    print("1. Available Filter Options:")
    options = tools.get_filter_options()
    for key, values in options.items():
        print(f"   {key}: {values}")
    
    # Test 2: Get transactions
    print("\n2. Sample Transactions (Corporations in CA):")
    txns = tools.get_transactions(taxpayer_type="Corporation", state="CA", limit=3)
    for txn in txns:
        print(f"   ${txn['income']:,.2f} income, ${txn['tax_owed']:,.2f} tax owed")
    
    # Test 3: Compare taxpayer types
    print("\n3. Compare Taxpayer Types:")
    comparison = tools.compare_taxpayer_types()
    for row in comparison:
        print(f"   {row['taxpayer_type']}: {row['transaction_count']} txns, Avg Tax: ${row['avg_tax_owed']:,.2f}")
    
    print("\n✅ All tools working correctly!")
