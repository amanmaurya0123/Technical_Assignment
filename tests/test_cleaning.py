#!/usr/bin/env python3
"""
Test cases for data cleaning functions in clean_data.py
"""

import pytest
import pandas as pd
import sys
from pathlib import Path

# Add parent directory to path to import clean_data functions
sys.path.append(str(Path(__file__).parent.parent))

from clean_data import validate_email, parse_date, clean_customers, clean_orders


class TestEmailValidation:
    """Test email validation function."""
    
    def test_valid_emails(self):
        """Test valid email formats."""
        assert validate_email("test@example.com") == True
        assert validate_email("user.name@domain.org") == True
        assert validate_email("user+tag@company.co.uk") == True
        assert validate_email("simple@domain.com") == True
    
    def test_invalid_emails(self):
        """Test invalid email formats."""
        assert validate_email("") == False
        assert validate_email("invalid-email") == False
        assert validate_email("@domain.com") == False
        assert validate_email("user@") == False
        assert validate_email("user@domain") == False
        assert validate_email("user domain.com") == False
    
    def test_edge_cases(self):
        """Test edge cases for email validation."""
        assert validate_email(None) == False
        assert validate_email(pd.NaT) == False
        assert validate_email(123) == False
        assert validate_email("   test@example.com   ") == True
        assert validate_email("TEST@EXAMPLE.COM") == True


class TestDateParsing:
    """Test date parsing function."""
    
    def test_valid_dates(self):
        """Test valid date formats."""
        assert parse_date("2023-01-15").strftime("%Y-%m-%d") == "2023-01-15"
        assert parse_date("15/02/2023").strftime("%Y-%m-%d") == "2023-02-15"
        assert parse_date("03-10-2023").strftime("%Y-%m-%d") == "2023-03-10"
    
    def test_invalid_dates(self):
        """Test invalid date formats."""
        assert pd.isna(parse_date("invalid-date"))
        assert pd.isna(parse_date("32/01/2023"))
        assert pd.isna(parse_date("01/13/2023"))
        assert pd.isna(parse_date(""))
        assert pd.isna(parse_date(None))
    
    def test_edge_cases(self):
        """Test edge cases for date parsing."""
        assert pd.isna(parse_date(pd.NaT))
        assert parse_date("2023-01-01").strftime("%Y-%m-%d") == "2023-01-01"
        assert parse_date("01/01/2023").strftime("%Y-%m-%d") == "2023-01-01"


class TestCustomerCleaning:
    """Test customer data cleaning function."""
    
    def test_duplicate_removal(self):
        """Test removal of duplicate customers."""
        data = {
            'customer_id': [1, 2, 1, 3],
            'name': ['John', 'Jane', 'John', 'Bob'],
            'email': ['john@email.com', 'jane@email.com', 'john@email.com', 'bob@email.com'],
            'signup_date': ['2023-01-01', '2023-02-01', '2023-03-01', '2023-04-01'],
            'region': ['North', 'South', 'North', 'East']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_customers(df)
        
        # Should keep latest signup_date for customer_id 1
        assert len(cleaned) == 3
        assert cleaned[cleaned['customer_id'] == 1]['signup_date'].iloc[0].strftime('%Y-%m-%d') == '2023-03-01'
    
    def test_email_lowercasing(self):
        """Test email lowercasing."""
        data = {
            'customer_id': [1, 2],
            'name': ['John', 'Jane'],
            'email': ['JOHN@EMAIL.COM', 'JANE@EMAIL.COM'],
            'signup_date': ['2023-01-01', '2023-02-01'],
            'region': ['North', 'South']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_customers(df)
        
        assert cleaned.iloc[0]['email'] == 'john@email.com'
        assert cleaned.iloc[1]['email'] == 'jane@email.com'
    
    def test_email_validation(self):
        """Test email validation column."""
        data = {
            'customer_id': [1, 2, 3],
            'name': ['John', 'Jane', 'Bob'],
            'email': ['john@email.com', 'invalid-email', 'jane@domain.com'],
            'signup_date': ['2023-01-01', '2023-02-01', '2023-03-01'],
            'region': ['North', 'South', 'East']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_customers(df)
        
        assert cleaned.iloc[0]['is_valid_email'] == True
        assert cleaned.iloc[1]['is_valid_email'] == False
        assert cleaned.iloc[2]['is_valid_email'] == True
    
    def test_whitespace_stripping(self):
        """Test whitespace stripping from name and region."""
        data = {
            'customer_id': [1, 2],
            'name': ['  John Doe  ', '  Jane Smith  '],
            'email': ['john@email.com', 'jane@email.com'],
            'signup_date': ['2023-01-01', '2023-02-01'],
            'region': ['  North  ', '  South  ']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_customers(df)
        
        assert cleaned.iloc[0]['name'] == 'John Doe'
        assert cleaned.iloc[0]['region'] == 'North'
        assert cleaned.iloc[1]['name'] == 'Jane Smith'
        assert cleaned.iloc[1]['region'] == 'South'
    
    def test_missing_region_filling(self):
        """Test filling missing region with 'Unknown'."""
        data = {
            'customer_id': [1, 2, 3],
            'name': ['John', 'Jane', 'Bob'],
            'email': ['john@email.com', 'jane@email.com', 'bob@email.com'],
            'signup_date': ['2023-01-01', '2023-02-01', '2023-03-01'],
            'region': ['North', None, '']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_customers(df)
        
        assert cleaned.iloc[0]['region'] == 'North'
        assert cleaned.iloc[1]['region'] == 'Unknown'
        assert cleaned.iloc[2]['region'] == 'Unknown'


class TestOrderCleaning:
    """Test order data cleaning function."""
    
    def test_date_parsing(self):
        """Test date parsing with multiple formats."""
        data = {
            'order_id': [1, 2, 3],
            'customer_id': [1, 2, 3],
            'product': ['Laptop', 'Phone', 'Tablet'],
            'amount': [1000, 800, 600],
            'status': ['completed', 'pending', 'completed'],
            'order_date': ['2023-01-15', '15/02/2023', '03-10-2023']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_orders(df)
        
        assert cleaned.iloc[0]['order_date'].strftime('%Y-%m-%d') == '2023-01-15'
        assert cleaned.iloc[1]['order_date'].strftime('%Y-%m-%d') == '2023-02-15'
        assert cleaned.iloc[2]['order_date'].strftime('%Y-%m-%d') == '2023-03-10'
    
    def test_null_order_customer_removal(self):
        """Test removal of rows with null order_id and customer_id."""
        data = {
            'order_id': [1, None, None, 4],
            'customer_id': [1, None, 3, None],
            'product': ['Laptop', 'Phone', 'Tablet', 'Monitor'],
            'amount': [1000, 800, 600, 400],
            'status': ['completed', 'pending', 'completed', 'pending'],
            'order_date': ['2023-01-15', '2023-02-15', '2023-03-15', '2023-04-15']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_orders(df)
        
        # Should remove row 1 (both null) but keep rows 2 and 4 (one is not null)
        assert len(cleaned) == 3
        assert cleaned.iloc[0]['order_id'] == 1
        assert cleaned.iloc[1]['customer_id'] == 3
        assert cleaned.iloc[2]['order_id'] == 4
    
    def test_amount_filling(self):
        """Test filling missing amounts with product median."""
        data = {
            'order_id': [1, 2, 3, 4],
            'customer_id': [1, 2, 3, 4],
            'product': ['Laptop', 'Laptop', 'Phone', 'Phone'],
            'amount': [1000, None, 800, None],
            'status': ['completed', 'pending', 'completed', 'pending'],
            'order_date': ['2023-01-15', '2023-02-15', '2023-03-15', '2023-04-15']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_orders(df)
        
        # Fill missing laptop amount with median (1000)
        assert cleaned.iloc[1]['amount'] == 1000
        # Fill missing phone amount with median (800)
        assert cleaned.iloc[3]['amount'] == 800
    
    def test_status_normalization(self):
        """Test status normalization."""
        data = {
            'order_id': [1, 2, 3, 4, 5],
            'customer_id': [1, 2, 3, 4, 5],
            'product': ['Laptop', 'Phone', 'Tablet', 'Monitor', 'Keyboard'],
            'amount': [1000, 800, 600, 400, 200],
            'status': ['done', 'canceled', 'completed', 'pending', 'refunded'],
            'order_date': ['2023-01-15', '2023-02-15', '2023-03-15', '2023-04-15', '2023-05-15']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_orders(df)
        
        assert cleaned.iloc[0]['status'] == 'completed'
        assert cleaned.iloc[1]['status'] == 'cancelled'
        assert cleaned.iloc[2]['status'] == 'completed'
        assert cleaned.iloc[3]['status'] == 'pending'
        assert cleaned.iloc[4]['status'] == 'refunded'
    
    def test_year_month_column(self):
        """Test addition of order_year_month column."""
        data = {
            'order_id': [1, 2],
            'customer_id': [1, 2],
            'product': ['Laptop', 'Phone'],
            'amount': [1000, 800],
            'status': ['completed', 'pending'],
            'order_date': ['2023-01-15', '2023-02-15']
        }
        df = pd.DataFrame(data)
        
        cleaned = clean_orders(df)
        
        assert cleaned.iloc[0]['order_year_month'] == '2023-01'
        assert cleaned.iloc[1]['order_year_month'] == '2023-02'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
