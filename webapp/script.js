const tg = window.Telegram.WebApp;
tg.expand();

const API_BASE = ""; // Uses the same host as the web app

// Initialize with user data
const user = tg.initDataUnsafe?.user;
if (user) {
    document.getElementById('user-name').textContent = `Salom, ${user.first_name}!`;
}

async function loadDashboard() {
    const userId = user?.id || 12345; // Fallback for testing

    // In a real scenario, API_BASE would be the public URL
    // For local dev, we might use the relative path if served from same origin
    try {
        const response = await fetch(`${API_BASE}/api/dashboard/${userId}`);
        const data = await response.json();

        // Update values
        document.getElementById('balance').textContent = `${data.balance.toLocaleString()} so'm`;
        document.getElementById('total-income').textContent = `+${data.total_income.toLocaleString()}`;
        document.getElementById('total-expense').textContent = `-${data.total_expense.toLocaleString()}`;

        // Render Chart
        renderChart(data.categories);

        // Render Transactions
        renderTransactions(data.recent);
    } catch (e) {
        console.error("Failed to load dashboard data:", e);
        // Show mock data for demonstration if API fails
        renderMockData();
    }
}

function renderChart(categories) {
    const ctx = document.getElementById('expenseChart').getContext('2d');

    if (categories.length === 0) {
        ctx.font = '14px Inter';
        ctx.fillStyle = '#94a3b8';
        ctx.textAlign = 'center';
        ctx.fillText('Hali ma\'lumotlar yo\'q', 125, 125);
        return;
    }

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: categories.map(c => c.name),
            datasets: [{
                data: categories.map(c => c.amount),
                backgroundColor: [
                    '#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'
                ],
                borderWidth: 0
            }]
        },
        options: {
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#94a3b8', font: { family: 'Inter' } }
                }
            },
            cutout: '70%',
            responsive: true,
            maintainAspectRatio: false
        }
    });
}

function renderTransactions(transactions) {
    const list = document.getElementById('transactions-list');
    if (transactions.length === 0) return;

    list.innerHTML = '';
    transactions.forEach(t => {
        const item = document.createElement('div');
        item.className = 'transaction-item';

        const isIncome = t.type === 'income';
        const colorClass = isIncome ? 'income' : 'expense';
        const symbol = isIncome ? '+' : '-';

        item.innerHTML = `
            <div class="t-info">
                <span class="t-name">${t.category}</span>
                <span class="t-date">${new Date(t.timestamp).toLocaleDateString()}</span>
            </div>
            <span class="value ${colorClass}">${symbol}${t.amount.toLocaleString()}</span>
        `;
        list.appendChild(item);
    });
}

function renderMockData() {
    // Just for the preview to look good
    document.getElementById('balance').textContent = "1,250,000 so'm";
    document.getElementById('total-income').textContent = "+2,000,000";
    document.getElementById('total-expense').textContent = "-750,000";

    renderChart([
        { name: 'Ovqat', amount: 300000 },
        { name: 'Transport', amount: 150000 },
        { name: 'Ko\'ngilochar', amount: 200000 },
        { name: 'Boshqa', amount: 100000 }
    ]);

    renderTransactions([
        { category: 'Kirim', type: 'income', amount: 2000000, timestamp: new Date().toISOString() },
        { category: 'Ovqat', type: 'expense', amount: 45000, timestamp: new Date().toISOString() },
        { category: 'Taksi', type: 'expense', amount: 12000, timestamp: new Date().toISOString() }
    ]);
}

loadDashboard();
