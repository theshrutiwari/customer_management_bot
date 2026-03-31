class GlamBot {
    constructor(rootId) {
        this.root = document.getElementById(rootId);
        this.sessionToken = localStorage.getItem('glambot_session');
        this.isOpen = false;
        this.API_URL = ''; // Relative path for Dev
        this.initUI();
        
        if (!this.sessionToken) {
            this.startSession();
        } else {
            this.loadHistory();
        }
    }

    initUI() {
        this.root.innerHTML = `
            <div id="glambot-launcher" onclick="glambot.toggle()">
                <i class="fa-solid fa-sparkles"></i>
            </div>
            <div id="glambot-window">
                <div class="gb-header">
                    <div class="gb-header-info">
                        <div class="gb-avatar"><i class="fa-solid fa-crown"></i></div>
                        <div>
                            <p class="gb-title">GlamBot</p>
                            <p class="gb-status">Online</p>
                        </div>
                    </div>
                    <button class="gb-close" onclick="glambot.toggle()"><i class="fa-solid fa-xmark"></i></button>
                </div>
                <div class="gb-messages" id="gb-messages">
                    <div class="gb-typing" id="gb-typing"><span></span><span></span><span></span></div>
                </div>
                <div class="gb-input-area">
                    <input type="text" id="gb-input" class="gb-input" placeholder="Type a message..." onkeypress="if(event.key === 'Enter') glambot.sendMessage()">
                    <button class="gb-send" id="gb-send" onclick="glambot.sendMessage()"><i class="fa-solid fa-paper-plane"></i></button>
                </div>
            </div>
        `;
        this.msgContainer = document.getElementById('gb-messages');
        this.input = document.getElementById('gb-input');
        this.typing = document.getElementById('gb-typing');
    }

    toggle() {
        this.isOpen = !this.isOpen;
        document.getElementById('glambot-window').classList.toggle('open', this.isOpen);
        if (this.isOpen) {
            setTimeout(() => this.input.focus(), 300);
            this.scrollToBottom();
        }
    }

    async startSession() {
        try {
            const res = await fetch(`${this.API_URL}/api/chat/start`, { method: 'POST' });
            const data = await res.json();
            this.sessionToken = data.session_token;
            localStorage.setItem('glambot_session', this.sessionToken);
            this.renderMessage(data.message);
        } catch (e) {
            console.error("GlamBot initialization failed", e);
        }
    }

    async loadHistory() {
        try {
            const res = await fetch(`${this.API_URL}/api/chat/history/${this.sessionToken}`);
            if (res.status === 404) {
                localStorage.removeItem('glambot_session');
                this.startSession();
                return;
            }
            const msgs = await res.json();
            msgs.forEach(m => this.renderMessage(m));
        } catch (e) {
            console.error(e);
        }
    }

    async sendMessage(text = null) {
        const msgText = text || this.input.value.trim();
        if (!msgText) return;

        if (!text) this.input.value = '';
        
        // Optimistic UI update
        this.renderMessage({role: 'user', content: msgText});
        this.showTyping();

        try {
            const res = await fetch(`${this.API_URL}/api/chat/message`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    session_token: this.sessionToken,
                    content: msgText
                })
            });
            const data = await res.json();
            this.hideTyping();

            if (data.error) {
                this.renderMessage({role: 'bot', content: data.error});
                return;
            }

            this.renderMessage(data.message, data.context_data);

        } catch (e) {
            this.hideTyping();
            this.renderMessage({role: 'bot', content: "Sorry, I'm having trouble connecting to the network right now."});
        }
    }

    renderMessage(msg, context = {}) {
        const div = document.createElement('div');
        div.className = `gb-msg gb-msg-${msg.role}`;
        
        // Main content
        let html = msg.content.replace(/\n/g, '<br>');
        
        // Handlers for context data
        if (context.services) {
            html += `<ul style="margin:5px 0 0 20px; padding:0">`;
            context.services.forEach(s => html += `<li>${s.name} - $${s.price}</li>`);
            html += `</ul>`;
        }
        if (context.faqs) {
            html += `<div class="gb-msg-tools">`;
            context.faqs.forEach(f => {
                html += `<strong>Q: ${f.question}</strong><br>A: ${f.answer}<br>`;
            });
            html += `</div>`;
        }

        // Suggested Actions / Chips
        if (msg.suggested_actions) {
            html += `<div class="gb-chips">`;
            msg.suggested_actions.forEach(act => {
                html += `<button class="gb-chip" onclick="glambot.sendMessage('${act}')">${act}</button>`;
            });
            html += `</div>`;
        }
        
        // Pre-programmed intent actions (like Book Appointment)
        if (msg.intent === "book_appointment") {
             html += `<div class="gb-chips">
                 <button class="gb-chip" onclick="glambot.showBookingForm(this)">Start Booking Flow</button>
             </div>`;
        }

        div.innerHTML = html;
        this.msgContainer.insertBefore(div, this.typing);
        this.scrollToBottom();
    }
    
    showBookingForm(btn) {
        btn.style.display = 'none';
        const formHtml = `
            <div class="gb-booking-form" id="booking-stage-1">
                <p style="margin:0;font-size:12px;">Let's get some details:</p>
                <input type="text" id="bk-name" placeholder="Your Name" required>
                <input type="email" id="bk-email" placeholder="Email" required>
                <input type="tel" id="bk-phone" placeholder="Phone" required>
                <!-- Using a hardcoded service ID for demo purposes -->
                <button class="gb-book-btn" onclick="glambot.submitBooking()">Confirm Booking</button>
            </div>
        `;
        const div = document.createElement('div');
        div.className = 'gb-msg gb-msg-user';
        div.innerHTML = formHtml;
        this.msgContainer.insertBefore(div, this.typing);
        this.scrollToBottom();
    }
    
    async submitBooking() {
        const name = document.getElementById('bk-name').value;
        const email = document.getElementById('bk-email').value;
        const phone = document.getElementById('bk-phone').value;
        if(!name || !email) return alert('Name and email required');
        
        this.showTyping();
        
        // Find a first active service to book (demo logic)
        try {
            const sRes = await fetch(`${this.API_URL}/api/services`);
            const sData = await sRes.json();
            const serviceId = sData.services[0]._id; // grab first
            
            // Just book it for tomorrow
            const d = new Date(); d.setDate(d.getDate()+1); d.setHours(10,0,0,0);
            const dtStr = d.toISOString().split(".")[0];
            
            const res = await fetch(`${this.API_URL}/api/appointments/book`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    service_id: serviceId,
                    slot_dt: dtStr,
                    name: name, email: email, phone: phone
                })
            });
            const data = await res.json();
            this.hideTyping();
            
            if(data.error) {
                this.renderMessage({role: 'bot', content: "Failed to book: " + data.error});
            } else {
                this.renderMessage({role: 'bot', content: `Success! Your booking is confirmed for tomorrow at 10 AM. Reference Code: ${data.appointment.ref_code}`});
            }
        } catch(e) {
            this.hideTyping();
        }
    }

    showTyping() {
        this.msgContainer.appendChild(this.typing);
        this.typing.style.display = 'block';
        this.scrollToBottom();
    }

    hideTyping() {
        this.typing.style.display = 'none';
        this.scrollToBottom();
    }

    scrollToBottom() {
        this.msgContainer.scrollTop = this.msgContainer.scrollHeight;
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.glambot = new GlamBot('glambot-root');
});
