const tg = window.Telegram.WebApp;
tg.expand();

// Ensure proper background color in Telegram
tg.setBackgroundColor('#0d1117');
tg.setHeaderColor('#0d1117');

const API_BASE = "";

// Icons mapping based on categories
const categoryIcons = {
    'ovqat': { icon: 'ph-hamburger', color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.15)' },
    'transport': { icon: 'ph-car', color: '#3b82f6', bg: 'rgba(59, 130, 246, 0.15)' },
    'bozor': { icon: 'ph-shopping-cart', color: '#10b981', bg: 'rgba(16, 185, 129, 0.15)' },
    'kommunal': { icon: 'ph-house-line', color: '#8b5cf6', bg: 'rgba(139, 92, 246, 0.15)' },
    'aloqa': { icon: 'ph-phone', color: '#ec4899', bg: 'rgba(236, 72, 153, 0.15)' },
    'ko\'ngilochar': { icon: 'ph-game-controller', color: '#ef4444', bg: 'rgba(239, 68, 68, 0.15)' },
    'daromad': { icon: 'ph-money', color: '#3fb950', bg: 'rgba(63, 185, 80, 0.15)' },
    'kirim': { icon: 'ph-money', color: '#3fb950', bg: 'rgba(63, 185, 80, 0.15)' },
    'default': { icon: 'ph-receipt', color: '#94a3b8', bg: 'rgba(148, 163, 184, 0.15)' }
};

const chartColors = ['#58a6ff', '#3fb950', '#f59e0b', '#f85149', '#8b5cf6', '#ec4899'];

// Initialize user
const user = tg.initDataUnsafe?.user;
if (user) {
    document.getElementById('user-name').textContent = `Salom, ${user.first_name}!`;
}

// Set today's date
const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
document.getElementById('current-date').textContent = new Date().toLocaleDateString('uz-UZ', options);

// Number animation function with overlap protection
let activeAnimations = {};
function animateValue(obj, start, end, duration, prefix = '', suffix = '') {
    const id = obj.id;
    if (activeAnimations[id]) cancelAnimationFrame(activeAnimations[id]);

    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        const ease = 1 - Math.pow(1 - progress, 4);
        const current = Math.floor(progress * (end - start) + start);
        obj.innerHTML = `${prefix}${current.toLocaleString()}${suffix}`;
        if (progress < 1) {
            activeAnimations[id] = window.requestAnimationFrame(step);
        } else {
            obj.innerHTML = `${prefix}${end.toLocaleString()}${suffix}`;
            delete activeAnimations[id];
        }
    };
    activeAnimations[id] = window.requestAnimationFrame(step);
}

let lastDataHash = "";

async function loadDashboard(isAutoRefresh = false) {
    const urlParams = new URLSearchParams(window.location.search);
    const userIdParam = urlParams.get('user_id');
    const userId = userIdParam || user?.id || 12345;

    try {
        const response = await fetch(`${API_BASE}/api/dashboard/${userId}?t=${Date.now()}`);
        const data = await response.json();

        // Create a simple hash to check if data actually changed
        const currentHash = JSON.stringify(data);
        if (isAutoRefresh && currentHash === lastDataHash) return;
        lastDataHash = currentHash;

        // Animate numbers
        const balanceObj = document.getElementById('balance');
        const currentBalance = parseInt(balanceObj.textContent.replace(/[^\d]/g, '')) || 0;
        animateValue(balanceObj, isAutoRefresh ? currentBalance : 0, data.balance, 1000, '', ' <span class="currency">so\'m</span>');

        const incomeObj = document.getElementById('total-income');
        const currentIncome = parseInt(incomeObj.textContent.replace(/[^\d]/g, '')) || 0;
        animateValue(incomeObj, isAutoRefresh ? currentIncome : 0, data.total_income, 800, '+');

        const expenseObj = document.getElementById('total-expense');
        const currentExpense = parseInt(expenseObj.textContent.replace(/[^\d]/g, '')) || 0;
        animateValue(expenseObj, isAutoRefresh ? currentExpense : 0, data.total_expense, 800, '-');

        // Render Chart & set center text
        animateValue(document.getElementById('chart-total'), isAutoRefresh ? parseInt(document.getElementById('chart-total').textContent.replace(/[^\d]/g, '')) || 0 : 0, data.total_expense, 800);
        renderChart(data.categories);

        // Render Transactions
        renderTransactions(data.recent);
    } catch (e) {
        console.error("Failed to load dashboard data:", e);
        if (!isAutoRefresh) renderMockData();
    }
}

let myChart = null;

function renderChart(categories) {
    const ctx = document.getElementById('expenseChart').getContext('2d');

    if (myChart) myChart.destroy();

    if (categories.length === 0) {
        document.getElementById('chart-total').textContent = '0';
        return;
    }

    // Sort categories by amount descending
    categories.sort((a, b) => b.amount - a.amount);

    // Create gradient for each slice if desired, or use solid colors
    const backgroundColors = categories.map((c, i) => {
        const catKey = c.name.toLowerCase();
        let color = chartColors[i % chartColors.length];
        if (categoryIcons[catKey]) color = categoryIcons[catKey].color;

        // Return solid color for simplicity and cleanliness
        return color;
    });

    myChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: categories.map(c => c.name),
            datasets: [{
                data: categories.map(c => c.amount),
                backgroundColor: backgroundColors,
                borderWidth: 2,
                borderColor: '#161b22', // Match card bg
                hoverOffset: 4
            }]
        },
        options: {
            plugins: {
                legend: {
                    display: false // Hide default legend, looks cleaner
                },
                tooltip: {
                    backgroundColor: 'rgba(13, 17, 23, 0.9)',
                    titleFont: { family: 'Outfit', size: 13 },
                    bodyFont: { family: 'Outfit', size: 14, weight: 'bold' },
                    padding: 12,
                    cornerRadius: 12,
                    displayColors: true,
                    callbacks: {
                        label: function (context) {
                            return ` ${context.raw.toLocaleString()} so'm`;
                        }
                    }
                }
            },
            cutout: '75%',
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                animateScale: true,
                animateRotate: true,
                duration: 1500,
                easing: 'easeOutQuart'
            }
        }
    });
}

function renderTransactions(transactions) {
    const list = document.getElementById('transactions-list');

    if (transactions.length === 0) {
        list.innerHTML = `
            <div class="empty-state">
                <i class="ph ph-receipt"></i>
                <p>Hali amallar yo'q</p>
            </div>
        `;
        return;
    }

    list.innerHTML = '';

    transactions.forEach((t, i) => {
        const item = document.createElement('div');
        item.className = 'transaction-item';
        // Stagger animation
        item.style.animation = `slideUp 0.4s ease forwards ${i * 0.1}s`;
        item.style.opacity = '0';

        const isIncome = t.type === 'income';
        const colorClass = isIncome ? 'income' : '';
        const symbol = isIncome ? '+' : '-';

        const catKey = t.category.toLowerCase();
        const iconData = categoryIcons[catKey] || categoryIcons['default'];

        const dateStr = new Date(t.timestamp).toLocaleDateString('uz-UZ', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });

        item.innerHTML = `
            <div class="t-icon-wrapper" style="background: ${iconData.bg}; color: ${iconData.color}">
                <i class="ph ${iconData.icon}"></i>
            </div>
            <div class="t-info">
                <span class="t-name">${t.category}</span>
                <span class="t-desc">${t.description ? t.description.replace(/^\d+[\s\$€]+/, '') : 'Qayd'}</span>
            </div>
            <div class="t-amount">
                <span class="value ${colorClass}">${symbol}${t.amount.toLocaleString()}</span>
                <span class="t-date">${dateStr}</span>
            </div>
        `;
        list.appendChild(item);
    });
}

function renderMockData() {
    animateValue(document.getElementById('balance'), 0, 1250000, 1500, '', ' <span class="currency">so\'m</span>');
    animateValue(document.getElementById('total-income'), 0, 2000000, 1000, '+');
    animateValue(document.getElementById('total-expense'), 0, 750000, 1000, '-');
    animateValue(document.getElementById('chart-total'), 0, 750000, 1000);

    renderChart([
        { name: 'Ovqat', amount: 300000 },
        { name: 'Transport', amount: 150000 },
        { name: 'Ko\'ngilochar', amount: 200000 },
        { name: 'Boshqa', amount: 100000 }
    ]);

    renderTransactions([
        { category: 'Daromad', type: 'income', amount: 2000000, timestamp: new Date().toISOString(), description: "Oylik" },
        { category: 'Ovqat', type: 'expense', amount: 45000, timestamp: new Date(Date.now() - 3600000).toISOString(), description: "20000 Osh" },
        { category: 'Transport', type: 'expense', amount: 12000, timestamp: new Date(Date.now() - 7200000).toISOString(), description: "12000 Yandex" },
        { category: 'Bozor', type: 'expense', amount: 150000, timestamp: new Date(Date.now() - 86400000).toISOString(), description: "Go'sht va sabzavotlar" }
    ]);
}

// Start loading
setTimeout(() => {
    loadDashboard();
}, 100); // Small delay to allow CSS to render first
