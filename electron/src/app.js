/**
 * DNS Guardian - Electron Renderer Process
 * Handles UI interactions and API communication with FastAPI backend
 */

const API_BASE_URL = 'http://127.0.0.1:8000';

// DOM Elements
const navItems = document.querySelectorAll('.nav-item');
const sections = document.querySelectorAll('.section');
const pageTitle = document.getElementById('page-title');
const pageSubtitle = document.getElementById('page-subtitle');
const refreshBtn = document.getElementById('refresh-btn');

// Dashboard elements
const totalQueriesEl = document.getElementById('total-queries');
const blockedQueriesEl = document.getElementById('blocked-queries');
const allowedQueriesEl = document.getElementById('allowed-queries');
const blacklistedCountEl = document.getElementById('blacklisted-count');
const whitelistedCountEl = document.getElementById('whitelisted-count');
const recentLogsBody = document.getElementById('recent-logs-body');

// Blacklist elements
const blacklistInput = document.getElementById('blacklist-input');
const addBlacklistBtn = document.getElementById('add-blacklist-btn');
const blacklistBody = document.getElementById('blacklist-body');

// Whitelist elements
const whitelistInput = document.getElementById('whitelist-input');
const addWhitelistBtn = document.getElementById('add-whitelist-btn');
const whitelistBody = document.getElementById('whitelist-body');

// Logs elements
const logsBody = document.getElementById('logs-body');
const clearLogsBtn = document.getElementById('clear-logs-btn');

// API Helper Functions
async function apiRequest(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Request Error:', error);
        throw error;
    }
}

// Navigation
function setupNavigation() {
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const section = item.dataset.section;
            
            // Update active nav item
            navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');
            
            // Show corresponding section
            sections.forEach(sec => sec.classList.remove('active'));
            document.getElementById(`${section}-section`).classList.add('active');
            
            // Update page title
            updatePageTitle(section);
            
            // Load section data
            loadSectionData(section);
        });
    });
}

function updatePageTitle(section) {
    const titles = {
        dashboard: { title: 'Dashboard', subtitle: 'Real-time DNS filtering statistics' },
        blacklist: { title: 'Blacklist Management', subtitle: 'Manage blocked domains' },
        whitelist: { title: 'Whitelist Management', subtitle: 'Manage allowed domains' },
        logs: { title: 'DNS Query Logs', subtitle: 'View all DNS query history' }
    };
    
    pageTitle.textContent = titles[section].title;
    pageSubtitle.textContent = titles[section].subtitle;
}

// Load Section Data
async function loadSectionData(section) {
    switch(section) {
        case 'dashboard':
            await loadDashboardStats();
            await loadRecentLogs();
            break;
        case 'blacklist':
            await loadBlacklist();
            break;
        case 'whitelist':
            await loadWhitelist();
            break;
        case 'logs':
            await loadLogs();
            break;
    }
}

// Dashboard Functions
async function loadDashboardStats() {
    try {
        const stats = await apiRequest('/logs/stats');
        
        totalQueriesEl.textContent = stats.total_queries.toLocaleString();
        blockedQueriesEl.textContent = stats.blocked_queries.toLocaleString();
        allowedQueriesEl.textContent = stats.allowed_queries.toLocaleString();
        blacklistedCountEl.textContent = stats.blacklisted_domains.toLocaleString();
        whitelistedCountEl.textContent = stats.whitelisted_domains.toLocaleString();
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

async function loadRecentLogs() {
    try {
        const data = await apiRequest('/logs?limit=5');
        renderLogsTable(data.logs, recentLogsBody);
    } catch (error) {
        console.error('Error loading recent logs:', error);
        recentLogsBody.innerHTML = '<tr><td colspan="4" class="no-data">Error loading logs</td></tr>';
    }
}

// Blacklist Functions
async function loadBlacklist() {
    try {
        const data = await apiRequest('/blacklist');
        renderDomainTable(data.domains, blacklistBody, 'blacklist');
    } catch (error) {
        console.error('Error loading blacklist:', error);
        blacklistBody.innerHTML = '<tr><td colspan="2" class="no-data">Error loading blacklist</td></tr>';
    }
}

async function addToBlacklist() {
    const domain = blacklistInput.value.trim();
    
    if (!domain) {
        alert('Please enter a domain');
        return;
    }
    
    try {
        await apiRequest('/blacklist/add', {
            method: 'POST',
            body: JSON.stringify({ domain })
        });
        
        blacklistInput.value = '';
        await loadBlacklist();
        await loadDashboardStats();
    } catch (error) {
        console.error('Error adding to blacklist:', error);
        alert('Error adding domain to blacklist');
    }
}

async function removeFromBlacklist(domain) {
    try {
        await apiRequest('/blacklist/remove', {
            method: 'DELETE',
            body: JSON.stringify({ domain })
        });
        
        await loadBlacklist();
        await loadDashboardStats();
    } catch (error) {
        console.error('Error removing from blacklist:', error);
        alert('Error removing domain from blacklist');
    }
}

// Whitelist Functions
async function loadWhitelist() {
    try {
        const data = await apiRequest('/whitelist');
        renderDomainTable(data.domains, whitelistBody, 'whitelist');
    } catch (error) {
        console.error('Error loading whitelist:', error);
        whitelistBody.innerHTML = '<tr><td colspan="2" class="no-data">Error loading whitelist</td></tr>';
    }
}

async function addToWhitelist() {
    const domain = whitelistInput.value.trim();
    
    if (!domain) {
        alert('Please enter a domain');
        return;
    }
    
    try {
        await apiRequest('/whitelist/add', {
            method: 'POST',
            body: JSON.stringify({ domain })
        });
        
        whitelistInput.value = '';
        await loadWhitelist();
        await loadDashboardStats();
    } catch (error) {
        console.error('Error adding to whitelist:', error);
        alert('Error adding domain to whitelist');
    }
}

async function removeFromWhitelist(domain) {
    try {
        await apiRequest('/whitelist/remove', {
            method: 'DELETE',
            body: JSON.stringify({ domain })
        });
        
        await loadWhitelist();
        await loadDashboardStats();
    } catch (error) {
        console.error('Error removing from whitelist:', error);
        alert('Error removing domain from whitelist');
    }
}

// Logs Functions
async function loadLogs() {
    try {
        const data = await apiRequest('/logs?limit=100');
        renderLogsTable(data.logs, logsBody);
    } catch (error) {
        console.error('Error loading logs:', error);
        logsBody.innerHTML = '<tr><td colspan="4" class="no-data">Error loading logs</td></tr>';
    }
}

async function clearLogs() {
    if (!confirm('Are you sure you want to clear all logs?')) {
        return;
    }
    
    try {
        await apiRequest('/logs/clear', {
            method: 'DELETE'
        });
        
        await loadLogs();
        await loadDashboardStats();
    } catch (error) {
        console.error('Error clearing logs:', error);
        alert('Error clearing logs');
    }
}

// Render Functions
function renderLogsTable(logs, tbody) {
    if (!logs || logs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="no-data">No logs available</td></tr>';
        return;
    }
    
    tbody.innerHTML = logs.map(log => {
        const statusClass = getStatusClass(log.action);
        const formattedTime = formatTimestamp(log.timestamp);
        
        return `
            <tr>
                <td>${escapeHtml(log.domain)}</td>
                <td>${formattedTime}</td>
                <td class="${statusClass}">${formatAction(log.action)}</td>
                <td>${log.client_ip}</td>
            </tr>
        `;
    }).join('');
}

function renderDomainTable(domains, tbody, type) {
    if (!domains || domains.length === 0) {
        tbody.innerHTML = `<tr><td colspan="2" class="no-data">No domains in ${type}</td></tr>`;
        return;
    }
    
    tbody.innerHTML = domains.map(domain => `
        <tr>
            <td>${escapeHtml(domain)}</td>
            <td>
                <button class="btn-delete" onclick="removeFrom${type.charAt(0).toUpperCase() + type.slice(1)}('${escapeHtml(domain)}')">
                    Remove
                </button>
            </td>
        </tr>
    `).join('');
}

function getStatusClass(action) {
    if (action === 'allowed') return 'status-allowed';
    if (action === 'blocked_rmm') return 'status-blocked-rmm';
    return 'status-blocked';
}

function formatAction(action) {
    const actions = {
        'allowed': '✓ Allowed',
        'blocked_blacklist': '✗ Blocked (Blacklist)',
        'blocked_not_whitelisted': '✗ Blocked (Not Whitelisted)',
        'blocked_rmm': '✗ Blocked (RMM)'
    };
    return actions[action] || action;
}

function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleString();
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Event Listeners
function setupEventListeners() {
    // Refresh button
    refreshBtn.addEventListener('click', () => {
        const activeSection = document.querySelector('.section.active');
        const sectionId = activeSection.id.replace('-section', '');
        loadSectionData(sectionId);
    });
    
    // Blacklist
    addBlacklistBtn.addEventListener('click', addToBlacklist);
    blacklistInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') addToBlacklist();
    });
    
    // Whitelist
    addWhitelistBtn.addEventListener('click', addToWhitelist);
    whitelistInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') addToWhitelist();
    });
    
    // Logs
    clearLogsBtn.addEventListener('click', clearLogs);
}

// Auto-refresh logs every 5 seconds
let autoRefreshInterval;

function startAutoRefresh() {
    autoRefreshInterval = setInterval(() => {
        const activeSection = document.querySelector('.section.active');
        if (activeSection && activeSection.id === 'dashboard-section') {
            loadDashboardStats();
            loadRecentLogs();
        }
    }, 5000);
}

function stopAutoRefresh() {
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupNavigation();
    setupEventListeners();
    loadSectionData('dashboard');
    startAutoRefresh();
});

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    stopAutoRefresh();
});
