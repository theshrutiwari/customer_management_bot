const API_URL = '';

const adminApp = {
    token: localStorage.getItem('glambot_admin_token'),
    init() {
        if(this.token) {
            this.showApp();
        } else {
            document.getElementById('login-screen').style.display = 'flex';
        }
    },

    async login() {
        const e = document.getElementById('login-email').value;
        const p = document.getElementById('login-pass').value;
        document.getElementById('login-err').innerText = '';

        try {
            const res = await fetch(`${API_URL}/api/auth/login`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({email: e, password: p})
            });
            const data = await res.json();
            if(res.ok) {
                this.token = data.access_token;
                localStorage.setItem('glambot_admin_token', this.token);
                document.getElementById('user-email').innerText = data.user.email;
                this.showApp();
            } else {
                document.getElementById('login-err').innerText = data.error;
            }
        } catch(err) {
            document.getElementById('login-err').innerText = 'Connection error';
        }
    },

    logout() {
        localStorage.removeItem('glambot_admin_token');
        location.reload();
    },

    showApp() {
        document.getElementById('login-screen').style.display = 'none';
        document.getElementById('main-app').style.display = 'flex';
        this.nav('dashboard');
    },

    nav(tabId) {
        document.querySelectorAll('.tab-content').forEach(el => el.style.display = 'none');
        document.querySelectorAll('.sidebar a').forEach(el => el.classList.remove('active'));
        
        document.getElementById(`tab-${tabId}`).style.display = 'block';
        event && event.currentTarget ? event.currentTarget.classList.add('active') : null;
        
        const titleMap = {dashboard: 'Dashboard', appointments: 'Appointments', tickets: 'Support Tickets', faqs: 'FAQ Knowledge Base'};
        document.getElementById('page-title').innerText = titleMap[tabId];

        if(tabId === 'dashboard') this.loadKPIs();
        if(tabId === 'appointments') this.loadAppointments();
        if(tabId === 'faqs') this.loadFAQs();
    },

    async fetchAuth(url) {
        const res = await fetch(url, {
            headers: {'Authorization': `Bearer ${this.token}`}
        });
        if(res.status === 401) this.logout();
        return res;
    },

    async loadKPIs() {
        try {
            const res = await this.fetchAuth(`${API_URL}/api/admin/analytics/kpis`);
            const data = await res.json();
            
            document.getElementById('kpi-grid').innerHTML = `
                <div class="kpi-card"><div class="kpi-title">Total Sessions</div><p class="kpi-value">${data.total_sessions}</p></div>
                <div class="kpi-card"><div class="kpi-title">Total Messages</div><p class="kpi-value">${data.total_messages}</p></div>
                <div class="kpi-card"><div class="kpi-title">Bookings</div><p class="kpi-value">${data.total_bookings}</p></div>
                <div class="kpi-card"><div class="kpi-title">Open Tickets</div><p class="kpi-value">${data.open_tickets}</p></div>
            `;
        } catch(e){}
    },

    async loadAppointments() {
        try {
            const res = await this.fetchAuth(`${API_URL}/api/admin/appointments`);
            const data = await res.json();
            let html = '';
            data.forEach(a => {
                html += `<tr>
                    <td><strong>${a.ref_code}</strong></td>
                    <td>${a.service_id}</td>
                    <td>${new Date(a.slot_dt).toLocaleString()}</td>
                    <td>${a.guest_name} <br><small>${a.guest_phone || ''}</small></td>
                    <td><span class="badge ${a.status}">${a.status}</span></td>
                </tr>`;
            });
            document.getElementById('appts-tbody').innerHTML = html;
        } catch(e){}
    },

    async loadFAQs() {
        try {
            const res = await this.fetchAuth(`${API_URL}/api/admin/faqs`);
            const data = await res.json();
            let html = '';
            data.forEach(f => {
                const s = f.published ? 'published' : 'draft';
                html += `<tr>
                    <td><strong>${f.question}</strong><br><small>${f.answer.substring(0,50)}...</small></td>
                    <td>${f.category}</td>
                    <td><span class="badge ${s}">${s}</span></td>
                    <td><button onclick="alert('edit')">Edit</button></td>
                </tr>`;
            });
            document.getElementById('faqs-tbody').innerHTML = html;
        } catch(e){}
    }
};

adminApp.init();
