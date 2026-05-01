#!/usr/bin/env python3

import pandas as pd
from pathlib import Path
import re
from typing import Tuple


def validate_email(email: str) -> bool:
    if pd.isna(email) or not isinstance(email, str):
        return False
    email = str(email).strip()
    parts = email.split('@')
    if len(parts) != 2:
        return False
    local, domain = parts
    return len(local) > 0 and '.' in domain and len(domain) > 0


def parse_date(date_str, formats=None):
    if pd.isna(date_str):
        return pd.NaT
    
    if formats is None:
        formats = ['%Y-%m-%d', '%m-%d-%Y', '%d/%m/%Y']
    
    for fmt in formats:
        try:
            return pd.to_datetime(date_str, format=fmt)
        except (ValueError, TypeError):
            continue
    
    return pd.NaT


def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    print("Cleaning customers data...")
    print(f"Initial rows: {len(df)}")
    
    df = df.copy()
    
    df['signup_date'] = pd.to_datetime(df['signup_date'], errors='coerce')
    df = df.sort_values('signup_date', na_position='last')
    df = df.drop_duplicates(subset=['customer_id'], keep='last')
    
    df['email'] = df['email'].astype(str).str.lower()
    
    df['is_valid_email'] = df['email'].apply(validate_email)
    
    df['signup_date'] = df['signup_date'].dt.strftime('%Y-%m-%d')
    df['signup_date'] = pd.to_datetime(df['signup_date'], errors='coerce')
    
    df['name'] = df['name'].astype(str).str.strip()
    df['region'] = df['region'].astype(str).str.strip()
    
    df['region'] = df['region'].replace('nan', 'Unknown')
    df['region'] = df['region'].replace('', 'Unknown')
    df.loc[df['region'].isna(), 'region'] = 'Unknown'
    
    print(f"Final rows: {len(df)}")
    print(f"Duplicates removed: {len(df) - len(df.drop_duplicates(subset=['customer_id']))}")
    
    return df


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    print("\nCleaning orders data...")
    print(f"Initial rows: {len(df)}")
    
    df = df.copy()
    
    df['order_date'] = df['order_date'].apply(parse_date)
    
    initial_rows = len(df)
    df = df.dropna(subset=['order_id', 'customer_id'], how='all')
    print(f"Rows dropped (null order_id and customer_id): {initial_rows - len(df)}")
    
    median_by_product = df.groupby('product')['amount'].median()
    df['amount'] = df.apply(
        lambda row: median_by_product.get(row['product'], df['amount'].median()) 
        if pd.isna(row['amount']) else row['amount'],
        axis=1
    )
    
    status_mapping = {
        'done': 'completed',
        'canceled': 'cancelled',
        'cancelled': 'cancelled',
        'completed': 'completed',
        'pending': 'pending',
        'refunded': 'refunded'
    }
    
    df['status'] = df['status'].astype(str).str.lower().str.strip()
    df['status'] = df['status'].map(status_mapping)
    df['status'] = df['status'].fillna('pending')
    
    df['order_year_month'] = df['order_date'].dt.strftime('%Y-%m')
    
    print(f"Final rows: {len(df)}")
    
    return df


def print_data_info(df: pd.DataFrame, name: str, before: bool = True):
    print(f"\n{name} Data Info ({'Before' if before else 'After'} Cleaning):")
    print(f"Rows: {len(df)}")
    print(f"Null counts:")
    print(df.isnull().sum())
    if before:
        print(f"Duplicates: {df.duplicated().sum()}")


def main():
    base_path = Path(__file__).parent
    raw_path = base_path / "data" / "raw"
    processed_path = base_path / "data" / "processed"
    
    processed_path.mkdir(exist_ok=True)
    
    try:
        print("Loading raw data...")
        customers_df = pd.read_csv(raw_path / "customers.csv")
        orders_df = pd.read_csv(raw_path / "orders.csv")
        
        print_data_info(customers_df, "Customers", before=True)
        print_data_info(orders_df, "Orders", before=True)
        
        customers_clean = clean_customers(customers_df)
        orders_clean = clean_orders(orders_df)
        
        print_data_info(customers_clean, "Customers", before=False)
        print_data_info(orders_clean, "Orders", before=False)
        
        customers_clean.to_csv(processed_path / "customers_clean.csv", index=False)
        orders_clean.to_csv(processed_path / "orders_clean.csv", index=False)
        
        print(f"\nCleaned data saved to {processed_path}")
        print("Files created:")
        print("- customers_clean.csv")
        print("- orders_clean.csv")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Make sure raw data files exist in data/raw/ directory")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
