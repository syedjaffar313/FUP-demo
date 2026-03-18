// ============================================================
// Floating Chatbot Widget — chatbot.js
// Connects to POST /api/chat/bot endpoint
// Works on any page that includes the chatbot HTML + this script
// ============================================================

(() => {
    'use strict';

    const API_BASE = window.location.hostname === 'localhost'
        ? 'http://localhost:8000/api'
        : '/api';
    const widget    = document.getElementById('chatbot-widget');
    const toggle    = document.getElementById('chatbot-toggle');
    const panel     = document.getElementById('chatbot-panel');
    const closeBtn  = document.getElementById('chatbot-close');
    const messages  = document.getElementById('chatbot-messages');
    const input     = document.getElementById('chatbot-input');
    const sendBtn   = document.getElementById('chatbot-send');
    const suggestEl = document.getElementById('chatbot-suggestions');

    if (!widget || !toggle) return; // Widget not on this page

    // Conversation history for multi-turn context
    let history = [];

    // ── Open / Close ──
    function openChat()  { widget.classList.add('open');    input.focus(); }
    function closeChat() { widget.classList.remove('open'); }

    toggle.addEventListener('click', () => {
        widget.classList.contains('open') ? closeChat() : openChat();
    });
    closeBtn.addEventListener('click', closeChat);

    // ── Add message to UI ──
    function addMessage(text, sender) {
        const msg = document.createElement('div');
        msg.className = `chatbot-msg ${sender === 'user' ? 'user-msg' : 'bot-msg'}`;

        const icon = sender === 'user' ? 'person' : 'smart_toy';
        msg.innerHTML = `
            <div class="chatbot-msg-avatar">
                <span class="material-symbols-outlined">${icon}</span>
            </div>
            <div class="chatbot-msg-bubble">${escapeHtml(text)}</div>
        `;
        messages.appendChild(msg);
        messages.scrollTop = messages.scrollHeight;
        return msg;
    }

    // ── Typing indicator ──
    function showTyping() {
        const msg = document.createElement('div');
        msg.className = 'chatbot-msg bot-msg';
        msg.id = 'chatbot-typing-indicator';
        msg.innerHTML = `
            <div class="chatbot-msg-avatar">
                <span class="material-symbols-outlined">smart_toy</span>
            </div>
            <div class="chatbot-msg-bubble">
                <div class="chatbot-typing"><span></span><span></span><span></span></div>
            </div>
        `;
        messages.appendChild(msg);
        messages.scrollTop = messages.scrollHeight;
    }

    function hideTyping() {
        const el = document.getElementById('chatbot-typing-indicator');
        if (el) el.remove();
    }

    // ── Send message ──
    async function sendMessage(text) {
        if (!text.trim()) return;

        // Hide suggestions after first message
        if (suggestEl) suggestEl.style.display = 'none';

        // Show user message
        addMessage(text, 'user');
        history.push({ role: 'user', content: text });

        // Clear input
        input.value = '';
        input.disabled = true;
        sendBtn.disabled = true;

        showTyping();

        try {
            const res = await fetch(`${API_BASE}/chat/bot`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text, history: history }),
            });

            hideTyping();

            if (!res.ok) throw new Error(`HTTP ${res.status}`);

            const data = await res.json();
            const reply = data.reply || "Sorry, I couldn't process that. Please try again.";

            addMessage(reply, 'bot');
            history.push({ role: 'assistant', content: reply });

        } catch (err) {
            hideTyping();
            addMessage(
                "I'm having trouble connecting right now. Please try again or visit brusselsairlines.com for help.",
                'bot'
            );
            console.error('Chatbot error:', err);
        }

        input.disabled = false;
        sendBtn.disabled = false;
        input.focus();
    }

    // ── Event listeners ──
    sendBtn.addEventListener('click', () => sendMessage(input.value));
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage(input.value);
        }
    });

    // Suggestion chips
    if (suggestEl) {
        suggestEl.addEventListener('click', (e) => {
            const chip = e.target.closest('.chatbot-chip');
            if (!chip) return;
            const msg = chip.dataset.msg;
            if (msg) sendMessage(msg);
        });
    }

    // ── Utilities ──
    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

})();
