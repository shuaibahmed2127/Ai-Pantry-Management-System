/**
 * AI Pantry Management System - Frontend App Logic
 * Manages API calls, state management, search/filter, UI rendering & Chart.js charts.
 */

// Global State
let pantryItems = [];
let categoryChart = null;
let statusChart = null;

document.addEventListener("DOMContentLoaded", () => {
    initNavigation();
    initDateInputs();
    loadDashboardStats();
    loadPantryItems();
});

// NAVIGATION TAB SWITCHER
function initNavigation() {
    const navLinks = document.querySelectorAll(".nav-link");
    navLinks.forEach(link => {
        link.addEventListener("click", (e) => {
            e.preventDefault();
            const targetSection = link.getAttribute("data-section");
            switchSection(targetSection);
        });
    });
}

function switchSection(sectionId) {
    // Update active nav link
    document.querySelectorAll(".nav-link").forEach(link => {
        if (link.getAttribute("data-section") === sectionId) {
            link.classList.add("active");
        } else {
            link.classList.remove("active");
        }
    });

    // Update active content section
    document.querySelectorAll(".content-section").forEach(section => {
        if (section.id === sectionId) {
            section.classList.add("active");
        } else {
            section.classList.remove("active");
        }
    });

    // Trigger section specific loads
    if (sectionId === "dashboard-section") {
        loadDashboardStats();
    } else if (sectionId === "view-pantry-section") {
        loadPantryItems();
    } else if (sectionId === "analytics-section") {
        renderAnalyticsCharts();
    } else if (sectionId === "shopping-section") {
        loadShoppingListIfNeeded();
    }
}

// DATE INPUT DEFAULT INITIALIZATION
function initDateInputs() {
    const today = new Date().toISOString().split("T")[0];
    const purchaseInput = document.getElementById("purchase-date");
    const expiryInput = document.getElementById("expiry-date");

    if (purchaseInput && !purchaseInput.value) purchaseInput.value = today;
    
    // Default expiry 7 days from today
    if (expiryInput && !expiryInput.value) {
        const nextWeek = new Date();
        nextWeek.setDate(nextWeek.getDate() + 7);
        expiryInput.value = nextWeek.toISOString().split("T")[0];
    }
}

// GET API KEY IF ENTERED
function getApiKey() {
    const keyInput = document.getElementById("gemini-key");
    return keyInput ? keyInput.value.trim() : "";
}

// DASHBOARD DATA LOAD
async function loadDashboardStats() {
    try {
        const res = await fetch("/api/dashboard/stats");
        const data = await res.json();

        if (data.success) {
            const stats = data.stats;
            document.getElementById("stat-total").innerText = stats.total_items;
            document.getElementById("stat-fresh").innerText = stats.fresh_count;
            document.getElementById("stat-expiring").innerText = stats.expiring_soon_count;
            document.getElementById("stat-expired").innerText = stats.expired_count;

            // Health Score Gauge
            const healthScore = stats.health_score;
            const healthVal = document.getElementById("health-score-val");
            const healthCircle = document.getElementById("health-circle");
            if (healthVal && healthCircle) {
                healthVal.innerText = `${healthScore}%`;
                healthCircle.style.setProperty("--health-percent", healthScore);
            }

            // Notifications Feed
            renderNotifications(stats.notifications);

            // Urgent Items Grid
            renderUrgentItems(stats.expiring_items);
        }
    } catch (err) {
        console.error("Error loading dashboard stats:", err);
    }
}

function renderNotifications(notifications) {
    const container = document.getElementById("notifications-container");
    if (!container) return;

    if (!notifications || notifications.length === 0) {
        container.innerHTML = `
            <div class="notification-item" style="border-left: 4px solid var(--status-fresh);">
                <i class="fa-solid fa-circle-check" style="color: var(--status-fresh); font-size: 1.2rem;"></i>
                <div>
                    <strong>Pantry in Great Shape!</strong>
                    <div style="font-size: 0.85rem; color: var(--text-secondary);">No immediate expiry warnings or expired items detected.</div>
                </div>
            </div>
        `;
        return;
    }

    container.innerHTML = notifications.map(n => `
        <div class="notification-item ${n.type}">
            <i class="fa-solid ${n.type === 'error' ? 'fa-circle-xmark' : 'fa-triangle-exclamation'}" style="color: ${n.type === 'error' ? 'var(--status-danger)' : 'var(--status-warning)'}; font-size: 1.3rem;"></i>
            <div style="flex: 1;">
                <strong style="color: #0f172a;">${n.title}</strong>
                <div style="font-size: 0.85rem; color: var(--text-secondary); margin-top: 2px;">${n.message}</div>
            </div>
            <button class="btn btn-sm btn-secondary" onclick="switchSection('recipes-section')">
                <i class="fa-solid fa-wand-magic-sparkles"></i> Cook Recipe
            </button>
        </div>
    `).join("");
}

function renderUrgentItems(items) {
    const grid = document.getElementById("dashboard-urgent-grid");
    if (!grid) return;

    if (!items || items.length === 0) {
        grid.innerHTML = `
            <div style="grid-column: 1 / -1; padding: 20px; text-align: center; background: var(--bg-card); border-radius: var(--radius-lg); color: var(--text-secondary);">
                🎉 Awesome! No expiring or expired items right now.
            </div>
        `;
        return;
    }

    grid.innerHTML = items.slice(0, 4).map(item => createFoodCardHTML(item)).join("");
}

// PANTRY CARDS DATA LOAD & FILTERING
async function loadPantryItems() {
    try {
        const search = document.getElementById("pantry-search")?.value || "";
        const category = document.getElementById("filter-category")?.value || "All";
        const location = document.getElementById("filter-location")?.value || "All";
        const status = document.getElementById("filter-status")?.value || "All";

        const url = `/api/items?search=${encodeURIComponent(search)}&category=${encodeURIComponent(category)}&location=${encodeURIComponent(location)}&status=${encodeURIComponent(status)}`;
        const res = await fetch(url);
        const data = await res.json();

        if (data.success) {
            pantryItems = data.items;
            renderPantryCards(pantryItems);
        }
    } catch (err) {
        console.error("Error loading pantry items:", err);
    }
}

function filterPantry() {
    loadPantryItems();
}

function renderPantryCards(items) {
    const grid = document.getElementById("pantry-cards-grid");
    if (!grid) return;

    if (!items || items.length === 0) {
        grid.innerHTML = `
            <div style="grid-column: 1 / -1; padding: 60px; text-align: center; background: var(--bg-card); border-radius: var(--radius-lg); color: var(--text-secondary);">
                <i class="fa-solid fa-box-open" style="font-size: 3rem; margin-bottom: 16px; color: var(--text-muted);"></i>
                <h3>No food items found</h3>
                <p style="font-size: 0.9rem; margin-top: 6px;">Try adjusting your search criteria or add a new food item.</p>
                <button class="btn btn-primary" style="margin-top: 16px;" onclick="switchSection('add-item-section')">
                    <i class="fa-solid fa-plus"></i> Add Item Now
                </button>
            </div>
        `;
        return;
    }

    grid.innerHTML = items.map(item => createFoodCardHTML(item)).join("");
}

function createFoodCardHTML(item) {
    let statusClass = "fresh";
    if (item.status === "Expiring Soon") statusClass = "expiring-soon";
    if (item.status === "Expired") statusClass = "expired";

    return `
        <div class="food-card" data-id="${item.id}">
            <div class="food-card-header">
                <div class="food-emoji">${item.emoji}</div>
                <span class="status-badge ${statusClass}">
                    ${item.status_indicator} ${item.status}
                </span>
            </div>

            <div class="food-name">${item.name}</div>
            <div class="food-category">
                <i class="fa-solid fa-tag"></i> ${item.category} • <i class="fa-solid fa-location-dot"></i> ${item.storage_location}
            </div>

            <div class="food-details">
                <div class="detail-row">
                    <span>Quantity:</span>
                    <strong style="color: #0f172a;">${item.quantity} ${item.unit}</strong>
                </div>
                <div class="detail-row">
                    <span>Expiry Date:</span>
                    <span>${item.expiry_date}</span>
                </div>
                <div class="detail-row">
                    <span>Status:</span>
                    <span class="days-tag">${item.days_label}</span>
                </div>
                ${item.notes ? `<div style="font-size: 0.8rem; color: var(--text-muted); margin-top: 4px; font-style: italic;">"${item.notes}"</div>` : ''}
            </div>

            <div class="food-card-actions">
                <button class="btn btn-sm btn-secondary" onclick="openEditModal(${item.id})">
                    <i class="fa-solid fa-pen"></i> Edit
                </button>
                <button class="btn btn-sm btn-danger" onclick="handleDeleteItem(${item.id}, '${item.name.replace(/'/g, "\\'")}')">
                    <i class="fa-solid fa-trash"></i> Delete
                </button>
            </div>
        </div>
    `;
}

// ADD FOOD ITEM FORM HANDLER
async function handleAddFood(e) {
    e.preventDefault();

    const name = document.getElementById("food-name").value.trim();
    const category = document.getElementById("food-category").value;
    const storage_location = document.getElementById("storage-location").value;
    const quantity = parseFloat(document.getElementById("food-quantity").value);
    const unit = document.getElementById("food-unit").value;
    const purchase_date = document.getElementById("purchase-date").value;
    const expiry_date = document.getElementById("expiry-date").value;
    const notes = document.getElementById("food-notes").value.trim();

    if (!name || !category || !purchase_date || !expiry_date) {
        alert("Please fill in all required fields!");
        return;
    }

    try {
        const res = await fetch("/api/items", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                name, category, storage_location, quantity, unit, purchase_date, expiry_date, notes
            })
        });

        const data = await res.json();
        if (data.success) {
            alert("✅ " + data.message);
            document.getElementById("add-food-form").reset();
            initDateInputs();
            switchSection("view-pantry-section");
        } else {
            alert("❌ Error: " + data.error);
        }
    } catch (err) {
        console.error("Error adding food:", err);
        alert("Failed to connect to server.");
    }
}

// EDIT MODAL HANDLERS
async function openEditModal(itemId) {
    try {
        const res = await fetch(`/api/items/${itemId}`);
        const data = await res.json();

        if (data.success) {
            const item = data.item;
            document.getElementById("edit-item-id").value = item.id;
            document.getElementById("edit-food-name").value = item.name;
            document.getElementById("edit-food-category").value = item.category;
            document.getElementById("edit-storage-location").value = item.storage_location;
            document.getElementById("edit-food-quantity").value = item.quantity;
            document.getElementById("edit-food-unit").value = item.unit;
            document.getElementById("edit-purchase-date").value = item.purchase_date;
            document.getElementById("edit-expiry-date").value = item.expiry_date;
            document.getElementById("edit-food-notes").value = item.notes || "";

            document.getElementById("edit-modal").classList.add("active");
        }
    } catch (err) {
        console.error("Error fetching item for edit:", err);
    }
}

function closeEditModal() {
    document.getElementById("edit-modal").classList.remove("active");
}

async function handleSaveEdit(e) {
    e.preventDefault();
    const itemId = document.getElementById("edit-item-id").value;

    const payload = {
        name: document.getElementById("edit-food-name").value.trim(),
        category: document.getElementById("edit-food-category").value,
        storage_location: document.getElementById("edit-storage-location").value,
        quantity: parseFloat(document.getElementById("edit-food-quantity").value),
        unit: document.getElementById("edit-food-unit").value,
        purchase_date: document.getElementById("edit-purchase-date").value,
        expiry_date: document.getElementById("edit-expiry-date").value,
        notes: document.getElementById("edit-food-notes").value.trim()
    };

    try {
        const res = await fetch(`/api/items/${itemId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        if (data.success) {
            closeEditModal();
            loadPantryItems();
            loadDashboardStats();
        } else {
            alert("❌ Error: " + data.error);
        }
    } catch (err) {
        console.error("Error updating item:", err);
    }
}

// DELETE ITEM HANDLER
async function handleDeleteItem(itemId, itemName) {
    if (confirm(`Are you sure you want to delete "${itemName}" from your pantry database permanently?`)) {
        try {
            const res = await fetch(`/api/items/${itemId}`, { method: "DELETE" });
            const data = await res.json();

            if (data.success) {
                loadPantryItems();
                loadDashboardStats();
            } else {
                alert("❌ Delete failed: " + data.error);
            }
        } catch (err) {
            console.error("Error deleting item:", err);
        }
    }
}

// AI RECIPE GENERATOR
async function triggerAIRecipes() {
    const container = document.getElementById("recipes-container");
    const btn = document.getElementById("btn-generate-recipes");
    
    container.innerHTML = `
        <div style="grid-column: 1 / -1; text-align: center; padding: 60px;">
            <i class="fa-solid fa-spinner fa-spin" style="font-size: 3rem; color: var(--accent-indigo); margin-bottom: 16px;"></i>
            <h3>Asking Gemini AI for Zero-Waste Recipes...</h3>
            <p style="color: var(--text-secondary); margin-top: 6px;">Analyzing your expiring ingredients to eliminate waste!</p>
        </div>
    `;
    btn.disabled = true;

    try {
        const apiKey = getApiKey();
        const res = await fetch("/api/ai/recipes", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ api_key: apiKey })
        });
        const data = await res.json();

        if (data.success && data.recipes) {
            renderRecipes(data.recipes);
        } else {
            container.innerHTML = `<div style="grid-column: 1 / -1; padding: 20px; background: rgba(239, 68, 68, 0.1); border-radius: var(--radius-lg); color: var(--status-danger);">Error: ${data.error}</div>`;
        }
    } catch (err) {
        console.error("Error generating AI recipes:", err);
        container.innerHTML = `<div style="grid-column: 1 / -1; padding: 20px; text-align: center; color: var(--status-danger);">Failed to generate AI recipes. Check your connection.</div>`;
    } finally {
        btn.disabled = false;
    }
}

function renderRecipes(recipes) {
    const container = document.getElementById("recipes-container");
    if (!recipes || recipes.length === 0) {
        container.innerHTML = `<div style="grid-column: 1 / -1; text-align: center; padding: 40px; color: var(--text-secondary);">No recipes generated.</div>`;
        return;
    }

    container.innerHTML = recipes.map(r => `
        <div class="recipe-card">
            <div class="recipe-header">
                <div class="recipe-title">${r.title}</div>
            </div>

            <div class="recipe-badges">
                <span class="badge"><i class="fa-regular fa-clock"></i> Prep: ${r.prep_time || '10 mins'}</span>
                <span class="badge"><i class="fa-solid fa-fire"></i> Cook: ${r.cook_time || '15 mins'}</span>
                <span class="badge" style="background: rgba(99, 102, 241, 0.2); color: #a5b4fc;"><i class="fa-solid fa-gauge-high"></i> ${r.difficulty || 'Easy'}</span>
            </div>

            ${r.waste_reduction_tip ? `
                <div class="waste-tip">
                    <i class="fa-solid fa-leaf"></i> <strong>Zero Waste Tip:</strong> ${r.waste_reduction_tip}
                </div>
            ` : ''}

            <div>
                <strong style="font-size: 0.9rem; color: var(--text-primary);"><i class="fa-solid fa-basket-shopping"></i> Ingredients Used:</strong>
                <div style="display: flex; gap: 6px; flex-wrap: wrap; margin-top: 6px;">
                    ${r.ingredients_used.map(ing => `<span style="background: rgba(16, 185, 129, 0.15); color: var(--status-fresh); padding: 4px 10px; border-radius: 12px; font-size: 0.8rem; font-weight: 500;">✓ ${ing}</span>`).join("")}
                </div>
            </div>

            <div class="recipe-instructions">
                <strong style="font-size: 0.9rem; color: var(--text-primary); margin-bottom: 8px; display: block;"><i class="fa-solid fa-list-check"></i> Instructions:</strong>
                <ol>
                    ${r.instructions.map(step => `<li>${step}</li>`).join("")}
                </ol>
            </div>
        </div>
    `).join("");
}

// SMART SHOPPING LIST
async function loadShoppingListIfNeeded() {
    const container = document.getElementById("shopping-container");
    if (!container.hasChildNodes() || container.children.length === 0) {
        triggerAIShoppingList();
    }
}

async function triggerAIShoppingList() {
    const container = document.getElementById("shopping-container");
    container.innerHTML = `
        <div style="text-align: center; padding: 60px; background: var(--bg-card); border-radius: var(--radius-lg);">
            <i class="fa-solid fa-spinner fa-spin" style="font-size: 3rem; color: var(--accent-indigo); margin-bottom: 16px;"></i>
            <h3>Gemini AI is analyzing pantry inventory...</h3>
            <p style="color: var(--text-secondary); margin-top: 6px;">Building your smart grocery restock list!</p>
        </div>
    `;

    try {
        const apiKey = getApiKey();
        const res = await fetch("/api/ai/shopping-list", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ api_key: apiKey })
        });

        const data = await res.json();
        if (data.success && data.shopping_list) {
            renderShoppingList(data.shopping_list);
        } else {
            container.innerHTML = `<div style="padding: 20px; color: var(--status-danger);">Error generating shopping list: ${data.error}</div>`;
        }
    } catch (err) {
        console.error("Error generating shopping list:", err);
    }
}

function renderShoppingList(listData) {
    const container = document.getElementById("shopping-container");
    if (!listData || !listData.categories) {
        container.innerHTML = `<div style="padding: 20px; color: var(--text-secondary);">No shopping items suggested.</div>`;
        return;
    }

    let html = `
        <div class="ai-hero-banner" style="margin-bottom: 0;">
            <div>
                <h3>🤖 AI Pantry Restock Advice</h3>
                <p>${listData.recommendation_summary || 'Here are recommended grocery items based on your current pantry inventory.'}</p>
            </div>
        </div>
    `;

    html += listData.categories.map(cat => `
        <div class="shopping-aisle-card">
            <div class="aisle-title">${cat.aisle}</div>
            <ul class="shopping-item-list">
                ${cat.items.map((item, idx) => `
                    <li class="shopping-item">
                        <i class="fa-solid fa-basket-shopping" style="color: var(--accent-indigo); font-size: 1.1rem;"></i>
                        <div style="flex: 1;">
                            <strong style="color: #0f172a;">${item.name}</strong> 
                            <span style="color: var(--accent-indigo); font-weight: 600;">(${item.suggested_qty})</span>
                            <div class="item-reason"><i class="fa-solid fa-circle-info"></i> ${item.reason}</div>
                        </div>
                    </li>
                `).join("")}
            </ul>
        </div>
    `).join("");

    container.innerHTML = html;
}

// ANALYTICS CHARTS RENDERING
async function renderAnalyticsCharts() {
    try {
        const res = await fetch("/api/dashboard/stats");
        const data = await res.json();

        if (!data.success) return;
        const stats = data.stats;

        // Register ChartDataLabels plugin if available
        if (typeof ChartDataLabels !== 'undefined' && typeof Chart !== 'undefined') {
            Chart.register(ChartDataLabels);
        }

        // Categories Pie / Doughnut Chart
        const catCanvas = document.getElementById("chart-categories");
        if (catCanvas) {
            const catLabels = Object.keys(stats.category_counts);
            const catValues = Object.values(stats.category_counts);

            if (categoryChart) categoryChart.destroy();
            categoryChart = new Chart(catCanvas, {
                type: 'pie',
                data: {
                    labels: catLabels,
                    datasets: [{
                        data: catValues,
                        backgroundColor: [
                            '#4f46e5', '#059669', '#d97706', '#dc2626', 
                            '#7c3aed', '#db2777', '#0d9488', '#ea580c'
                        ],
                        borderColor: '#ffffff',
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom', labels: { color: '#334155', font: { weight: '600', size: 12 } } },
                        datalabels: {
                            color: '#ffffff',
                            font: { weight: 'bold', size: 12 },
                            formatter: (value, context) => {
                                const label = context.chart.data.labels[context.dataIndex];
                                return `${label}\n${value}`;
                            },
                            textAlign: 'center'
                        }
                    }
                }
            });
        }

        // Status Bar Chart
        const statusCanvas = document.getElementById("chart-statuses");
        if (statusCanvas) {
            if (statusChart) statusChart.destroy();
            statusChart = new Chart(statusCanvas, {
                type: 'bar',
                data: {
                    labels: ['Fresh 🟢', 'Expiring Soon 🟡', 'Expired 🔴'],
                    datasets: [{
                        label: 'Food Items Count',
                        data: [stats.fresh_count, stats.expiring_soon_count, stats.expired_count],
                        backgroundColor: ['#059669', '#d97706', '#dc2626'],
                        borderRadius: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    layout: {
                        padding: {
                            top: 28
                        }
                    },
                    scales: {
                        y: { 
                            beginAtZero: true, 
                            suggestedMax: Math.max(stats.fresh_count, stats.expiring_soon_count, stats.expired_count) + 2,
                            ticks: { stepSize: 1, color: '#475569', font: { weight: '600' } }, 
                            grid: { color: 'rgba(0,0,0,0.06)' } 
                        },
                        x: { ticks: { color: '#475569', font: { weight: '600' } }, grid: { display: false } }
                    },
                    plugins: {
                        legend: { display: false },
                        datalabels: {
                            anchor: 'end',
                            align: 'top',
                            color: '#0f172a',
                            font: { weight: 'bold', size: 14 },
                            formatter: (val) => val
                        }
                    }
                }
            });
        }

    } catch (err) {
        console.error("Error rendering analytics charts:", err);
    }
}

