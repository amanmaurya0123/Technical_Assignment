
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd
from pathlib import Path
import sys
from typing import List, Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Data Analytics API",
    description="API for serving customer and order analytics data",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_PATH = Path(__file__).parent.parent
DATA_PATH = BASE_PATH / "data" / "processed"

def safe_load_csv(filename: str) -> pd.DataFrame:
    file_path = DATA_PATH / filename
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        raise HTTPException(status_code=404, detail=f"Data file {filename} not found")
    try:
        df = pd.read_csv(file_path)
        if df.empty:
            logger.warning(f"Empty file: {file_path}")
        return df
    except Exception as e:
        logger.error(f"Error loading {filename}: {e}")
        raise HTTPException(status_code=500, detail=f"Error loading data file {filename}")

def dataframe_to_dict(df: pd.DataFrame) -> List[Dict[str, Any]]:
    return df.to_dict(orient='records')

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Data Analytics API is running"}

@app.get("/api/revenue")
async def get_monthly_revenue():
    try:
        df = safe_load_csv("monthly_revenue.csv")
        return dataframe_to_dict(df)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting revenue data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/top-customers")
async def get_top_customers():
    try:
        df = safe_load_csv("top_customers.csv")
        if 'churned' in df.columns:
            df['churned'] = df['churned'].astype(bool)
        return dataframe_to_dict(df)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting top customers data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/categories")
async def get_category_performance():
    try:
        df = safe_load_csv("category_performance.csv")
        return dataframe_to_dict(df)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting category data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/regions")
async def get_regional_analysis():
    try:
        df = safe_load_csv("regional_analysis.csv")
        return dataframe_to_dict(df)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting regional data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/summary")
async def get_summary_stats():
    try:
        revenue_df = safe_load_csv("monthly_revenue.csv")
        customers_df = safe_load_csv("top_customers.csv")
        categories_df = safe_load_csv("category_performance.csv")
        regions_df = safe_load_csv("regional_analysis.csv")
        summary = {
            "total_revenue": float(revenue_df['total_revenue'].sum()) if 'total_revenue' in revenue_df.columns else 0,
            "total_orders": int(revenue_df['order_count'].sum()) if 'order_count' in revenue_df.columns else 0,
            "top_customer": customers_df.iloc[0].to_dict() if not customers_df.empty else None,
            "top_category": categories_df.iloc[0].to_dict() if not categories_df.empty else None,
            "top_region": regions_df.iloc[0].to_dict() if not regions_df.empty else None,
            "months_analyzed": len(revenue_df),
            "customers_analyzed": len(customers_df),
            "categories_analyzed": len(categories_df),
            "regions_analyzed": len(regions_df)
        }
        return summary
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting summary stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Resource not found"}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    required_files = [
        "monthly_revenue.csv",
        "top_customers.csv", 
        "category_performance.csv",
        "regional_analysis.csv"
    ]
    
    missing_files = []
    for file in required_files:
        if not (DATA_PATH / file).exists():
            missing_files.append(file)
    
    if missing_files:
        logger.error(f"Missing data files: {missing_files}")
        logger.error("Please run the data pipeline first: python clean_data.py && python analyze.py")
        sys.exit(1)
    
    logger.info("Starting FastAPI server...")
    logger.info(f"Data directory: {DATA_PATH}")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
