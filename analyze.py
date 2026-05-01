#!/usr/bin/env python3

import pandas as pd
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List
import sys


def safe_load_csv(file_path: Path) -> pd.DataFrame:
    try:
        df = pd.read_csv(file_path)
        if df.empty:
            raise pd.errors.EmptyDataError(f"File {file_path} is empty")
        return df
    except FileNotFoundError:
        print(f"Error: File {file_path} not found")
        sys.exit(1)
    except pd.errors.EmptyDataError:
        print(f"Error: File {file_path} is empty")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        sys.exit(1)


def merge_data(customers_df: pd.DataFrame, orders_df: pd.DataFrame, products_df: pd.DataFrame) -> Dict:
    print("Merging datasets...")
    
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'], errors='coerce')
    
    orders_with_customers = orders_df.merge(
        customers_df[['customer_id', 'name', 'region']],
        on='customer_id',
        how='left'
    )
    
    missing_customers = orders_with_customers['name'].isna().sum()
    print(f"Orders with missing customer info: {missing_customers}")
    
    full_data = orders_with_customers.merge(
        products_df,
        left_on='product',
        right_on='product_name',
        how='left'
    )
    
    missing_products = full_data['category'].isna().sum()
    print(f"Orders with missing product info: {missing_products}")
    
    return {
        'full_data': full_data,
        'missing_customers': missing_customers,
        'missing_products': missing_products
    }


def generate_monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    print("Generating monthly revenue report...")
    
    completed_orders = df[df['status'] == 'completed'].copy()
    
    monthly_revenue = completed_orders.groupby('order_year_month')['amount'].agg([
        'sum', 'count'
    ]).reset_index()
    monthly_revenue.columns = ['order_year_month', 'total_revenue', 'order_count']
    monthly_revenue = monthly_revenue.sort_values('order_year_month')
    
    return monthly_revenue


def generate_top_customers(df: pd.DataFrame) -> pd.DataFrame:
    print("Generating top customers report...")
    
    customer_spend = df.groupby(['customer_id', 'name', 'region'])['amount'].sum().reset_index()
    customer_spend = customer_spend.sort_values('amount', ascending=False)
    
    top_customers = customer_spend.head(10).copy()
    top_customers.columns = ['customer_id', 'name', 'region', 'total_spend']
    
    current_date = datetime.now()
    cutoff_date = current_date - timedelta(days=90)
    
    last_completed = df[df['status'] == 'completed'].groupby('customer_id')['order_date'].max().reset_index()
    last_completed['churned'] = last_completed['order_date'] < cutoff_date
    
    top_customers = top_customers.merge(
        last_completed[['customer_id', 'churned']],
        on='customer_id',
        how='left'
    )
    top_customers['churned'] = top_customers['churned'].fillna(True)
    
    return top_customers


def generate_category_performance(df: pd.DataFrame) -> pd.DataFrame:
    print("Generating category performance report...")
    
    completed_orders = df[df['status'] == 'completed'].copy()
    
    category_stats = completed_orders.groupby('category').agg({
        'amount': ['sum', 'mean', 'count'],
        'order_id': 'count'
    }).reset_index()
    
    category_stats.columns = ['category', 'total_revenue', 'avg_order_value', 'order_count_alt', 'order_count']
    
    category_performance = category_stats[['category', 'total_revenue', 'avg_order_value', 'order_count']]
    category_performance = category_performance.sort_values('total_revenue', ascending=False)
    
    return category_performance


def generate_regional_analysis(df: pd.DataFrame) -> pd.DataFrame:
    print("Generating regional analysis report...")
    
    customer_count = df.groupby('region')['customer_id'].nunique().reset_index()
    customer_count.columns = ['region', 'customer_count']
    
    order_stats = df.groupby('region').agg({
        'order_id': 'count',
        'amount': 'sum'
    }).reset_index()
    order_stats.columns = ['region', 'order_count', 'total_revenue']
    
    regional_analysis = customer_count.merge(order_stats, on='region', how='outer')
    
    regional_analysis['avg_revenue_per_customer'] = (
        regional_analysis['total_revenue'] / regional_analysis['customer_count']
    ).round(2)
    
    regional_analysis = regional_analysis.fillna(0)
    
    return regional_analysis.sort_values('total_revenue', ascending=False)


def save_reports(reports: Dict, output_path: Path):
    print(f"\nSaving reports to {output_path}...")
    
    reports_config = {
        'monthly_revenue': 'monthly_revenue.csv',
        'top_customers': 'top_customers.csv',
        'category_performance': 'category_performance.csv',
        'regional_analysis': 'regional_analysis.csv'
    }
    
    for report_name, filename in reports_config.items():
        if report_name in reports:
            reports[report_name].to_csv(output_path / filename, index=False)
            print(f"Saved: {filename}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--customers', type=str, default='data/processed/customers_clean.csv',
                       help='Path to customers CSV file')
    parser.add_argument('--orders', type=str, default='data/processed/orders_clean.csv',
                       help='Path to orders CSV file')
    parser.add_argument('--products', type=str, default='data/raw/products.csv',
                       help='Path to products CSV file')
    parser.add_argument('--output', type=str, default='data/processed',
                       help='Output directory for reports')
    
    args = parser.parse_args()
    
    base_path = Path(__file__).parent
    customers_path = base_path / args.customers
    orders_path = base_path / args.orders
    products_path = base_path / args.products
    output_path = base_path / args.output
    
    output_path.mkdir(exist_ok=True)
    
    try:
        print("Loading cleaned data...")
        customers_df = safe_load_csv(customers_path)
        orders_df = safe_load_csv(orders_path)
        products_df = safe_load_csv(products_path)
        
        print(f"Loaded {len(customers_df)} customers, {len(orders_df)} orders, {len(products_df)} products")
        
        merge_results = merge_data(customers_df, orders_df, products_df)
        full_data = merge_results['full_data']
        
        print(f"Merged dataset: {len(full_data)} records")
        
        reports = {
            'monthly_revenue': generate_monthly_revenue(full_data),
            'top_customers': generate_top_customers(full_data),
            'category_performance': generate_category_performance(full_data),
            'regional_analysis': generate_regional_analysis(full_data)
        }
        
        save_reports(reports, output_path)
        
        print(f"\nAnalysis Summary:")
        print(f"- Missing customers: {merge_results['missing_customers']}")
        print(f"- Missing products: {merge_results['missing_products']}")
        print(f"- Total records analyzed: {len(full_data)}")
        print(f"- Reports generated: {len(reports)}")
        
    except Exception as e:
        print(f"Error during analysis: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
