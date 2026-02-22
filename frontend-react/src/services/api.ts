// ==================================
// API Service for AI Sentinel Backend
// ==================================

const API_BASE = 'http://localhost:8000';

// API Response types
export interface Stats {
    total_requests: number;
    blocked_requests: number;
    block_rate: number;
    avg_risk_score: number;
    avg_response_time_ms: number;
}

export interface AuditLog {
    id: number;
    session_id: string;
    timestamp: string;
    prompt: string;
    response: string;
    provider: string;
    model: string;
    blocked: boolean;
    risk_score: number;
    severity: string;
    response_time_ms: number;
}

export interface CompletionRequest {
    prompt: string;
    model?: string;
    temperature?: number;
    max_tokens?: number;
    system_prompt?: string;
}

export interface CompletionResponse {
    response: string;
    model: string;
    provider: string;
    log_id: number;
    security: {
        prompt_injection_detected: boolean;
        risk_score: number;
        blocked: boolean;
        severity: string;
    };
}

export interface Provider {
    name: string;
    status: 'healthy' | 'unhealthy' | 'unknown';
    default_model: string;
}

// Default headers
const defaultHeaders = {
    'Content-Type': 'application/json',
    'X-API-Key': 'test-api-key', // Will be configurable
};

// API Functions
export const api = {
    // Health check
    health: async () => {
        const response = await fetch(`${API_BASE}/health`);
        return response.json();
    },

    // Get statistics
    getStats: async (): Promise<Stats> => {
        const response = await fetch(`${API_BASE}/v1/stats`, {
            headers: defaultHeaders,
        });
        return response.json();
    },

    // Get audit logs
    getLogs: async (params?: {
        limit?: number;
        offset?: number;
        flagged?: boolean
    }): Promise<AuditLog[]> => {
        const queryParams = new URLSearchParams();
        if (params?.limit) queryParams.set('limit', params.limit.toString());
        if (params?.offset) queryParams.set('offset', params.offset.toString());
        if (params?.flagged) queryParams.set('flagged', 'true');

        const response = await fetch(`${API_BASE}/v1/logs?${queryParams}`, {
            headers: defaultHeaders,
        });
        return response.json();
    },

    // Submit prompt for completion
    submitPrompt: async (data: CompletionRequest): Promise<CompletionResponse> => {
        const response = await fetch(`${API_BASE}/v1/completion`, {
            method: 'POST',
            headers: defaultHeaders,
            body: JSON.stringify(data),
        });
        return response.json();
    },

    // Get available providers
    getProviders: async (): Promise<{ providers: Record<string, Provider> }> => {
        const response = await fetch(`${API_BASE}/v1/providers`);
        return response.json();
    },

    // Analyze prompt only (no LLM call)
    analyzePrompt: async (prompt: string): Promise<{
        injection_detected: boolean;
        risk_score: number;
        severity: string;
        patterns_matched: string[];
    }> => {
        const response = await fetch(`${API_BASE}/v1/analyze`, {
            method: 'POST',
            headers: defaultHeaders,
            body: JSON.stringify({ prompt }),
        });
        return response.json();
    },
};

// Export API base for configuration
export { API_BASE };

export default api;
