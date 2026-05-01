const API_BASE_URL = 'http://localhost:8000';
let dashboardData = {
    revenue: [],
    customers: [],
    categories: [],
    regions: [],
    summary: {}
};

let charts = {
    revenue: null,
    category: null
};
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    setupEventListeners();
});

async function initializeDashboard() {
    try {
        await loadAllData();
        updateStatus('online', 'Connected');
        renderDashboard();
    } catch (error) {
        console.error('Failed to initialize dashboard:', error);
        updateStatus('offline', 'Connection failed');
        showError('Failed to load dashboard data. Please check if the backend server is running.');
    }
}

function updateStatus(status, text) {
    const statusDot = document.querySelector('.status-dot');
    const statusText = document.querySelector('.status-text');
    
    statusDot.className = `status-dot ${status}`;
    statusText.textContent = text;
}

function setupEventListeners() {
    document.getElementById('revenueFilter').addEventListener('change', function() {
        updateRevenueChart(this.value);
    });
    document.getElementById('customerSearch').addEventListener('input', function() {
        filterCustomers(this.value);
    });
    document.querySelectorAll('th[data-sort]').forEach(th => {
        th.addEventListener('click', function() {
            sortTable('customersTable', this.dataset.sort);
        });
    });
}

async function loadAllData() {
    const endpoints = [
        '/api/summary',
        '/api/revenue',
        '/api/top-customers',
        '/api/categories',
        '/api/regions'
    ];

    const promises = endpoints.map(endpoint => 
        fetch(`${API_BASE_URL}${endpoint}`)
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
    );

    const [summary, revenue, customers, categories, regions] = await Promise.all(promises);

    dashboardData.summary = summary;
    dashboardData.revenue = revenue;
    dashboardData.customers = customers;
    dashboardData.categories = categories;
    dashboardData.regions = regions;
}

function renderDashboard() {
    updateSummaryCards();
    updateRevenueChart('all');
    updateCustomersTable();
    updateCategoryChart();
    updateRegionsTable();
}

function updateSummaryCards() {
    const summary = dashboardData.summary;
    
    document.getElementById('totalRevenue').textContent = formatCurrency(summary.total_revenue || 0);
    document.getElementById('totalOrders').textContent = formatNumber(summary.total_orders || 0);
    document.getElementById('totalCustomers').textContent = formatNumber(summary.customers_analyzed || 0);
    document.getElementById('totalCategories').textContent = formatNumber(summary.categories_analyzed || 0);
}

function updateRevenueChart(filter) {
    const ctx = document.getElementById('revenueChart').getContext('2d');
    
    let filteredData = dashboardData.revenue;
    
    if (filter !== 'all') {
        filteredData = dashboardData.revenue.filter(item => 
            item.order_year_month.startsWith(filter)
        );
    }

    const labels = filteredData.map(item => item.order_year_month);
    const data = filteredData.map(item => item.total_revenue);

    if (charts.revenue) {
        charts.revenue.destroy();
    }

    charts.revenue = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Monthly Revenue',
                data: data,
                borderColor: '#2563eb',
                backgroundColor: 'rgba(37, 99, 235, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Revenue: ${formatCurrency(context.parsed.y)}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return formatCurrency(value);
                        }
                    }
                }
            }
        }
    });
}

function updateCustomersTable() {
    const tbody = document.getElementById('customersTableBody');
    tbody.innerHTML = '';

    dashboardData.customers.forEach(customer => {
        const row = document.createElement('tr');
        
        const statusClass = customer.churned ? 'churned' : 'active';
        const statusText = customer.churned ? 'Churned' : 'Active';
        
        row.innerHTML = `
            <td>${customer.name}</td>
            <td>${customer.region}</td>
            <td>${formatCurrency(customer.total_spend)}</td>
            <td><span class="status-badge ${statusClass}">${statusText}</span></td>
        `;
        
        tbody.appendChild(row);
    });
}

function filterCustomers(searchTerm) {
    const tbody = document.getElementById('customersTableBody');
    const rows = tbody.getElementsByTagName('tr');
    
    Array.from(rows).forEach(row => {
        const name = row.cells[0].textContent.toLowerCase();
        const region = row.cells[1].textContent.toLowerCase();
        const search = searchTerm.toLowerCase();
        
        if (name.includes(search) || region.includes(search)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}

function updateCategoryChart() {
    const ctx = document.getElementById('categoryChart').getContext('2d');
    
    const labels = dashboardData.categories.map(item => item.category);
    const data = dashboardData.categories.map(item => item.total_revenue);

    if (charts.category) {
        charts.category.destroy();
    }

    charts.category = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Revenue by Category',
                data: data,
                backgroundColor: [
                    '#2563eb',
                    '#7c3aed',
                    '#10b981',
                    '#f59e0b',
                    '#ef4444'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Revenue: ${formatCurrency(context.parsed.y)}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return formatCurrency(value);
                        }
                    }
                }
            }
        }
    });
}

function updateRegionsTable() {
    const tbody = document.getElementById('regionsTableBody');
    tbody.innerHTML = '';

    dashboardData.regions.forEach(region => {
        const row = document.createElement('tr');
        
        row.innerHTML = `
            <td>${region.region}</td>
            <td>${formatNumber(region.customer_count)}</td>
            <td>${formatNumber(region.order_count)}</td>
            <td>${formatCurrency(region.total_revenue)}</td>
            <td>${formatCurrency(region.avg_revenue_per_customer)}</td>
        `;
        
        tbody.appendChild(row);
    });
}

function sortTable(tableId, column) {
    const table = document.getElementById(tableId);
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    const th = table.querySelector(`th[data-sort="${column}"]`);
    table.querySelectorAll('th').forEach(header => {
        header.classList.remove('sorted-asc', 'sorted-desc');
    });
    const isAsc = th.classList.contains('sorted-asc');
    
    // Sort rows
    rows.sort((a, b) => {
        let aValue = a.cells[getColumnIndex(column)].textContent;
        let bValue = b.cells[getColumnIndex(column)].textContent;
        if (column === 'total_spend') {
            aValue = parseFloat(aValue.replace(/[^0-9.-]/g, ''));
            bValue = parseFloat(bValue.replace(/[^0-9.-]/g, ''));
        }
        
        if (isAsc) {
            return aValue > bValue ? 1 : -1;
        } else {
            return aValue < bValue ? 1 : -1;
        }
    });
    rows.forEach(row => tbody.appendChild(row));
    th.classList.toggle('sorted-asc', !isAsc);
    th.classList.toggle('sorted-desc', isAsc);
}

function getColumnIndex(column) {
    const columnMap = {
        'name': 0,
        'region': 1,
        'total_spend': 2,
        'churned': 3
    };
    return columnMap[column] || 0;
}

function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(value);
}

function formatNumber(value) {
    return new Intl.NumberFormat('en-US').format(value);
}

function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error';
    errorDiv.innerHTML = `
        <div class="error-message">
            <strong>Error:</strong> ${message}
        </div>
    `;
    
    const main = document.querySelector('main');
    main.insertBefore(errorDiv, main.firstChild);
    setTimeout(() => {
        errorDiv.remove();
    }, 5000);
}
setInterval(async () => {
    try {
        await loadAllData();
        renderDashboard();
        console.log('Dashboard data refreshed');
    } catch (error) {
        console.error('Failed to refresh data:', error);
    }
}, 30000);
