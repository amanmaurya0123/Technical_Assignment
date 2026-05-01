

This project demonstrates a full data engineering workflow:
- **Data Cleaning**: Clean and preprocess raw CSV data using pandas
- **Data Analysis**: Merge datasets and generate analytical reports
- **Backend API**: FastAPI server serving analytical data
- **Frontend Dashboard**: Interactive web dashboard with charts and tables


## Setup Instructions

### 1. Clone/Download the Project

```bash
# If using git
git clone <repository-url>
cd multiplier_AI

# Or download and extract the project files
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
# Install main dependencies
pip install pandas pytest

# Install backend dependencies
pip install -r backend/requirements.txt
```

## Running the Pipeline

### Step 1: Clean the Data

```bash
python clean_data.py
```

This will:
- Clean customers.csv and orders.csv
- Remove duplicates and validate data
- Save cleaned files to `data/processed/`
- Output cleaning statistics

### Step 2: Analyze the Data

```bash
python analyze.py
```

This will:
- Merge cleaned datasets
- Generate analytical reports
- Create CSV files for dashboard
- Output analysis summary

### Step 3: Start the Backend Server

```bash
cd backend
python main.py
```

The API server will start on `http://localhost:8000`

Available endpoints:
- `GET /health` - Health check
- `GET /api/revenue` - Monthly revenue data
- `GET /api/top-customers` - Top customers analysis
- `GET /api/categories` - Category performance
- `GET /api/regions` - Regional analysis
- `GET /api/summary` - Summary statistics

### Step 4: Open the Frontend Dashboard

Open `frontend/index.html` in your web browser:

```bash
# Option 1: Double-click the file
# Option 2: Use a simple HTTP server (recommended)
cd frontend
python -m http.server 3000
```

Then visit `http://localhost:3000`

## Testing

Run the test suite:

```bash
python -m pytest tests/test_cleaning.py -v
```


### Monthly Revenue
```json
[
  {
    "order_year_month": "2023-01",
    "total_revenue": 15000.00,
    "order_count": 15
  }
]
```

### Top Customers
```json
[
  {
    "customer_id": 1,
    "name": "John Doe",
    "region": "North America",
    "total_spend": 5000.00,
    "churned": false
  }
]
