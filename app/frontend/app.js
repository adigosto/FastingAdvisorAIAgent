// ============================================================================
// UI LOGIC
// ============================================================================

// State Persistence
const SAVED_STATE_KEY = 'fasting_advisor_state';

function loadState() {
    const defaults = {
        fastingHours: 16,
        meals: [],
        calories: 0,
        weight: 80.0,
        sleepQuality: 7,
        hungerMorning: 5,
        hungerEvening: 5,
        energyLevel: 5,
        trainingIntensity: 0,
        weightChange: 0
    };
    
    const saved = localStorage.getItem(SAVED_STATE_KEY);
    if (saved) {
        try {
            const parsed = JSON.parse(saved);
            // Merge with defaults to ensure all fields exist
            return { ...defaults, ...parsed };
        } catch (e) {
            console.error("Failed to parse saved state", e);
            return defaults;
        }
    }
    return defaults;
}

let currentDay = loadState();

function saveState() {
    localStorage.setItem(SAVED_STATE_KEY, JSON.stringify(currentDay));
}

let result = null;
let stats = null;

const API_URL = 'http://localhost:8000/api';

// DOM Elements
const views = {
    input: document.getElementById('view-input'),
    results: document.getElementById('view-results'),
    memory: document.getElementById('view-memory')
};

const navBtns = {
    input: document.getElementById('nav-input'),
    results: document.getElementById('nav-results'),
    memory: document.getElementById('nav-memory')
};

// State Updates
function updateState(key, value) {
    currentDay[key] = value;
    saveState();
    updateUI();
}

function updateMeal(index, field, value) {
    currentDay.meals[index][field] = parseFloat(value) || 0;
    saveState();
    updateUI();
}

function addMeal() {
    currentDay.meals.push({ protein: 30, carbs: 50, fats: 20 });
    saveState();
    updateUI();
}

// UI Updates
function updateUI() {
    // Update Input Element Values (so they reflect saved state)
    document.getElementById('in-fasting').value = currentDay.fastingHours;
    document.getElementById('in-training').value = currentDay.trainingIntensity;
    document.getElementById('in-hunger-morning').value = currentDay.hungerMorning;
    document.getElementById('in-hunger-evening').value = currentDay.hungerEvening;
    document.getElementById('in-energy').value = currentDay.energyLevel;
    document.getElementById('in-calories').value = currentDay.calories;
    document.getElementById('in-weight-abs').value = currentDay.weight;
    document.getElementById('in-sleep').value = currentDay.sleepQuality;
    document.getElementById('in-weight').value = currentDay.weightChange;
    
    // Update Display Values (spans showing current value)
    document.getElementById('val-fasting').textContent = currentDay.fastingHours;
    document.getElementById('val-training').textContent = currentDay.trainingIntensity;
    document.getElementById('val-hunger-morning').textContent = currentDay.hungerMorning;
    document.getElementById('val-hunger-evening').textContent = currentDay.hungerEvening;
    document.getElementById('val-energy').textContent = currentDay.energyLevel;
    document.getElementById('val-calories').textContent = currentDay.calories;
    document.getElementById('val-weight-abs').textContent = currentDay.weight;
    document.getElementById('val-sleep').textContent = currentDay.sleepQuality;
    document.getElementById('val-weight').textContent = (currentDay.weightChange > 0 ? '+' : '') + currentDay.weightChange;

    // Update Meals List
    const mealsContainer = document.getElementById('meals-container');
    mealsContainer.innerHTML = '';

    if (currentDay.meals.length === 0) {
        mealsContainer.innerHTML = '<p class="empty-text">Nema unesenih obroka</p>';
        document.getElementById('macros-summary').classList.add('hidden');
    } else {
        currentDay.meals.forEach((meal, index) => {
            const mealEl = document.createElement('div');
            mealEl.className = 'meal-item';
            mealEl.innerHTML = `
                <span class="meal-label">Obrok ${index + 1}</span>
                <input type="number" placeholder="Proteini (g)" value="${meal.protein}" onchange="updateMeal(${index}, 'protein', this.value)">
                <input type="number" placeholder="UH (g)" value="${meal.carbs}" onchange="updateMeal(${index}, 'carbs', this.value)">
                <input type="number" placeholder="Masti (g)" value="${meal.fats}" onchange="updateMeal(${index}, 'fats', this.value)">
            `;
            mealsContainer.appendChild(mealEl);
        });

        const totalMacros = currentDay.meals.reduce((acc, meal) => ({
            protein: acc.protein + meal.protein,
            carbs: acc.carbs + meal.carbs,
            fats: acc.fats + meal.fats
        }), { protein: 0, carbs: 0, fats: 0 });

        document.getElementById('total-protein').textContent = totalMacros.protein;
        document.getElementById('total-carbs').textContent = totalMacros.carbs;
        document.getElementById('total-fats').textContent = totalMacros.fats;
        document.getElementById('macros-summary').classList.remove('hidden');
    }

    navBtns.results.disabled = !result;
    navBtns.memory.disabled = !stats;
}

function renderResults() {
    if (!result || !result.analysis) {
        console.warn('Cannot render results: missing result or analysis', result);
        return;
    }

    const analysis = result.analysis;

    // Confidence
    const confidence = analysis.confidence;
    document.getElementById('res-confidence').textContent =
        confidence === 'high' ? 'Visoka' : confidence === 'medium' ? 'Srednja' : 'Niska';

    // Metrics
    document.getElementById('res-consistency').textContent = (analysis.consistencyScore || 50).toFixed(0) + '%';
    document.getElementById('res-metabolic').textContent = (analysis.metabolicScore || 50).toFixed(0) + '%';

    // Get total days from stats if available, otherwise from analysis
    const totalDays = stats ? stats.totalDays : Math.ceil((analysis.learningProgress || 0) / 100 * 21);
    
    // Learning Progress - cap at 100% but show actual days
    const progress = totalDays >= 21 ? 100 : Math.min(100, (totalDays / 21) * 100);
    const progressBar = document.getElementById('res-learning-progress');
    progressBar.style.width = progress + '%';

    const progressText = document.getElementById('res-learning-text');
    if (totalDays >= 21) {
        progressText.textContent = `Optimizovano! (${totalDays} dana prikupljeno)`;
    } else {
        progressText.textContent = `Prikupljanje podataka (${totalDays}/21 dan)`;
    }

    const badge = document.getElementById('res-stage-badge');
    if (totalDays >= 21 || progress >= 100) {
        badge.textContent = 'Optimizovano';
        badge.className = 'badge badge-green';
    } else if (totalDays < 5 || progress < 25) {
        badge.textContent = 'Početnik';
        badge.className = 'badge badge-gray';
    } else {
        badge.textContent = 'Analiza uzoraka';
        badge.className = 'badge badge-blue';
    }

    const recList = document.getElementById('recommendations-list');
    recList.innerHTML = '';

    result.recommendations.forEach(rec => {
        const recEl = document.createElement('div');
        recEl.className = `rec-item type-${rec.type}`;
        recEl.innerHTML = `
            <i data-lucide="${rec.type === 'success' ? 'check-circle' : 'alert-circle'}" class="text-${rec.type === 'success' ? 'green' : 'indigo'}"></i>
            <div class="rec-content">
                <h3>${rec.title}</h3>
                <p>${rec.message}</p>
                ${rec.reasoning ? `<p class="rec-reasoning">Obrazloženje: ${rec.reasoning}</p>` : ''}
            </div>
        `;
        recList.appendChild(recEl);
    });

    lucide.createIcons();
}

function renderMemory() {
    if (!stats) return;

    document.getElementById('mem-total-days').textContent = stats.totalDays;

    // Render insights
    const insightsContainer = document.getElementById('insights-container');
    insightsContainer.innerHTML = '';
    if (stats.insights && stats.insights.length > 0) {
        stats.insights.forEach(insight => {
            const insightEl = document.createElement('div');
            insightEl.className = `insight-card insight-${insight.type || 'primary'}`;
            insightEl.innerHTML = `
                <h4>${insight.title}</h4>
                <p>${insight.content}</p>
            `;
            insightsContainer.appendChild(insightEl);
        });
    } else {
        insightsContainer.innerHTML = '<p class="empty-text">Još nema dovoljno podataka za uvide</p>';
    }

    const patternsList = document.getElementById('patterns-list');
    patternsList.innerHTML = '';

    if (stats.patterns.length === 0) {
        patternsList.innerHTML = '<p class="empty-text">Još nema dovoljno podataka za obrasce</p>';
    } else {
        stats.patterns.forEach(pattern => {
            const patEl = document.createElement('div');
            patEl.className = 'pattern-item';
            patEl.innerHTML = `
                <div class="pattern-context">${pattern.context}</div>
                <div class="pattern-stats">
                    <div>
                        <span class="text-gray-600">Pojavljivanja:</span>
                        <span class="ml-2 font-semibold">${pattern.count}</span>
                    </div>
                    <div>
                        <span class="text-gray-600">Prosječna nagrada:</span>
                        <span class="ml-2 font-semibold">${pattern.avgReward.toFixed(1)}</span>
                    </div>
                    <div>
                        <span class="text-gray-600">Prosječna energija:</span>
                        <span class="ml-2 font-semibold">${pattern.avgEnergy.toFixed(1)}/10</span>
                    </div>
                </div>
            `;
            patternsList.appendChild(patEl);
        });
    }
}

function renderLearningCurve() {
    const container = document.getElementById('learning-curve-container');
    
    if (!stats || !stats.trends || !Array.isArray(stats.trends) || stats.trends.length === 0) {
        container.innerHTML = '<p class="empty-text">Nedovoljno podataka za graf učenja</p>';
        console.log('No trends data:', stats);
        return;
    }

    container.innerHTML = '';

    // Filter out invalid data and ensure proper types
    const validTrends = stats.trends
        .filter(t => t && t.reward != null && t.date != null)
        .map(t => ({
            reward: parseFloat(t.reward) || 0,
            date: String(t.date || ''),
            energyLevel: parseInt(t.energyLevel) || 5
        }));

    if (validTrends.length === 0) {
        container.innerHTML = '<p class="empty-text">Nema validnih podataka za graf</p>';
        console.log('No valid trends after filtering:', stats.trends);
        return;
    }

    // Calculate min/max with proper fallbacks
    const rewards = validTrends.map(t => t.reward);
    const maxReward = rewards.length > 0 ? Math.max(...rewards) : 10;
    const minReward = rewards.length > 0 ? Math.min(...rewards) : -10;
    const range = maxReward - minReward || 1;
    
    console.log(`Graph data: ${validTrends.length} points, reward range: ${minReward} to ${maxReward}`);

    // Create SVG for line chart
    const chartWrapper = document.createElement('div');
    chartWrapper.className = 'learning-chart';
    
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('width', '100%');
    svg.setAttribute('height', '150');
    svg.setAttribute('viewBox', `0 0 ${Math.max(validTrends.length * 50, 400)} 150`);
    svg.style.overflow = 'visible';
    
    const padding = 30;
    const chartWidth = Math.max(validTrends.length * 50, 400) - (padding * 2);
    const chartHeight = 150 - (padding * 2);
    
    // Create line path
    const points = validTrends.map((point, index) => {
        const divisor = validTrends.length > 1 ? (validTrends.length - 1) : 1;
        const x = padding + (index / divisor) * chartWidth;
        const y = padding + chartHeight - ((point.reward - minReward) / range) * chartHeight;
        return { x, y, reward: point.reward, date: point.date };
    });
    
    // Draw the line (only if we have more than one point)
    if (points.length > 1) {
        const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        let pathData = `M ${points[0].x} ${points[0].y}`;
        for (let i = 1; i < points.length; i++) {
            pathData += ` L ${points[i].x} ${points[i].y}`;
        }
        path.setAttribute('d', pathData);
        path.setAttribute('fill', 'none');
        path.setAttribute('stroke', '#4f46e5');
        path.setAttribute('stroke-width', '3');
        path.setAttribute('stroke-linecap', 'round');
        path.setAttribute('stroke-linejoin', 'round');
        svg.appendChild(path);
    }
    
    // Draw points and labels
    points.forEach((point, index) => {
        // Draw circle at each point
        const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        circle.setAttribute('cx', point.x);
        circle.setAttribute('cy', point.y);
        circle.setAttribute('r', '4');
        circle.setAttribute('fill', '#4f46e5');
        circle.setAttribute('stroke', '#fff');
        circle.setAttribute('stroke-width', '2');
        circle.style.cursor = 'pointer';
        
        // Add tooltip
        const title = document.createElementNS('http://www.w3.org/2000/svg', 'title');
        title.textContent = `Reward: ${point.reward.toFixed(1)}`;
        circle.appendChild(title);
        
        svg.appendChild(circle);
        
        // Add date label at bottom
        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        let dateLabel = '';
        try {
            if (point.date.includes('-')) {
                const parts = point.date.split('-');
                if (parts.length >= 3) {
                    dateLabel = `${parts[1]}/${parts[2]}`;
                } else if (parts.length >= 2) {
                    dateLabel = parts[1];
                } else {
                    dateLabel = point.date;
                }
            } else {
                dateLabel = point.date;
            }
        } catch (e) {
            dateLabel = point.date || '';
        }
        
        text.setAttribute('x', point.x);
        text.setAttribute('y', 145);
        text.setAttribute('text-anchor', 'middle');
        text.setAttribute('font-size', '10');
        text.setAttribute('fill', '#6b7280');
        text.textContent = dateLabel;
        svg.appendChild(text);
    });
    
    chartWrapper.appendChild(svg);
    container.appendChild(chartWrapper);
    console.log(`Rendered learning curve line chart with ${validTrends.length} data points`);
}

function switchView(viewName) {
    // Hide all views
    Object.values(views).forEach(el => el.classList.add('hidden'));
    // Show selected view
    views[viewName].classList.remove('hidden');

    // Update nav buttons
    Object.values(navBtns).forEach(btn => btn.classList.remove('active'));
    navBtns[viewName].classList.add('active');

    // Render data if needed
    if (viewName === 'results') renderResults();
    if (viewName === 'memory') {
        // Ensure stats are loaded
        if (stats) {
            renderMemory();
            renderLearningCurve();
        } else {
            // Stats will be loaded by the click handler, then render
            setTimeout(() => {
                if (stats) {
                    renderMemory();
                    renderLearningCurve();
                }
            }, 100);
        }
    }
}

async function runAgentCycle() {
    try {
        const btn = document.getElementById('btn-run-agent');
        const originalText = btn.innerHTML;
        btn.innerHTML = 'Obrada...';
        btn.disabled = true;

        // 1. Analyze
        const analyzeResponse = await fetch(`${API_URL}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(currentDay)
        });
        
        if (!analyzeResponse.ok) {
            const errorText = await analyzeResponse.text();
            throw new Error(`Analyze failed: ${analyzeResponse.status} - ${errorText}`);
        }
        
        result = await analyzeResponse.json();
        
        // Validate response structure
        if (!result || !result.analysis) {
            console.error('Invalid response structure:', result);
            throw new Error('Invalid response from analyze endpoint');
        }

        // 2. Learn - Save current day with today's date
        const dayToLearn = {
            ...currentDay,
            date: new Date().toISOString().split('T')[0] // Add today's date in YYYY-MM-DD format
        };
        await fetch(`${API_URL}/learn`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(dayToLearn)
        });
        
        // Save current state after learning
        saveState();

        // 3. Get Stats
        const statsResponse = await fetch(`${API_URL}/memory`);
        if (!statsResponse.ok) {
            throw new Error(`Memory stats failed: ${statsResponse.status}`);
        }
        stats = await statsResponse.json();
        console.log('Stats loaded:', stats);

        btn.innerHTML = originalText;
        btn.disabled = false;

        updateUI();
        // Switch to results view after stats are loaded
        switchView('results');

    } catch (error) {
        console.error('Error running agent:', error);
        alert('Greška u komunikaciji sa serverom. Provjerite da li je Python backend pokrenut.');
        document.getElementById('btn-run-agent').disabled = false;
        document.getElementById('btn-run-agent').innerHTML = '<i data-lucide="zap" class="icon-medium"></i> Pokreni Agent Ciklus';
        lucide.createIcons();
    }
}

async function loadMemoryStats() {
    try {
        const statsResponse = await fetch(`${API_URL}/memory`);
        if (!statsResponse.ok) {
            throw new Error(`HTTP error! status: ${statsResponse.status}`);
        }
        stats = await statsResponse.json();
        console.log('Loaded memory stats:', stats);
        console.log('Trends data:', stats.trends);
        updateUI();
    } catch (error) {
        console.error('Error loading stats:', error);
        stats = null;
    }
}

function preFillData() {
    currentDay = {
        fastingHours: 14 + Math.floor(Math.random() * 6),
        meals: [
            { protein: 30 + Math.floor(Math.random() * 20), carbs: 40 + Math.floor(Math.random() * 40), fats: 20 + Math.floor(Math.random() * 20) }
        ],
        calories: 1800 + Math.floor(Math.random() * 800),
        weight: currentDay.weight + (Math.random() * 0.2 - 0.1),
        sleepQuality: 6 + Math.floor(Math.random() * 4),
        hungerMorning: 3 + Math.floor(Math.random() * 5),
        hungerEvening: 3 + Math.floor(Math.random() * 5),
        energyLevel: 4 + Math.floor(Math.random() * 6),
        trainingIntensity: Math.floor(Math.random() * 10),
        weightChange: (Math.random() * 0.4 - 0.2).toFixed(1)
    };
    saveState();
    updateUI();
}

// Event Listeners
document.getElementById('in-fasting').addEventListener('input', (e) => updateState('fastingHours', parseInt(e.target.value)));
document.getElementById('in-training').addEventListener('input', (e) => updateState('trainingIntensity', parseInt(e.target.value)));
document.getElementById('in-hunger-morning').addEventListener('input', (e) => updateState('hungerMorning', parseInt(e.target.value)));
document.getElementById('in-hunger-evening').addEventListener('input', (e) => updateState('hungerEvening', parseInt(e.target.value)));
document.getElementById('in-energy').addEventListener('input', (e) => updateState('energyLevel', parseInt(e.target.value)));
document.getElementById('in-calories').addEventListener('input', (e) => updateState('calories', parseInt(e.target.value)));
document.getElementById('in-weight-abs').addEventListener('input', (e) => updateState('weight', parseFloat(e.target.value)));
document.getElementById('in-sleep').addEventListener('input', (e) => updateState('sleepQuality', parseInt(e.target.value)));
document.getElementById('in-weight').addEventListener('input', (e) => updateState('weightChange', parseFloat(e.target.value)));

document.getElementById('btn-add-meal').addEventListener('click', addMeal);
document.getElementById('btn-run-agent').addEventListener('click', runAgentCycle);
document.getElementById('btn-pre-fill')?.addEventListener('click', preFillData);

navBtns.input.addEventListener('click', () => switchView('input'));
navBtns.results.addEventListener('click', () => switchView('results'));
navBtns.memory.addEventListener('click', async () => {
    await loadMemoryStats();
    switchView('memory');
});

// Initialize UI with saved state
function initializeUI() {
    // Load saved state
    currentDay = loadState();
    
    // Update all UI elements with saved values
    updateUI();
    
    // Initialize icons
    lucide.createIcons();
    
    // Load memory stats
    loadMemoryStats();
}

// Initial
initializeUI();
