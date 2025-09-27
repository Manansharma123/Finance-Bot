// API base URL
const API_BASE_URL = 'http://localhost:8006/api';

// DOM elements
const expenseForm = document.getElementById('expense-form');
const alertsList = document.getElementById('alerts-list');
const predictionsList = document.getElementById('predictions-list');
const recommendationsList = document.getElementById('recommendations-list');
const categoryChartCtx = document.getElementById('category-chart');
const trendsChartCtx = document.getElementById('trends-chart');
const insightsContent = document.getElementById('insights-content');
const reportOutput = document.getElementById('report-output');
const notificationsContainer = document.getElementById('notifications-container');
const quickSummaryContent = document.getElementById('quick-summary-content');

// Chart instances
let categoryChart = null;
let trendsChart = null;

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
    // Check if user is logged in
    const userData = localStorage.getItem('smartbudgetUser');
    if (!userData) {
        window.location.href = 'login.html';
        return;
    }
    
    const user = JSON.parse(userData);
    if (!user.loggedIn) {
        window.location.href = 'login.html';
        return;
    }
    
    // Set today's date as default
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('date').value = today;
    
    // Load dashboard data
    loadDashboardData();
    
    // Load notifications
    loadNotifications(user.email);
    
    // Load quick summary
    loadQuickSummary(user.email);
    
    // Set up report buttons
    setupReportButtons();
    
    // Set up periodic updates
    setInterval(() => loadNotifications(user.email), 30000); // Update every 30 seconds
    setInterval(() => loadQuickSummary(user.email), 60000); // Update every minute
    
    // Event listeners
    expenseForm.addEventListener('submit', handleExpenseSubmit);
});

// Handle expense form submission
async function handleExpenseSubmit(event) {
    event.preventDefault();
    
    // Get form data
    const amount = parseFloat(document.getElementById('amount').value);
    const category = document.getElementById('category').value;
    const description = document.getElementById('description').value;
    const date = document.getElementById('date').value;
    
    // Create expense object
    const expenseData = {
        amount: amount,
        category: category,
        description: description,
        date: date ? new Date(date).toISOString() : new Date().toISOString()
    };
    
    try {
        // Send expense to backend
        const response = await fetch(`${API_BASE_URL}/expenses/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(expenseData)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        console.log('Expense added:', result);
        
        // Reset form
        expenseForm.reset();
        document.getElementById('date').value = new Date().toISOString().split('T')[0];
        
        // Reload dashboard data to get updated AI predictions
        await loadDashboardData();
        
        // Reload notifications and summary
        const userData = JSON.parse(localStorage.getItem('smartbudgetUser'));
        await loadNotifications(userData.email);
        await loadQuickSummary(userData.email);
        
        // Show success message
        alert('Expense added successfully!');
    } catch (error) {
        console.error('Error adding expense:', error);
        alert('Error adding expense. Please try again.');
    }
}

// Set up report buttons
function setupReportButtons() {
    document.getElementById('monthly-report-btn').addEventListener('click', generateMonthlyReport);
    document.getElementById('export-csv-btn').addEventListener('click', exportToCSV);
    document.getElementById('category-analysis-btn').addEventListener('click', generateCategoryAnalysis);
}

// Generate monthly report
async function generateMonthlyReport() {
    try {
        const now = new Date();
        const year = now.getFullYear();
        const month = now.getMonth() + 1;
        
        const response = await fetch(`${API_BASE_URL}/reports/monthly-summary?year=${year}&month=${month}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const reportData = await response.json();
        displayReport('Monthly Summary Report', reportData);
    } catch (error) {
        console.error('Error generating monthly report:', error);
        reportOutput.innerHTML = '<p>Error generating report. Please try again.</p>';
    }
}

// Export to CSV
async function exportToCSV() {
    try {
        // Get date range (last 30 days)
        const endDate = new Date();
        const startDate = new Date();
        startDate.setDate(startDate.getDate() - 30);
        
        const startDateStr = startDate.toISOString().split('T')[0];
        const endDateStr = endDate.toISOString().split('T')[0];
        
        // This will trigger a download
        window.location.href = `${API_BASE_URL}/reports/export/csv?start_date=${startDateStr}&end_date=${endDateStr}`;
    } catch (error) {
        console.error('Error exporting to CSV:', error);
        alert('Error exporting to CSV. Please try again.');
    }
}

// Generate category analysis
async function generateCategoryAnalysis() {
    try {
        const response = await fetch(`${API_BASE_URL}/reports/category-analysis?days=30`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const analysisData = await response.json();
        displayCategoryAnalysis(analysisData);
    } catch (error) {
        console.error('Error generating category analysis:', error);
        reportOutput.innerHTML = '<p>Error generating analysis. Please try again.</p>';
    }
}

// Display report data
function displayReport(title, data) {
    let html = `<h4>${title}</h4>`;
    
    if (data.period) {
        html += `<p><strong>Period:</strong> ${data.period}</p>`;
    }
    
    if (data.total_spent !== undefined) {
        html += `<p><strong>Total Spent:</strong> $${data.total_spent.toFixed(2)}</p>`;
    }
    
    if (data.expense_count !== undefined) {
        html += `<p><strong>Number of Expenses:</strong> ${data.expense_count}</p>`;
    }
    
    if (data.category_breakdown) {
        html += `<h5>Category Breakdown:</h5><ul>`;
        for (const [category, amount] of Object.entries(data.category_breakdown)) {
            html += `<li>${category}: $${amount.toFixed(2)}</li>`;
        }
        html += `</ul>`;
    }
    
    if (data.budget_summary) {
        html += `<h5>Budget Summary:</h5><ul>`;
        for (const [category, budgetData] of Object.entries(data.budget_summary)) {
            html += `<li>${category}: 
                Budgeted $${budgetData.budgeted.toFixed(2)}, 
                Spent $${budgetData.spent.toFixed(2)}, 
                Remaining $${budgetData.remaining.toFixed(2)}</li>`;
        }
        html += `</ul>`;
    }
    
    reportOutput.innerHTML = html;
}

// Display category analysis
function displayCategoryAnalysis(data) {
    let html = `<h4>Category Analysis (Last ${data.period_days} days)</h4>`;
    
    html += `<p><strong>Total Expenses:</strong> ${data.total_expenses}</p>`;
    html += `<p><strong>Total Spent:</strong> $${data.total_spent.toFixed(2)}</p>`;
    
    if (data.category_statistics) {
        html += `<h5>Category Statistics:</h5><table>
            <thead>
                <tr>
                    <th>Category</th>
                    <th>Total</th>
                    <th>Average</th>
                    <th>Count</th>
                    <th>Max</th>
                    <th>Min</th>
                </tr>
            </thead>
            <tbody>`;
        
        for (const [category, stats] of Object.entries(data.category_statistics)) {
            html += `<tr>
                <td>${category}</td>
                <td>$${stats.total.toFixed(2)}</td>
                <td>$${stats.average.toFixed(2)}</td>
                <td>${stats.count}</td>
                <td>$${stats.max.toFixed(2)}</td>
                <td>$${stats.min.toFixed(2)}</td>
            </tr>`;
        }
        
        html += `</tbody></table>`;
    }
    
    reportOutput.innerHTML = html;
}

// Load dashboard data
async function loadDashboardData() {
    try {
        // Fetch dashboard data from the new AI-powered endpoint
        const response = await fetch(`${API_BASE_URL}/analysis/dashboard`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const dashboardData = await response.json();
        updateDashboard(dashboardData);
        
        // Fetch advanced insights
        const insightsResponse = await fetch(`${API_BASE_URL}/analytics/insights`);
        if (insightsResponse.ok) {
            const insightsData = await insightsResponse.json();
            updateInsights(insightsData);
        }
        
        // Fetch spending trends
        const trendsResponse = await fetch(`${API_BASE_URL}/analytics/trends`);
        if (trendsResponse.ok) {
            const trendsData = await trendsResponse.json();
            updateTrends(trendsData);
        }
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        // Fallback to simulated data if API call fails
        const fallbackData = await fetchDashboardData();
        updateDashboard(fallbackData);
    }
}

// Load notifications
async function loadNotifications(userEmail) {
    try {
        // Fetch budget warnings
        const warningsResponse = await fetch(`${API_BASE_URL}/notifications/upcoming-budgets?user_email=${encodeURIComponent(userEmail)}`);
        if (warningsResponse.ok) {
            const warnings = await warningsResponse.json();
            updateNotifications(warnings);
        }
        
        // Fetch recent expenses
        const recentResponse = await fetch(`${API_BASE_URL}/notifications/recent-expenses`);
        if (recentResponse.ok) {
            const recentExpenses = await recentResponse.json();
            updateRecentExpenses(recentExpenses);
        }
    } catch (error) {
        console.error('Error loading notifications:', error);
    }
}

// Load quick summary
async function loadQuickSummary(userEmail) {
    try {
        const response = await fetch(`${API_BASE_URL}/notifications/monthly-summary?user_email=${encodeURIComponent(userEmail)}`);
        if (response.ok) {
            const summary = await response.json();
            updateQuickSummary(summary);
        }
    } catch (error) {
        console.error('Error loading quick summary:', error);
    }
}

// Update notifications
function updateNotifications(warnings) {
    if (!warnings || warnings.length === 0) {
        notificationsContainer.innerHTML = '<div class="notification info">All budgets are healthy!</div>';
        return;
    }
    
    let html = '';
    warnings.forEach(warning => {
        const levelClass = `notification ${warning.warning_level}`;
        html += `<div class="${levelClass}">${warning.message}</div>`;
    });
    
    notificationsContainer.innerHTML = html;
}

// Update recent expenses display
function updateRecentExpenses(expenses) {
    // This could be used to update a recent expenses section if we add one
    console.log('Recent expenses:', expenses);
}

// Update quick summary
function updateQuickSummary(summary) {
    if (!summary) {
        quickSummaryContent.innerHTML = '<p>Unable to load summary.</p>';
        return;
    }
    
    const percentageClass = summary.percentage_used >= 90 ? 'summary-high' : 
                          summary.percentage_used >= 75 ? 'summary-medium' : 'summary-normal';
    
    quickSummaryContent.innerHTML = `
        <div class="summary-item">
            <span class="summary-label">Total Spent:</span>
            <span class="summary-value">$${summary.total_spent.toFixed(2)}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Budget Remaining:</span>
            <span class="summary-value">$${summary.remaining_budget.toFixed(2)}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Budget Used:</span>
            <span class="summary-value ${percentageClass}">${summary.percentage_used.toFixed(1)}%</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Expenses:</span>
            <span class="summary-value">${summary.expense_count}</span>
        </div>
    `;
}

// Fetch dashboard data from backend
async function fetchDashboardData() {
    // This is a simplified version - in a real app, you would have a dedicated endpoint
    try {
        // Fetch expenses
        const expensesResponse = await fetch(`${API_BASE_URL}/expenses/`);
        const expenses = await expensesResponse.json();
        
        // Fetch budgets
        const budgetsResponse = await fetch(`${API_BASE_URL}/budgets/`);
        const budgets = await budgetsResponse.json();
        
        // For demo purposes, we'll return simulated analysis data
        // In a real implementation, this would come from the backend
        return {
            expenses: expenses,
            budgets: budgets,
            analysis: {
                category_spending: calculateCategorySpending(expenses),
                daily_rate: calculateDailyRate(expenses),
                monthly_projection: calculateMonthlyProjection(expenses),
                budget_comparison: compareWithBudgets(expenses, budgets)
            },
            predictions: generateSamplePredictions(expenses, budgets),
            alerts: generateSampleAlerts(expenses, budgets)
        };
    } catch (error) {
        console.error('Error fetching dashboard data:', error);
        return null;
    }
}

// Update dashboard with data
function updateDashboard(data) {
    if (!data) return;
    
    // Update alerts
    updateAlerts(data.alerts);
    
    // Update predictions
    updatePredictions(data.predictions || data.analysis);
    
    // Update recommendations
    updateRecommendations(data.alerts);
    
    // Update chart
    updateCategoryChart(data.analysis ? data.analysis.category_spending : {});
}

// Update alerts section
function updateAlerts(alertsData) {
    alertsList.innerHTML = '';
    
    // Check if alertsData is in the new format (with alerts property) or old format
    const alerts = alertsData.alerts || alertsData;
    
    if (!alerts || (Array.isArray(alerts) && alerts.length === 0)) {
        alertsList.innerHTML = '<li>No alerts at this time.</li>';
        return;
    }
    
    // If alertsData has the new format with alerts property
    const alertItems = Array.isArray(alerts) ? alerts : (alerts.alerts || []);
    
    alertItems.forEach(alert => {
        const alertItem = document.createElement('li');
        alertItem.className = `alert-item alert-${alert.severity || 'medium'}`;
        alertItem.textContent = alert.message || alert;
        alertsList.appendChild(alertItem);
    });
}

// Update predictions section
function updatePredictions(predictionsData) {
    predictionsList.innerHTML = '';
    
    // Handle different data formats
    let predictions = [];
    if (predictionsData.predictions) {
        // New format from AI system
        predictions = predictionsData.predictions;
    } else if (predictionsData.budget_comparison) {
        // Old format with budget comparison
        predictions = generatePredictionsFromComparison(predictionsData.budget_comparison);
    } else {
        // Sample data
        predictions = predictionsData;
    }
    
    if (!Array.isArray(predictions) || predictions.length === 0) {
        predictionsList.innerHTML = '<li>No predictions at this time.</li>';
        return;
    }
    
    predictions.forEach(prediction => {
        const predictionItem = document.createElement('li');
        predictionItem.className = 'prediction-item';
        predictionItem.textContent = prediction.message || prediction;
        predictionsList.appendChild(predictionItem);
    });
}

// Update recommendations section
function updateRecommendations(alertsData) {
    recommendationsList.innerHTML = '';
    
    // Extract recommendations from alerts data
    let recommendations = [];
    if (alertsData.recommendations) {
        recommendations = alertsData.recommendations;
    } else if (alertsData.alerts && Array.isArray(alertsData.alerts)) {
        // Filter for recommendation-type alerts
        recommendations = alertsData.alerts.filter(alert => 
            alert.type && alert.type.includes('recommendation'));
    }
    
    if (!Array.isArray(recommendations) || recommendations.length === 0) {
        recommendationsList.innerHTML = '<li>No recommendations at this time.</li>';
        return;
    }
    
    recommendations.forEach(rec => {
        const recItem = document.createElement('li');
        recItem.className = `recommendation-item priority-${rec.priority || 'low'}`;
        recItem.textContent = rec.message || rec;
        recommendationsList.appendChild(recItem);
    });
}

// Update financial insights section
function updateInsights(insightsData) {
    if (!insightsData) {
        insightsContent.innerHTML = '<p>Unable to load financial insights.</p>';
        return;
    }
    
    insightsContent.innerHTML = `
        <div class="insights-section">
            <h4>Spending Trends</h4>
            <p>${insightsData.trends || 'Analyzing spending patterns...'}</p>
        </div>
        <div class="insights-section">
            <h4>Optimization Suggestions</h4>
            <p>${insightsData.optimization_suggestions || 'Generating suggestions...'}</p>
        </div>
        <div class="insights-section">
            <h4>Financial Health</h4>
            <p>${insightsData.long_term_assessment || 'Assessing financial health...'}</p>
        </div>
    `;
}

// Update spending trends chart
function updateTrends(trendsData) {
    if (!trendsChartCtx) return;
    
    // Destroy existing chart if it exists
    if (trendsChart) {
        trendsChart.destroy();
    }
    
    if (!trendsData || !trendsData.monthly_trends) {
        trendsChartCtx.innerHTML = '<p>No trend data available</p>';
        return;
    }
    
    // Prepare chart data
    const months = Object.keys(trendsData.monthly_trends);
    const spending = Object.values(trendsData.monthly_trends);
    
    if (months.length === 0) {
        trendsChartCtx.innerHTML = '<p>No trend data available</p>';
        return;
    }
    
    // Create new chart
    trendsChart = new Chart(trendsChartCtx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [{
                label: 'Monthly Spending ($)',
                data: spending,
                borderColor: 'rgb(54, 162, 235)',
                backgroundColor: 'rgba(54, 162, 235, 0.2)',
                tension: 0.1,
                fill: true
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + value;
                        }
                    }
                }
            }
        }
    });
}

// Update category spending chart
function updateCategoryChart(categorySpending) {
    if (!categoryChartCtx) return;
    
    // Destroy existing chart if it exists
    if (categoryChart) {
        categoryChart.destroy();
    }
    
    // Prepare chart data
    const categories = Object.keys(categorySpending);
    const amounts = Object.values(categorySpending);
    
    if (categories.length === 0) {
        categoryChartCtx.innerHTML = '<p>No data to display</p>';
        return;
    }
    
    // Create new chart
    categoryChart = new Chart(categoryChartCtx, {
        type: 'bar',
        data: {
            labels: categories.map(category => category.charAt(0).toUpperCase() + category.slice(1)),
            datasets: [{
                label: 'Spending by Category',
                data: amounts,
                backgroundColor: [
                    'rgba(255, 99, 132, 0.2)',
                    'rgba(54, 162, 235, 0.2)',
                    'rgba(255, 205, 86, 0.2)',
                    'rgba(75, 192, 192, 0.2)',
                    'rgba(153, 102, 255, 0.2)',
                    'rgba(255, 159, 64, 0.2)',
                    'rgba(199, 199, 199, 0.2)'
                ],
                borderColor: [
                    'rgb(255, 99, 132)',
                    'rgb(54, 162, 235)',
                    'rgb(255, 205, 86)',
                    'rgb(75, 192, 192)',
                    'rgb(153, 102, 255)',
                    'rgb(255, 159, 64)',
                    'rgb(199, 199, 199)'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + value;
                        }
                    }
                }
            }
        }
    });
}

// Generate predictions from budget comparison (for backward compatibility)
function generatePredictionsFromComparison(budgetComparison) {
    if (!budgetComparison) return [];
    
    return Object.keys(budgetComparison).map(category => {
        const comparison = budgetComparison[category];
        if (comparison.remaining < 0) {
            return {
                message: `Budget exceeded for ${category} by $${Math.abs(comparison.remaining).toFixed(2)}`
            };
        } else if (comparison.percentage_used >= 80) {
            return {
                message: `${category} budget is ${comparison.percentage_used.toFixed(1)}% used`
            };
        }
        return {
            message: `${category} budget is healthy (${comparison.percentage_used.toFixed(1)}% used)`
        };
    });
}

// Helper functions for simulated data (kept for backward compatibility)
function calculateCategorySpending(expenses) {
    const categorySpending = {};
    expenses.forEach(expense => {
        const category = expense.category;
        if (!categorySpending[category]) {
            categorySpending[category] = 0;
        }
        categorySpending[category] += expense.amount;
    });
    return categorySpending;
}

function calculateDailyRate(expenses) {
    if (expenses.length === 0) return 0;
    
    // Simplified calculation
    const totalSpending = expenses.reduce((sum, expense) => sum + expense.amount, 0);
    return totalSpending / 30; // Assume 30 days in a month for simplicity
}

function calculateMonthlyProjection(expenses) {
    const dailyRate = calculateDailyRate(expenses);
    return dailyRate * 30;
}

function compareWithBudgets(expenses, budgets) {
    const categorySpending = calculateCategorySpending(expenses);
    const budgetComparison = {};
    
    // Create budget lookup
    const budgetLookup = {};
    budgets.forEach(budget => {
        budgetLookup[budget.category] = budget.amount;
    });
    
    // Compare spending with budgets
    Object.keys(categorySpending).forEach(category => {
        const spent = categorySpending[category];
        const budget = budgetLookup[category] || 0;
        const remaining = budget - spent;
        const percentageUsed = budget > 0 ? (spent / budget) * 100 : 0;
        
        budgetComparison[category] = {
            spent: spent,
            budget: budget,
            remaining: remaining,
            percentage_used: percentageUsed
        };
    });
    
    return budgetComparison;
}

function generateSamplePredictions(expenses, budgets) {
    // This is just sample data for demonstration
    return [
        {
            category: "food",
            overrun_date: "2023-10-15",
            overrun_amount: 50.00,
            message: "At current spending rate, food budget will be exceeded by $50.00 on October 15th"
        },
        {
            category: "entertainment",
            overrun_date: null,
            overrun_amount: 0,
            message: "At current spending rate, entertainment budget will not be exceeded this month"
        }
    ];
}

function generateSampleAlerts(expenses, budgets) {
    // This is just sample data for demonstration
    return {
        "alerts": [
            {
                "type": "budget_overrun_warning",
                "category": "food",
                "message": "At current spending rate, food budget will be exceeded by $50.00 on October 15th",
                "severity": "high"
            },
            {
                "type": "budget_approaching_limit",
                "category": "utilities",
                "message": "Utilities budget is 85.0% used. Consider reducing spending.",
                "severity": "medium"
            }
        ],
        "recommendations": [
            {
                "type": "reduce_spending",
                "category": "food",
                "message": "Consider reducing food spending by $5/day to stay within budget.",
                "priority": "high"
            },
            {
                "type": "spending_awareness",
                "message": "Your average daily spending is $15.30. Track expenses to stay within budget.",
                "priority": "medium"
            }
        ]
    };
}