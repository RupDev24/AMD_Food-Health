// Global State
let macrosChartInstance = null;

document.addEventListener('DOMContentLoaded', () => {
    // Only fetch dashboard data if we are on the dashboard
    if(document.getElementById('greeting')) {
        fetchDashboardData();
    }

    const logoutBtn = document.getElementById('logoutBtn');
    if(logoutBtn) {
        logoutBtn.addEventListener('click', async () => {
            await fetch('/api/logout', { method: 'POST' });
            window.location.href = '/auth';
        });
    }
});

async function fetchDashboardData() {
    try {
        const res = await fetch('/api/dashboard');
        if (res.status === 401) {
            window.location.href = '/auth';
            return;
        }
        const data = await res.json();
        
        // Update DOM elements
        document.getElementById('greeting').innerText = `Hello, ${data.user.username}!`;
        document.getElementById('dailyTip').innerText = data.tip;
        
        // Calories
        document.getElementById('caloriesConsumed').innerText = data.nutrition.calories;
        document.getElementById('calorieGoal').innerText = data.user.calorie_goal;
        const progress = Math.min((data.nutrition.calories / data.user.calorie_goal) * 100, 100);
        document.getElementById('calorieProgress').style.width = `${progress}%`;
        
        // Water
        document.getElementById('waterIntake').innerText = `${data.water_intake} / ${data.user.water_goal} ml`;

        // Macros
        document.getElementById('proteinGrams').innerText = data.nutrition.protein;
        document.getElementById('carbsGrams').innerText = data.nutrition.carbs;
        document.getElementById('fatsGrams').innerText = data.nutrition.fats;
        
        updateMacrosChart(data.nutrition.protein, data.nutrition.carbs, data.nutrition.fats);
        
        // Recent Logs
        const logsList = document.getElementById('recentLogsList');
        logsList.innerHTML = '';
        if(data.recent_logs.length === 0) {
            logsList.innerHTML = '<li><span style="color:var(--text-muted)">No logs yet today.</span></li>';
        } else {
            data.recent_logs.forEach(log => {
                logsList.innerHTML += `
                    <li>
                        <div class="log-info">
                            <strong>${log.food_name}</strong>
                            <div class="log-details">
                                <span>${log.meal_type}</span>
                                <span>${log.time}</span>
                            </div>
                        </div>
                        <div class="log-cals">${log.calories} kcal</div>
                    </li>
                `;
            });
        }
        
    } catch(err) {
        console.error("Error fetching dashboard data", err);
    }
}

function updateMacrosChart(protein, carbs, fats) {
    const ctx = document.getElementById('macrosChart').getContext('2d');
    
    // Default to a faint circle if all macros are 0
    let dataValues = [protein, carbs, fats];
    let bgColors = ['#f43f5e', '#fbbf24', '#8b5cf6'];
    
    if (protein === 0 && carbs === 0 && fats === 0) {
        dataValues = [1];
        bgColors = ['rgba(255,255,255,0.1)'];
    }

    if (macrosChartInstance) {
        macrosChartInstance.destroy();
    }

    macrosChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Protein', 'Carbs', 'Fats'],
            datasets: [{
                data: dataValues,
                backgroundColor: bgColors,
                borderWidth: 0,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '80%',
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.9)',
                    titleFont: { family: 'Outfit', size: 14 },
                    bodyFont: { family: 'Outfit', size: 14 },
                    padding: 12,
                    cornerRadius: 8,
                    displayColors: true
                }
            },
            animation: { animateScale: true, animateRotate: true }
        }
    });
}

async function logWater(amount) {
    const res = await fetch('/api/log_water', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ amount })
    });
    const data = await res.json();
    if(data.success) {
        fetchDashboardData();
        // Add a small animation to water icon
        const icon = document.querySelector('.water-icon');
        icon.style.transform = 'scale(1.3) rotate(5deg)';
        setTimeout(() => icon.style.transform = 'scale(1) rotate(0)', 300);
    }
}

// Modal logic
function openModal(id) {
    document.getElementById(id).style.display = 'flex';
}

function closeModal(id) {
    document.getElementById(id).style.display = 'none';
    // Reset search
    document.getElementById('searchResults').innerHTML = '';
    document.getElementById('foodSearchInput').value = '';
    document.getElementById('selectedFoodSection').style.display = 'none';
}

// Click outside modal to close
window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = "none";
    }
}

async function searchFood() {
    const query = document.getElementById('foodSearchInput').value;
    if(!query) return;
    
    document.getElementById('searchResults').innerHTML = '<div style="padding:20px;text-align:center;"><i class="fa-solid fa-spinner fa-spin fa-2x"></i></div>';
    
    const res = await fetch(`/api/search_food?q=${query}`);
    const foods = await res.json();
    
    const resultsContainer = document.getElementById('searchResults');
    resultsContainer.innerHTML = '';
    
    if(foods.length === 0) {
        resultsContainer.innerHTML = '<div style="padding:20px;text-align:center;">No foods found.</div>';
        return;
    }
    
    foods.forEach(food => {
        const div = document.createElement('div');
        div.className = 'search-item';
        div.innerHTML = `
            <div>
                <strong>${food.name}</strong>
                <div class="search-item-brand">${food.brand || food.category}</div>
            </div>
            <div style="font-weight: 600; color: var(--primary);">${food.calories} kcal</div>
        `;
        div.onclick = () => selectFood(food);
        resultsContainer.appendChild(div);
    });
}

// Support enter key in search
const searchInput = document.getElementById('foodSearchInput');
if(searchInput) {
    searchInput.addEventListener('keypress', function (e) {
        if (e.key === 'Enter') {
            searchFood();
        }
    });
}

function selectFood(food) {
    document.getElementById('searchResults').innerHTML = '';
    document.getElementById('selectedFoodSection').style.display = 'block';
    document.getElementById('selectedFoodName').innerText = food.name;
    document.getElementById('selectedFoodId').value = food.id;
}

async function submitFoodLog() {
    const foodId = document.getElementById('selectedFoodId').value;
    const servings = document.getElementById('servingsInput').value;
    const mealType = document.getElementById('mealTypeInput').value;
    
    const btn = document.querySelector('#selectedFoodSection .btn-primary');
    const originalText = btn.innerHTML;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Logging...';
    btn.disabled = true;

    const res = await fetch('/api/log_food', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ food_id: foodId, servings, meal_type: mealType })
    });
    
    if(res.ok) {
        closeModal('logFoodModal');
        fetchDashboardData();
    }
    
    btn.innerHTML = originalText;
    btn.disabled = false;
}

// Mock advanced features
function mockScan(type) {
    const message = type === 'barcode' ? 
        "Barcode scanner active... (Mocking scan for 'Protein Shake')" : 
        "AI Image detection active... (Mocking detection for 'Apple')";
    
    document.getElementById('searchResults').innerHTML = `
        <div style="padding:30px;text-align:center;color: var(--primary);">
            <i class="fa-solid fa-camera-retro fa-3x" style="margin-bottom: 15px; animation: pulse 1.5s infinite;"></i>
            <p>${message}</p>
        </div>
    `;
    
    setTimeout(() => {
        // Auto-select a pre-defined food for the demo
        const mockQuery = type === 'barcode' ? 'Protein Shake' : 'Apple';
        document.getElementById('foodSearchInput').value = mockQuery;
        searchFood();
    }, 2000);
}

// Add a simple pulse animation class if it doesn't exist
const style = document.createElement('style');
style.innerHTML = `
@keyframes pulse {
    0% { transform: scale(1); opacity: 1; }
    50% { transform: scale(1.1); opacity: 0.7; }
    100% { transform: scale(1); opacity: 1; }
}`;
document.head.appendChild(style);
