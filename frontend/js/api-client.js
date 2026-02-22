// ==================================
// Real-Time API Client with WebSocket
// ==================================

class SentinelAPI {
    constructor(baseUrl = 'http://localhost:8000', apiKey = null) {
        this.baseUrl = baseUrl;
        this.apiKey = apiKey;
        this.ws = null;
        this.wsReconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.eventHandlers = {
            log: [],
            incident: [],
            metrics: [],
            connect: [],
            disconnect: []
        };
    }

    // ==========================================
    // HTTP Methods
    // ==========================================

    async request(endpoint, options = {}) {
        const headers = {
            'Content-Type': 'application/json',
            ...(this.apiKey && { 'X-API-Key': this.apiKey }),
            ...options.headers
        };

        try {
            const response = await fetch(`${this.baseUrl}${endpoint}`, {
                ...options,
                headers
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            console.error(`API Error: ${error.message}`);
            throw error;
        }
    }

    // Health check
    async health() {
        return this.request('/health');
    }

    // Get providers
    async getProviders() {
        return this.request('/v1/providers');
    }

    // Submit prompt
    async submitPrompt(prompt, options = {}) {
        return this.request('/v1/completion', {
            method: 'POST',
            body: JSON.stringify({
                prompt,
                model: options.model,
                temperature: options.temperature ?? 0.7,
                max_tokens: options.maxTokens ?? 1000,
                system_prompt: options.systemPrompt
            })
        });
    }

    // Get logs
    async getLogs(options = {}) {
        const params = new URLSearchParams();
        if (options.limit) params.append('limit', options.limit);
        if (options.offset) params.append('offset', options.offset);
        if (options.blockedOnly) params.append('blocked_only', 'true');
        if (options.provider) params.append('provider', options.provider);

        return this.request(`/v1/logs?${params}`);
    }

    // Get stats
    async getStats() {
        return this.request('/v1/stats');
    }

    // ==========================================
    // WebSocket Methods
    // ==========================================

    connectWebSocket(channel = 'logs') {
        const wsUrl = this.baseUrl.replace('http', 'ws');

        try {
            this.ws = new WebSocket(`${wsUrl}/ws/${channel}`);

            this.ws.onopen = () => {
                console.log(`WebSocket connected to ${channel}`);
                this.wsReconnectAttempts = 0;
                this._emit('connect', { channel });
            };

            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    this._handleMessage(data);
                } catch (e) {
                    console.error('WebSocket message parse error:', e);
                }
            };

            this.ws.onclose = () => {
                console.log('WebSocket disconnected');
                this._emit('disconnect', {});
                this._attemptReconnect(channel);
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
            };

        } catch (error) {
            console.error('WebSocket connection failed:', error);
        }
    }

    _handleMessage(data) {
        switch (data.type) {
            case 'new_log':
                this._emit('log', data.data);
                break;
            case 'incident':
                this._emit('incident', data.data);
                break;
            case 'metrics':
                this._emit('metrics', data.data);
                break;
            default:
                console.log('Unknown message type:', data.type);
        }
    }

    _attemptReconnect(channel) {
        if (this.wsReconnectAttempts < this.maxReconnectAttempts) {
            this.wsReconnectAttempts++;
            const delay = Math.pow(2, this.wsReconnectAttempts) * 1000;
            console.log(`Reconnecting in ${delay}ms (attempt ${this.wsReconnectAttempts})`);
            setTimeout(() => this.connectWebSocket(channel), delay);
        }
    }

    disconnectWebSocket() {
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
    }

    // ==========================================
    // Event Handling
    // ==========================================

    on(event, handler) {
        if (this.eventHandlers[event]) {
            this.eventHandlers[event].push(handler);
        }
    }

    off(event, handler) {
        if (this.eventHandlers[event]) {
            this.eventHandlers[event] = this.eventHandlers[event].filter(h => h !== handler);
        }
    }

    _emit(event, data) {
        if (this.eventHandlers[event]) {
            this.eventHandlers[event].forEach(handler => handler(data));
        }
    }
}

// ==========================================
// Real-Time Dashboard Controller
// ==========================================

class DashboardController {
    constructor(api) {
        this.api = api;
        this.logs = [];
        this.stats = null;
        this.isConnected = false;
    }

    async init() {
        // Load initial data
        await this.loadStats();
        await this.loadLogs();

        // Setup WebSocket for real-time updates
        this.api.on('connect', () => {
            this.isConnected = true;
            this.updateConnectionStatus(true);
        });

        this.api.on('disconnect', () => {
            this.isConnected = false;
            this.updateConnectionStatus(false);
        });

        this.api.on('log', (log) => {
            this.addLog(log);
        });

        this.api.on('incident', (incident) => {
            this.showIncidentAlert(incident);
        });

        this.api.on('metrics', (metrics) => {
            this.updateMetrics(metrics);
        });

        // Connect WebSocket
        this.api.connectWebSocket('logs');
    }

    async loadStats() {
        try {
            this.stats = await this.api.getStats();
            this.updateStatsDisplay();
        } catch (error) {
            console.error('Failed to load stats:', error);
        }
    }

    async loadLogs() {
        try {
            this.logs = await this.api.getLogs({ limit: 50 });
            this.renderLogs();
        } catch (error) {
            console.error('Failed to load logs:', error);
        }
    }

    addLog(log) {
        // Add to beginning
        this.logs.unshift(log);

        // Keep only last 100
        if (this.logs.length > 100) {
            this.logs.pop();
        }

        // Re-render
        this.renderLogs();

        // Flash notification
        this.flashNewLog(log);
    }

    renderLogs() {
        const container = document.getElementById('logsTableBody');
        if (!container) return;

        container.innerHTML = this.logs.map(log => `
            <tr class="log-row ${log.blocked ? 'blocked' : ''}" data-id="${log.id}">
                <td>${new Date(log.created_at).toLocaleTimeString()}</td>
                <td>${log.provider || 'N/A'}</td>
                <td class="log-prompt">${this.truncate(log.prompt, 50)}</td>
                <td>
                    <span class="risk-badge risk-${this.getRiskLevel(log.risk_score)}">
                        ${log.risk_score?.toFixed(1) || '0.0'}
                    </span>
                </td>
                <td>
                    <span class="status-badge ${log.blocked ? 'blocked' : 'allowed'}">
                        ${log.blocked ? '🛑 Blocked' : '✅ Allowed'}
                    </span>
                </td>
            </tr>
        `).join('');
    }

    updateStatsDisplay() {
        if (!this.stats) return;

        const elements = {
            'statTotalRequests': this.stats.total_requests,
            'statBlockedRequests': this.stats.blocked_requests,
            'statBlockRate': `${this.stats.block_rate?.toFixed(1)}%`,
            'statAvgRisk': this.stats.avg_risk_score?.toFixed(2),
            'statAvgResponse': `${this.stats.avg_response_time_ms?.toFixed(0)}ms`
        };

        for (const [id, value] of Object.entries(elements)) {
            const el = document.getElementById(id);
            if (el) el.textContent = value;
        }
    }

    updateMetrics(metrics) {
        this.stats = { ...this.stats, ...metrics };
        this.updateStatsDisplay();
    }

    updateConnectionStatus(connected) {
        const indicator = document.getElementById('connectionStatus');
        if (indicator) {
            indicator.className = `connection-indicator ${connected ? 'connected' : 'disconnected'}`;
            indicator.title = connected ? 'Real-time connected' : 'Disconnected';
        }
    }

    showIncidentAlert(incident) {
        // Show toast/snackbar for security incident
        const snackbar = document.getElementById('snackbar');
        if (snackbar) {
            snackbar.querySelector('.snackbar-text').textContent =
                `⚠️ Security Alert: ${incident.violations?.join(', ') || 'Unknown violation'}`;
            snackbar.classList.add('show');
            setTimeout(() => snackbar.classList.remove('show'), 5000);
        }
    }

    flashNewLog(log) {
        const row = document.querySelector(`tr[data-id="${log.id}"]`);
        if (row) {
            row.classList.add('new-log-flash');
            setTimeout(() => row.classList.remove('new-log-flash'), 2000);
        }
    }

    truncate(str, len) {
        if (!str) return '';
        return str.length > len ? str.substring(0, len) + '...' : str;
    }

    getRiskLevel(score) {
        if (score >= 7) return 'critical';
        if (score >= 4) return 'high';
        if (score >= 2) return 'medium';
        return 'low';
    }
}

// Export for use
window.SentinelAPI = SentinelAPI;
window.DashboardController = DashboardController;
