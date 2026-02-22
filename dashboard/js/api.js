// RuralGuard AI - API Client

const API_BASE_URL = 'http://localhost:8000';

class APIClient {
    constructor() {
        this.token = localStorage.getItem('access_token');
    }

    getHeaders() {
        const headers = {
            'Content-Type': 'application/json'
        };
        
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        
        return headers;
    }

    async login(username, password) {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });

        if (!response.ok) {
            throw new Error('Login failed');
        }

        const data = await response.json();
        this.token = data.access_token;
        localStorage.setItem('access_token', data.access_token);
        localStorage.setItem('user', JSON.stringify(data.user));
        
        return data;
    }

    async getCurrentUser() {
        const response = await fetch(`${API_BASE_URL}/auth/me`, {
            headers: this.getHeaders()
        });

        if (!response.ok) {
            throw new Error('Failed to get user info');
        }

        return await response.json();
    }

    async getAlerts(limit = 100, severity = null) {
        let url = `${API_BASE_URL}/alerts?limit=${limit}`;
        if (severity) {
            url += `&severity=${severity}`;
        }

        const response = await fetch(url, {
            headers: this.getHeaders()
        });

        if (!response.ok) {
            throw new Error('Failed to fetch alerts');
        }

        return await response.json();
    }

    async getAnalytics() {
        const response = await fetch(`${API_BASE_URL}/alerts/stats/analytics`, {
            headers: this.getHeaders()
        });

        if (!response.ok) {
            throw new Error('Failed to fetch analytics');
        }

        return await response.json();
    }

    async exportCSV() {
        const response = await fetch(`${API_BASE_URL}/alerts/export/csv`, {
            headers: this.getHeaders()
        });

        if (!response.ok) {
            throw new Error('Failed to export CSV');
        }

        return await response.json();
    }

    async createUser(userData) {
        const response = await fetch(`${API_BASE_URL}/users`, {
            method: 'POST',
            headers: this.getHeaders(),
            body: JSON.stringify(userData)
        });

        if (!response.ok) {
            throw new Error('Failed to create user');
        }

        return await response.json();
    }

    logout() {
        this.token = null;
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        window.location.href = 'login.html';
    }

    isAuthenticated() {
        return !!this.token;
    }

    getUser() {
        const userStr = localStorage.getItem('user');
        return userStr ? JSON.parse(userStr) : null;
    }
}

// Global instance
const api = new APIClient();
