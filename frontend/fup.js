// ============================================================
// FUP Engine — Frequently Used Prompts
// Dynamic ranking · Click signals · AI answers · Expand chat
// Inline answers — connected to FastAPI backend
// ============================================================

(() => {
    'use strict';

    // ----------------------------------------------------------
    // 1. CONFIG
    // ----------------------------------------------------------
    const API_BASE = window.location.hostname === 'localhost'
        ? 'http://localhost:8000/api'
        : '/api';   // Use relative path when deployed
    const USE_BACKEND = true;  // Toggle: true = live API, false = local seed data

    // ----------------------------------------------------------
    // 2. LOCAL SEED DATA (fallback when backend is off)
    // ----------------------------------------------------------
    const PROMPTS_SEED = [
        {
            id: 'p1', category: 'Check-in',
            question: 'How do I reset my password?',
            answer: 'To reset your password, go to the Brussels Airlines login page and click "Forgot password." Enter the email address associated with your account. You\'ll receive a password reset link within a few minutes. Click the link, create a new password that meets our security requirements (minimum 8 characters, one uppercase letter, one number), and confirm. If you don\'t receive the email, check your spam folder or contact our support team.',
            clicks: 50, daily_relevance: 1.0,
            follow_ups: [
                { q: 'What if I don\'t receive the reset email?', a: 'If you haven\'t received the password reset email within 10 minutes, first check your spam/junk folder. Make sure you entered the correct email address associated with your account. If the issue persists, try using a different email client or contact our support team at +32 2 723 23 23 who can manually reset your password.' },
                { q: 'Can I change my password without the reset link?', a: 'Yes — if you\'re currently logged in, go to My Profile → Security Settings → Change Password. You\'ll need to enter your current password and then set a new one. This method doesn\'t require an email reset link.' }
            ]
        },
        {
            id: 'p2', category: 'Booking',
            question: 'Where can I view my order history?',
            answer: 'You can view your complete order history by logging into your Brussels Airlines account and navigating to "My Bookings." This section displays all past and upcoming reservations including flight details, booking references, payment history, and e-tickets. You can also access this directly at brusselsairlines.com/my-bookings by entering your booking reference and last name, even without an account.',
            clicks: 34, daily_relevance: 0.95,
            follow_ups: [
                { q: 'How far back does the order history go?', a: 'Your booking history is retained for up to 3 years from the date of travel. For older records, you can contact our customer service team who can look up historical bookings using your frequent flyer number or email address.' },
                { q: 'Can I download my booking receipts?', a: 'Yes, from the My Bookings page, open any reservation and click "Download receipt" or "E-ticket confirmation" to get a PDF. This includes the full fare breakdown, taxes, and payment method used.' }
            ]
        },
        {
            id: 'p3', category: 'Booking',
            question: 'Can I change my plan later?',
            answer: 'Yes, you can modify your booking depending on your fare type. Flex and Bizz fares allow free changes, while Light and Economy fares may incur a change fee plus any fare difference. Changes can be made through "My Bookings" on brusselsairlines.com, the Brussels Airlines app, or by contacting our Service Center. Changes must be made before the scheduled departure time.',
            clicks: 21, daily_relevance: 0.88,
            follow_ups: [
                { q: 'What changes are free of charge?', a: 'Flex fares allow free date and time changes. Name corrections (minor spelling errors) are typically free for all fare types. Upgrades can be purchased at any time. Changes to the route (different destination) are treated as a new booking and are subject to fare rules.' },
                { q: 'Can I change to a different airline?', a: 'If your booking includes a codeshare flight (e.g., with United Airlines), changes depend on the interline agreement. Generally, you can change the date and time while staying on the same route. For a change of carrier, contact our Service Center as this may require rebooking.' }
            ]
        },
        {
            id: 'p4', category: 'Help & Service',
            question: 'How do I contact support?',
            answer: 'You can reach Brussels Airlines support through multiple channels: Phone: +32 2 723 23 23 (available daily 8:00–22:00 CET). Live chat: Available on brusselsairlines.com during business hours. Social media: Message us on Twitter/X (@FlyingBrussels) or Facebook. Email: Through the contact form on our website. For urgent issues at the airport, visit our service desk in the terminal. Miles & More members have access to a dedicated priority line.',
            clicks: 11, daily_relevance: 0.92,
            follow_ups: [
                { q: 'What is the fastest way to get help?', a: 'The live chat on our website typically has the shortest wait time (under 5 minutes during off-peak hours). For immediate airport-related issues, the service desk at the terminal is your fastest option. Phone support handles complex rebookings most efficiently.' },
                { q: 'Is there 24/7 support?', a: 'Our phone line operates 8:00–22:00 CET. For after-hours emergencies (missed connections, cancellations), an automated system can rebook you, or you can use the Brussels Airlines app self-service features. Social media channels are monitored with extended hours.' }
            ]
        },
        {
            id: 'p5', category: 'On board amenities',
            question: 'What inflight entertainment does United Airlines offer?',
            answer: 'United Airlines offers a personal on-demand entertainment system on most aircraft. Enjoy hundreds of movies, TV shows, music, podcasts, and games on seatback screens or stream to your personal device via the United app. International long-haul flights feature an expanded library with content in multiple languages. On aircraft without seatback screens, download the United app before your flight to stream entertainment over the onboard Wi-Fi network.',
            clicks: 18, daily_relevance: 0.72,
            follow_ups: [
                { q: 'Do I need to download anything before the flight?', a: 'Yes, we recommend downloading the United Airlines app before your flight. On aircraft without seatback screens, the app is required to stream entertainment. Even on equipped aircraft, the app enhances the experience with additional features like flight tracking and food/beverage ordering on select flights.' },
                { q: 'Is Wi-Fi available on all flights?', a: 'Wi-Fi is available on most United flights, though connectivity and speed vary by aircraft type. Basic messaging (iMessage, WhatsApp) may be complimentary on select aircraft. Full internet access packages start at $8 per flight segment.' }
            ]
        },
        {
            id: 'p6', category: 'Baggage',
            question: 'What are the carry-on and checked baggage rules?',
            answer: 'Carry-on: One bag (max 56×35×22 cm) plus one personal item (handbag, laptop bag) that fits under the seat. Checked baggage varies by fare: Economy Light — no free checked bag; Economy — 1 bag (23 kg max); Flex — 2 bags (23 kg each); Business — 2 bags (32 kg each). For codeshare flights with United Airlines, the operating carrier\'s rules apply. Extra bags can be pre-purchased online at a discount versus airport pricing.',
            clicks: 42, daily_relevance: 1.0,
            follow_ups: [
                { q: 'How much does an extra bag cost?', a: 'Extra bag fees depend on the route. For transatlantic flights: 1st extra bag is approximately €70 online (€100 at airport), 2nd extra bag is €100 online (€150 at airport). Overweight bags (23-32 kg) incur a €50 surcharge. We strongly recommend pre-purchasing online for significant savings.' },
                { q: 'Can I bring sports equipment?', a: 'Yes, sports equipment like skis, golf clubs, surfboards, and bicycles can be transported as checked baggage. These must be pre-booked and packed in appropriate protective cases. Standard sports equipment is charged at €50-80 per direction when pre-booked. Oversize items (>300 cm total dimensions) require cargo arrangements.' }
            ]
        },
        {
            id: 'p7', category: 'Baggage',
            question: 'My baggage is delayed — what do I do?',
            answer: 'Report it immediately at the airport baggage service counter before leaving arrivals. A Property Irregularity Report (PIR) will be filed and you\'ll receive a tracking reference number. Track your bag online using this reference. Most delayed bags are delivered within 24-48 hours. You\'re entitled to purchase essential items (toiletries, basic clothing) — keep all receipts for reimbursement up to a reasonable amount. Under the Montreal Convention, liability is capped at approximately €1,600.',
            clicks: 29, daily_relevance: 0.96,
            follow_ups: [
                { q: 'Will the airline deliver my bag to my hotel?', a: 'Yes, once your delayed bag is located, it will typically be delivered to your hotel or address free of charge. When filing the PIR, provide your accommodation address and a contact phone number. Delivery usually occurs within 24 hours of the bag arriving at the airport.' },
                { q: 'What if my bag is never found?', a: 'If your bag hasn\'t been found within 21 days, it\'s officially classified as lost. You can then file a formal claim for compensation. You\'ll need to provide a list of contents with estimated values, original receipts where possible, and your PIR reference. Compensation is calculated based on the depreciated value of items, up to the Montreal Convention limit of approximately €1,600.' }
            ]
        },
        {
            id: 'p8', category: 'Check-in',
            question: 'What check-in options are available?',
            answer: 'Online check-in opens 24 hours before departure on brusselsairlines.com or the Brussels Airlines app — this is the fastest option. Mobile check-in gives you a digital boarding pass on your phone. Airport check-in is available at self-service kiosks (from 3 hours before departure) and staffed counters. For flights operated by United Airlines, you can also check in through the United app. We recommend checking in online to save time at the airport.',
            clicks: 37, daily_relevance: 0.98,
            follow_ups: [
                { q: 'When does check-in close?', a: 'Online check-in closes 1 hour before departure. Airport check-in counters close 45 minutes before departure for European flights and 60 minutes before for intercontinental flights. Baggage drop-off has the same deadlines. We recommend arriving at the airport at least 2 hours before European flights and 3 hours before intercontinental flights.' },
                { q: 'Can I check in for all my connecting flights at once?', a: 'Yes, if all flights are on the same booking, online check-in will typically issue boarding passes for all segments. At the airport counter, agents will also issue boarding passes for connecting flights. In some cases (e.g., codeshare with different carriers), you may need to collect onward boarding passes at a transfer desk.' }
            ]
        },
        {
            id: 'p9', category: 'Connecting flights',
            question: 'Will my luggage transfer automatically on connecting flights?',
            answer: 'When both flights are on the same booking, your checked luggage is automatically transferred in most cases. This applies to connections between Brussels Airlines and United Airlines. However, for flights arriving in the United States, you must collect your luggage at the first US port of entry, clear customs, and re-check your bags. For self-transfer bookings (separate tickets), you\'ll always need to collect and re-check your bags yourself.',
            clicks: 26, daily_relevance: 0.85,
            follow_ups: [
                { q: 'How do I know if my bags will transfer?', a: 'When you check in, the agent or online system will issue baggage tags showing the final destination. If the tag shows your end destination, your bags will transfer automatically. If it shows an intermediate airport, you\'ll need to collect and re-check. You can also ask the check-in agent to confirm.' },
                { q: 'What\'s the minimum connection time?', a: 'Minimum connection times vary by airport. At Brussels Airport (BRU): 40 minutes for domestic/Schengen connections, 50 minutes for international. At major US hubs: typically 90-120 minutes for international arrivals due to customs. The booking system automatically ensures legal connection times when you book through Brussels Airlines.' }
            ]
        },
        {
            id: 'p10', category: 'Help & Service',
            question: 'What are my rights if my flight is cancelled?',
            answer: 'Under EU Regulation 261/2004, if your flight from an EU airport (or to an EU airport on an EU carrier) is cancelled, you\'re entitled to: Re-routing on the next available flight OR a full refund; Care (meals, refreshments, hotel if overnight stay required); Compensation of €250-€600 depending on distance, unless cancelled 14+ days in advance or due to extraordinary circumstances. You can manage rebooking via the Brussels Airlines app or contact our Service Center.',
            clicks: 33, daily_relevance: 0.94,
            follow_ups: [
                { q: 'How much compensation am I entitled to?', a: 'Compensation depends on flight distance: Under 1,500 km — €250; 1,500-3,500 km — €400; Over 3,500 km — €600. If you\'re offered re-routing and arrive less than 2/3/4 hours late (for short/medium/long distances), compensation is halved. Extraordinary circumstances (severe weather, strikes, security) exempt the airline from compensation but not from duty of care.' },
                { q: 'How do I claim compensation?', a: 'Submit a claim through the Brussels Airlines website under Help & Contact → Flight Irregularities → Submit a Claim. You\'ll need your booking reference, flight details, and bank details for payment. Claims are typically processed within 30 days. If you\'re not satisfied with the response, you can escalate to the national enforcement body in the country of departure.' }
            ]
        },
        {
            id: 'p11', category: 'Additional services',
            question: 'How do I select a special meal?',
            answer: 'Request a special meal through your booking on brusselsairlines.com under "Manage My Booking" → "Special Meals." Options include vegetarian, vegan, kosher, halal, gluten-free, diabetic, low-sodium, child meals, and more. Requests must be made at least 24 hours before departure. Special meals are available on long-haul international flights. On short-haul flights within Europe, the standard catering applies with limited options for adjustment.',
            clicks: 15, daily_relevance: 0.65,
            follow_ups: [
                { q: 'What special meal codes are available?', a: 'Common codes: VGML (vegan), VLML (vegetarian/lacto-ovo), KSML (kosher), MOML (Muslim/halal), GFML (gluten-free), DBML (diabetic), LSML (low-sodium), CHML (child meal), BBML (baby meal), FPML (fruit platter). You can select these via the booking management page or by calling our Service Center.' },
                { q: 'Can I change my meal after booking?', a: 'Yes, you can change your special meal request up to 24 hours before departure through Manage My Booking. After that deadline, changes cannot be guaranteed as catering has already been loaded. If you missed the deadline, inform the cabin crew during boarding and they\'ll do their best to accommodate you.' }
            ]
        },
        {
            id: 'p12', category: 'Additional services',
            question: 'What are the rules for travelling with pets?',
            answer: 'Small dogs and cats (up to 8 kg including carrier) can travel in the cabin in an approved soft carrier that fits under the seat (max 55×40×20 cm). Cabin pet fee is approximately €50-200 depending on the route. Larger animals travel in the cargo hold in an IATA-approved rigid kennel. Not all aircraft and routes allow pets. Restrictions apply for certain countries and breeds. Book pet transport at least 48 hours in advance through our Service Center.',
            clicks: 12, daily_relevance: 0.70,
            follow_ups: [
                { q: 'Which breeds are restricted?', a: 'Brachycephalic (short-nosed) breeds are restricted or banned from cargo hold transport due to breathing difficulties at altitude. This includes Pugs, Bulldogs, French Bulldogs, Pekingese, Shih Tzu, Boston Terriers (dogs) and Persian, Himalayan, Burmese (cats). Some of these may still travel in the cabin if they meet weight/size requirements.' },
                { q: 'What documents do I need for my pet?', a: 'At minimum: pet passport with up-to-date rabies vaccination (administered at least 21 days before travel), microchip number matching the passport, and a health certificate from a licensed veterinarian issued within 10 days of travel. Some destinations require additional blood tests, import permits, or quarantine. Always check destination country requirements well in advance.' }
            ]
        },
        {
            id: 'p13', category: 'Connecting flights',
            question: 'What if I miss my connecting flight?',
            answer: 'If you miss your connection due to a delay on a previous flight within the same booking, the airline will rebook you on the next available flight at no cost. Visit the transfer desk or use the Brussels Airlines app. If it requires an overnight stay, you may receive hotel accommodation and meal vouchers (depending on circumstances and regulations). For self-transfer bookings (separate tickets), you\'re responsible for rebooking and any costs associated with the missed connection.',
            clicks: 19, daily_relevance: 0.82,
            follow_ups: [
                { q: 'Can I rebook myself through the app?', a: 'Yes, the Brussels Airlines app has a rebooking feature for irregular operations. Go to My Bookings → select the affected flight → "Rebooking options." You\'ll see available alternatives. You can also call the Service Center if the app doesn\'t show suitable options. At the airport, seek the transfer desk for immediate assistance.' },
                { q: 'Who pays for the hotel if I\'m stranded overnight?', a: 'If the missed connection was caused by a delay or cancellation of a flight within the same booking, the airline provides accommodation and meals. You\'ll typically receive vouchers at the airport. If you arrange accommodation yourself, keep receipts — reasonable expenses are reimbursable. If the delay was due to your own late arrival, costs are your responsibility.' }
            ]
        },
        {
            id: 'p14', category: 'Booking',
            question: 'How do I cancel my booking and get a refund?',
            answer: 'Go to "My Bookings" on brusselsairlines.com, select your booking, and click "Cancel." Refund eligibility depends on your fare type: Flex fares — full refund; Economy — refund minus cancellation fee; Light fares — typically non-refundable (only taxes and fees refunded). Refunds are processed to the original payment method within 7-14 business days. Within 24 hours of booking, most fares can be cancelled with a full refund regardless of fare type.',
            clicks: 38, daily_relevance: 0.97,
            follow_ups: [
                { q: 'Can I get a refund if I booked a non-refundable fare?', a: 'For non-refundable (Light) fares, only government taxes and airport fees are refunded. However, if the airline cancels your flight, you\'re entitled to a full refund regardless of fare type. Travel insurance may also cover cancellation costs if you have a valid reason (illness, etc.). Check your policy terms.' },
                { q: 'How long does the refund take?', a: 'Credit card refunds typically appear within 7-14 business days. Bank transfers may take up to 20 business days. Refunds to the original payment method are processed automatically. If you haven\'t received your refund after 20 business days, contact our Service Center with your booking reference and refund request number.' }
            ]
        },
        {
            id: 'p15', category: 'On board amenities',
            question: 'What inflight services does United Airlines offer?',
            answer: 'Inflight services vary by cabin and route. Economy (long-haul): complimentary meals, beverages, blanket, and pillow. Economy Plus: extra legroom plus same services. Business/Polaris: multi-course dining, premium wines and spirits, lie-flat seats, amenity kits, Saks Fifth Avenue bedding. All cabins: USB and power outlets on most aircraft. Wi-Fi available for purchase. Free messaging (iMessage, WhatsApp) on select aircraft.',
            clicks: 14, daily_relevance: 0.68,
            follow_ups: [
                { q: 'Can I pre-order my meal?', a: 'On United Polaris (Business) international flights, you can pre-select your main course through the United app or website starting 30 days before departure. Economy meal preselection is not available, but you can request special dietary meals at least 24 hours in advance.' },
                { q: 'Is there a buy-on-board menu?', a: 'On short-haul domestic and European flights in Economy, United offers a buy-on-board menu with sandwiches, snacks, and beverages available for purchase via credit/debit card only (no cash accepted). The menu varies by route length and time of day. Complimentary non-alcoholic beverages are provided on all flights.' }
            ]
        },
        {
            id: 'p16', category: 'Baggage',
            question: 'How do I report damaged baggage?',
            answer: 'Report damage immediately at the airport baggage service counter before leaving arrivals. A Damage Report will be filed. Contact the last operating carrier — if your final flight was United Airlines, report to United; if Brussels Airlines, report to us. You must file a written claim within 7 days of receiving the damaged bag. Provide photos of the damage, baggage tags, boarding passes, and purchase receipts for the luggage. Compensation covers reasonable repair or replacement costs.',
            clicks: 16, daily_relevance: 0.78,
            follow_ups: [
                { q: 'What counts as damage?', a: 'Covered damage includes: broken wheels, torn fabric, crushed structure, broken handles, damaged zippers, and missing parts caused by airline handling. Normal wear and tear (scratches, scuffs, minor dents) is NOT covered. Damage to fragile or improperly packed items inside the bag is generally the passenger\'s responsibility.' },
                { q: 'Can I get a replacement bag from the airline?', a: 'Some airlines offer immediate replacement bags at the airport for severely damaged luggage. Otherwise, you can have your bag professionally repaired and submit the invoice for reimbursement, or claim the depreciated replacement value. Keep your damaged bag until the claim is resolved, as the airline may request an inspection.' }
            ]
        }
    ];

    // ----------------------------------------------------------
    // 3. STATE
    // ----------------------------------------------------------
    const STORAGE_KEY = 'fup_data';

    function loadState() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            if (raw) return JSON.parse(raw);
        } catch (e) { /* ignore */ }
        return null;
    }

    function saveState(data) {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    }

    function initPrompts() {
        let saved = loadState();
        if (saved && saved.length === PROMPTS_SEED.length) {
            return saved.map((s, i) => ({
                ...PROMPTS_SEED[i],
                clicks: s.clicks,
                daily_relevance: s.daily_relevance,
            }));
        }
        return JSON.parse(JSON.stringify(PROMPTS_SEED));
    }

    let prompts = [];
    let activePromptId = null;
    let currentSort = 'rank';
    let currentCategory = 'all';
    let currentTypewriter = null;

    // ----------------------------------------------------------
    // 4. API LAYER — abstracts backend vs local
    // ----------------------------------------------------------
    const api = {
        async fetchPrompts(sort = 'rank', category = 'all') {
            if (!USE_BACKEND) return null;
            try {
                const params = new URLSearchParams({ sort, category });
                const res = await fetch(`${API_BASE}/prompts/?${params}`);
                if (!res.ok) throw new Error(res.statusText);
                return await res.json();
            } catch (e) {
                console.warn('Backend unavailable, using local data:', e.message);
                return null;
            }
        },

        async recordSignal(promptId, source = 'click') {
            if (!USE_BACKEND) return null;
            try {
                const res = await fetch(`${API_BASE}/signals/${promptId}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ source }),
                });
                if (!res.ok) throw new Error(res.statusText);
                return await res.json();
            } catch (e) {
                console.warn('Signal API failed:', e.message);
                return null;
            }
        },

        async getAIAnswer(promptId, question) {
            if (!USE_BACKEND) return null;
            try {
                const res = await fetch(`${API_BASE}/chat/answer`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ prompt_id: promptId, question }),
                });
                if (!res.ok) throw new Error(res.statusText);
                const data = await res.json();
                return data.answer;
            } catch (e) {
                console.warn('AI answer API failed:', e.message);
                return null;
            }
        },

        async chatFollowUp(promptId, question) {
            if (!USE_BACKEND) return null;
            try {
                const res = await fetch(`${API_BASE}/chat/followup`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ prompt_id: promptId, question }),
                });
                if (!res.ok) throw new Error(res.statusText);
                const data = await res.json();
                return data.answer;
            } catch (e) {
                console.warn('Chat followup API failed:', e.message);
                return null;
            }
        },
    };

    // ----------------------------------------------------------
    // 5. RANKING (local fallback)
    // ----------------------------------------------------------
    function rankScore(p) {
        return p.clicks * (p.daily_relevance || p.dailyRelevance || 1);
    }

    function getSorted(list) {
        const copy = [...list];
        switch (currentSort) {
            case 'rank':
                copy.sort((a, b) => rankScore(b) - rankScore(a));
                break;
            case 'recent':
                copy.sort((a, b) => (b.daily_relevance || b.dailyRelevance || 0) - (a.daily_relevance || a.dailyRelevance || 0));
                break;
            case 'alpha':
                copy.sort((a, b) => a.question.localeCompare(b.question));
                break;
        }
        return copy;
    }

    function getFiltered() {
        if (currentCategory === 'all') return prompts;
        return prompts.filter(p => p.category === currentCategory);
    }

    // ----------------------------------------------------------
    // 6. HELPERS
    // ----------------------------------------------------------
    const $ = (sel, ctx) => (ctx || document).querySelector(sel);
    const $$ = (sel, ctx) => (ctx || document).querySelectorAll(sel);

    function getCategories() {
        return [...new Set(prompts.map(p => p.category))];
    }

    function updateStats() {
        const total = prompts.reduce((s, p) => s + p.clicks, 0);
        document.getElementById('totalSignals').textContent = total;
        document.getElementById('activePrompts').textContent = prompts.length;
    }

    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    function getFollowUps(p) {
        return p.follow_ups || p.followUps || [];
    }

    // ----------------------------------------------------------
    // 7. RENDER: Category filter pills
    // ----------------------------------------------------------
    function renderCategoryFilters() {
        const container = document.getElementById('categoryFilters');
        container.innerHTML = '';

        const allBtn = document.createElement('button');
        allBtn.className = 'cat-pill' + (currentCategory === 'all' ? ' active' : '');
        allBtn.dataset.category = 'all';
        allBtn.textContent = 'All';
        container.appendChild(allBtn);

        getCategories().forEach(cat => {
            const btn = document.createElement('button');
            btn.className = 'cat-pill' + (currentCategory === cat ? ' active' : '');
            btn.dataset.category = cat;
            btn.textContent = cat;
            container.appendChild(btn);
        });

        container.querySelectorAll('.cat-pill').forEach(btn => {
            btn.addEventListener('click', () => {
                currentCategory = btn.dataset.category;
                renderCategoryFilters();
                renderPromptList();
            });
        });
    }

    // ----------------------------------------------------------
    // 8. RENDER: Prompt list — WITH INLINE ANSWERS
    // ----------------------------------------------------------
    function renderPromptList() {
        const container = document.getElementById('promptList');
        const sorted = getSorted(getFiltered());

        if (currentTypewriter) {
            currentTypewriter.cancel = true;
            currentTypewriter = null;
        }

        container.innerHTML = '';

        sorted.forEach((p, index) => {
            const rank = index + 1;
            const score = rankScore(p).toFixed(0);
            const isActive = p.id === activePromptId;

            const item = document.createElement('div');
            item.className = 'fup-prompt-item' + (isActive ? ' active' : '');
            item.dataset.id = p.id;

            const row = document.createElement('div');
            row.className = 'prompt-row';
            row.innerHTML = `
                <div class="prompt-rank">#${rank}</div>
                <div class="prompt-content">
                    <div class="prompt-question">${escapeHtml(p.question)}</div>
                    <div class="prompt-meta">
                        <span class="prompt-category-tag">${p.category}</span>
                        <span class="prompt-score" title="Rank score: clicks × relevance">Score: ${score}</span>
                    </div>
                </div>
                <div class="prompt-signal">
                    <span class="signal-count">+${p.clicks}</span>
                </div>
            `;
            row.addEventListener('click', () => onPromptClick(p.id));
            item.appendChild(row);

            // If this prompt is active (e.g. from search or filter change), expand it
            if (isActive) {
                expandPromptInline(item, p);
            }

            container.appendChild(item);
        });

        // After full re-render, scroll to active prompt if one is open
        if (activePromptId) {
            setTimeout(() => {
                const el = document.querySelector('.fup-prompt-item.active');
                if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }, 120);
        }
    }

    // ----------------------------------------------------------
    // 9. PROMPT CLICK — expand in-place (no re-sort)
    // ----------------------------------------------------------
    async function onPromptClick(id) {
        const prompt = prompts.find(p => p.id === id);
        if (!prompt) return;

        // Cancel any running typewriter
        if (currentTypewriter) {
            currentTypewriter.cancel = true;
            currentTypewriter = null;
        }

        // If clicking the already-active prompt → just collapse it
        if (activePromptId === id) {
            activePromptId = null;
            const activeEl = document.querySelector(`.fup-prompt-item[data-id="${id}"]`);
            if (activeEl) {
                activeEl.classList.remove('active');
                const ans = activeEl.querySelector('.inline-answer');
                if (ans) ans.remove();
            }
            updateStats();
            return;
        }

        // Collapse previously-active prompt (in-place, no re-sort)
        if (activePromptId) {
            const prevEl = document.querySelector(`.fup-prompt-item[data-id="${activePromptId}"]`);
            if (prevEl) {
                prevEl.classList.remove('active');
                const prevAns = prevEl.querySelector('.inline-answer');
                if (prevAns) prevAns.remove();
            }
        }

        // Record signal
        prompt.clicks += 1;
        await api.recordSignal(id, 'click');
        saveState(prompts);
        activePromptId = id;

        // Find the DOM item and expand it in-place
        const item = document.querySelector(`.fup-prompt-item[data-id="${id}"]`);
        if (!item) return;
        item.classList.add('active');

        // Update click count & score display in-place
        const sigEl = item.querySelector('.signal-count');
        if (sigEl) sigEl.textContent = '+' + prompt.clicks;
        const scoreEl = item.querySelector('.prompt-score');
        if (scoreEl) scoreEl.textContent = 'Score: ' + rankScore(prompt).toFixed(0);

        // Build inline answer DOM
        expandPromptInline(item, prompt);

        // Smooth-scroll so the user sees the answer right away
        setTimeout(() => {
            item.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }, 120);

        updateStats();
    }

    // ----------------------------------------------------------
    // 9b. Expand inline answer into a prompt item
    // ----------------------------------------------------------
    function expandPromptInline(item, p) {
        const answerWrap = document.createElement('div');
        answerWrap.className = 'inline-answer';
        answerWrap.innerHTML = `
            <div class="inline-answer-meta">
                <span class="answer-badge">
                    <span class="material-symbols-outlined">auto_awesome</span>
                    AI Generated
                </span>
                <span class="inline-click-count">
                    <span class="material-symbols-outlined">touch_app</span> ${p.clicks} signals
                </span>
            </div>
            <div class="inline-answer-body"></div>
            <div class="inline-answer-actions">
                <button class="expand-btn">
                    <span class="material-symbols-outlined">open_in_full</span>
                    Expand &gt;
                </button>
                <button class="helpful-btn">
                    <span class="material-symbols-outlined">thumb_up</span>
                    Helpful
                </button>
            </div>
            <div class="inline-expand-chat" style="display:none;">
                <div class="chat-messages"></div>
                <div class="chat-input-area">
                    <input type="text" class="chat-input" placeholder="Ask a follow-up question..." autocomplete="off">
                    <button class="chat-send-btn">
                        <span class="material-symbols-outlined">send</span>
                    </button>
                </div>
            </div>
        `;
        item.appendChild(answerWrap);

        requestAnimationFrame(async () => {
            const body = $('.inline-answer-body', answerWrap);

            // Show the cached/seed answer INSTANTLY — no waiting for AI
            const seedAnswer = p.answer;
            if (seedAnswer) {
                typewriterEffect(body, seedAnswer, 8);
            }

            // Optionally upgrade with a fresh AI answer in the background
            if (USE_BACKEND) {
                api.getAIAnswer(p.id, p.question).then(aiAnswer => {
                    if (aiAnswer && aiAnswer !== seedAnswer) {
                        // Only replace if the AI returned something different & better
                        body.innerHTML = '';
                        typewriterEffect(body, aiAnswer, 8);
                    }
                });
            }

            $('.expand-btn', answerWrap).addEventListener('click', (e) => {
                e.stopPropagation();
                openInlineChat(answerWrap, p);
            });

            $('.helpful-btn', answerWrap).addEventListener('click', async (e) => {
                e.stopPropagation();
                const btn = e.currentTarget;
                btn.classList.add('clicked');
                btn.innerHTML = '<span class="material-symbols-outlined">thumb_up</span> Thanks!';
                p.clicks += 1;
                await api.recordSignal(p.id, 'helpful');
                saveState(prompts);
                updateStats();
                const sigEl2 = item.querySelector('.signal-count');
                if (sigEl2) sigEl2.textContent = '+' + p.clicks;
                const cntEl = $('.inline-click-count', answerWrap);
                if (cntEl) cntEl.innerHTML = `<span class="material-symbols-outlined">touch_app</span> ${p.clicks} signals`;
            });
        });
    }

    // ----------------------------------------------------------
    // 10. TYPEWRITER
    // ----------------------------------------------------------
    function typewriterEffect(container, text, speed) {
        container.innerHTML = '';
        const p = document.createElement('p');
        container.appendChild(p);

        let i = 0;
        const cursor = document.createElement('span');
        cursor.className = 'typing-cursor';
        p.appendChild(cursor);

        const state = { cancel: false };
        currentTypewriter = state;

        function type() {
            if (state.cancel) return;
            if (i < text.length) {
                cursor.before(document.createTextNode(text.charAt(i)));
                i++;
                let delay = speed;
                if (text.charAt(i) === ' ') delay = speed * 0.4;
                if ('.!?'.includes(text.charAt(i))) delay = speed * 2.5;
                setTimeout(type, delay);
            } else {
                setTimeout(() => {
                    if (!state.cancel) cursor.remove();
                }, 400);
            }
        }
        type();
    }

    // ----------------------------------------------------------
    // 11. INLINE EXPAND CHAT
    // ----------------------------------------------------------
    function openInlineChat(answerWrap, prompt) {
        const chatEl = $('.inline-expand-chat', answerWrap);
        if (chatEl.style.display !== 'none') {
            chatEl.style.display = 'none';
            return;
        }
        chatEl.style.display = 'flex';
        const messagesEl = $('.chat-messages', chatEl);
        messagesEl.innerHTML = '';

        const intro = document.createElement('div');
        intro.className = 'chat-message ai-message';
        intro.innerHTML = `<div class="chat-avatar"><span class="material-symbols-outlined">smart_toy</span></div>
            <div class="chat-bubble"><p>I can help you dig deeper. Here are some follow-ups, or type your own:</p></div>`;
        messagesEl.appendChild(intro);

        const followUps = getFollowUps(prompt);
        if (followUps.length > 0) {
            const chips = document.createElement('div');
            chips.className = 'chat-suggestions';
            followUps.forEach(fu => {
                const chip = document.createElement('button');
                chip.className = 'suggestion-chip';
                chip.textContent = fu.q;
                chip.addEventListener('click', () => {
                    sendInlineChat(messagesEl, fu.q, fu.a, prompt, answerWrap);
                    chip.disabled = true;
                    chip.classList.add('used');
                });
                chips.appendChild(chip);
            });
            messagesEl.appendChild(chips);
        }

        const input = $('.chat-input', chatEl);
        const sendBtn = $('.chat-send-btn', chatEl);

        function handleSend() {
            const text = input.value.trim();
            if (!text) return;
            const fallback = generateContextualResponse(text, prompt);
            sendInlineChat(messagesEl, text, fallback, prompt, answerWrap, true);
            input.value = '';
        }

        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') { e.stopPropagation(); handleSend(); }
        });
        sendBtn.addEventListener('click', (e) => { e.stopPropagation(); handleSend(); });
    }

    async function sendInlineChat(messagesEl, question, fallbackAnswer, prompt, answerWrap, tryAI = false) {
        const userMsg = document.createElement('div');
        userMsg.className = 'chat-message user-message';
        userMsg.innerHTML = `<div class="chat-bubble"><p>${escapeHtml(question)}</p></div>
            <div class="chat-avatar"><span class="material-symbols-outlined">person</span></div>`;
        messagesEl.appendChild(userMsg);

        prompt.clicks += 1;
        await api.recordSignal(prompt.id, 'chat');
        saveState(prompts);
        updateStats();

        const sigEl = answerWrap.closest('.fup-prompt-item')?.querySelector('.signal-count');
        if (sigEl) sigEl.textContent = '+' + prompt.clicks;
        const cntEl = $('.inline-click-count', answerWrap);
        if (cntEl) cntEl.innerHTML = `<span class="material-symbols-outlined">touch_app</span> ${prompt.clicks} signals`;

        const typing = document.createElement('div');
        typing.className = 'chat-message ai-message';
        typing.innerHTML = `<div class="chat-avatar"><span class="material-symbols-outlined">smart_toy</span></div>
            <div class="chat-bubble typing-indicator"><span></span><span></span><span></span></div>`;
        messagesEl.appendChild(typing);
        messagesEl.scrollTop = messagesEl.scrollHeight;

        let answer = fallbackAnswer;
        if (tryAI) {
            const aiAnswer = await api.chatFollowUp(prompt.id, question);
            if (aiAnswer) answer = aiAnswer;
        }

        setTimeout(() => {
            typing.remove();
            const aiMsg = document.createElement('div');
            aiMsg.className = 'chat-message ai-message';
            aiMsg.innerHTML = `<div class="chat-avatar"><span class="material-symbols-outlined">smart_toy</span></div>
                <div class="chat-bubble"><p>${escapeHtml(answer)}</p></div>`;
            messagesEl.appendChild(aiMsg);
            messagesEl.scrollTop = messagesEl.scrollHeight;
        }, 700 + Math.random() * 500);
    }

    // ----------------------------------------------------------
    // 12. CONTEXTUAL RESPONSE GENERATOR (local fallback)
    // ----------------------------------------------------------
    function generateContextualResponse(question, prompt) {
        const q = question.toLowerCase();
        const followUps = getFollowUps(prompt);

        if (followUps) {
            for (const fu of followUps) {
                const words = fu.q.toLowerCase().split(/\s+/);
                const matchCount = words.filter(w => w.length > 3 && q.includes(w)).length;
                if (matchCount >= 2) return fu.a;
            }
        }

        if (q.includes('cost') || q.includes('price') || q.includes('fee') || q.includes('how much'))
            return `Pricing details related to "${prompt.category}" vary by route, fare type, and booking date. For accurate pricing, check your booking on brusselsairlines.com or contact our Service Center at +32 2 723 23 23.`;
        if (q.includes('time') || q.includes('how long') || q.includes('when'))
            return `Timing for ${prompt.category.toLowerCase()}-related matters depends on your itinerary. Check brusselsairlines.com for real-time information.`;
        if (q.includes('cancel') || q.includes('refund'))
            return `Cancellation and refund policies depend on your fare type. Flex fares offer free changes and full refunds. Manage cancellations through "My Bookings" on brusselsairlines.com.`;
        if (q.includes('contact') || q.includes('help') || q.includes('phone') || q.includes('email'))
            return `Reach Brussels Airlines via: Phone (+32 2 723 23 23, daily 8:00–22:00 CET), Live chat on brusselsairlines.com, or social media (@FlyingBrussels).`;

        return `Great question about ${prompt.category.toLowerCase()}. Based on Brussels Airlines and United Airlines policies, I'd recommend checking brusselsairlines.com or contacting our Service Center.`;
    }

    // ----------------------------------------------------------
    // 13. SORT CONTROLS
    // ----------------------------------------------------------
    function initSortControls() {
        $$('.sort-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                $$('.sort-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                currentSort = btn.dataset.sort;
                activePromptId = null;
                renderPromptList();
            });
        });
    }

    // ----------------------------------------------------------
    // 14. RESET BUTTON
    // ----------------------------------------------------------
    function addResetButton() {
        const bar = document.querySelector('.ranking-info-inner');
        const btn = document.createElement('button');
        btn.className = 'reset-demo-btn';
        btn.innerHTML = '<span class="material-symbols-outlined">restart_alt</span> Reset Demo';
        btn.addEventListener('click', () => {
            localStorage.removeItem(STORAGE_KEY);
            prompts = JSON.parse(JSON.stringify(PROMPTS_SEED));
            activePromptId = null;
            updateStats();
            renderPromptList();
            renderCategoryFilters();
        });
        bar.appendChild(btn);
    }

    // ----------------------------------------------------------
    // 15. ASK ANYTHING — SEARCH BAR
    // ----------------------------------------------------------
    function initSearchBar() {
        const input = document.getElementById('fupSearchInput');
        const btn   = document.getElementById('fupSearchBtn');
        const feedback = document.getElementById('fupSearchFeedback');
        if (!input || !btn) return;

        async function performSearch() {
            const query = input.value.trim();
            if (!query) return;

            const keywords = query.toLowerCase().split(/\s+/).filter(w => w.length > 2);
            if (keywords.length === 0) {
                feedback.innerHTML = '<div class="no-match"><span class="material-symbols-outlined">info</span> Please enter a more detailed question</div>';
                return;
            }

            // Score every prompt by keyword overlap + relevance weight
            const scored = prompts.map(p => {
                const qLow = p.question.toLowerCase();
                const catLow = (p.category || '').toLowerCase();
                let hits = 0;
                let exactPhrase = qLow.includes(query.toLowerCase()) ? 5 : 0;
                keywords.forEach(kw => {
                    if (qLow.includes(kw)) hits += 2;
                    if (catLow.includes(kw)) hits += 1;
                });
                // Boost by rank score (clicks × relevance)
                const relevanceBoost = rankScore(p) * 0.01;
                return { prompt: p, score: hits + exactPhrase + relevanceBoost };
            });

            scored.sort((a, b) => b.score - a.score);
            const best = scored[0];

            if (!best || best.score <= 0) {
                feedback.innerHTML = '<div class="no-match"><span class="material-symbols-outlined">search_off</span> No matching question found — try different keywords</div>';
                return;
            }

            // Record a signal for the matched prompt (search-driven relevance)
            best.prompt.clicks += 1;
            await api.recordSignal(best.prompt.id, 'search');
            saveState(prompts);

            // Switch category to show this prompt if needed
            if (currentCategory !== 'all' && currentCategory !== best.prompt.category) {
                currentCategory = 'all';
                renderCategoryFilters();
            }

            // Set active and re-render
            activePromptId = best.prompt.id;
            updateStats();
            renderPromptList();

            // Show feedback
            feedback.innerHTML = `<div class="match-found"><span class="material-symbols-outlined">check_circle</span> Best match: "${best.prompt.question.substring(0, 70)}${best.prompt.question.length > 70 ? '...' : ''}" &nbsp;·&nbsp; +1 signal recorded</div>`;

            // Scroll to the matched prompt
            setTimeout(() => {
                const el = document.querySelector(`.fup-prompt-item.active`);
                if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }, 100);

            // Clear feedback after 4 seconds
            setTimeout(() => { feedback.innerHTML = ''; }, 4000);
        }

        btn.addEventListener('click', performSearch);
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') { e.preventDefault(); performSearch(); }
        });
    }

    // ----------------------------------------------------------
    // 16. INIT
    // ----------------------------------------------------------
    document.addEventListener('DOMContentLoaded', async () => {
        // Try loading from backend — retry up to 3 times on failure
        // (Azure App Service cold start can cause the first request to fail)
        let backendData = null;
        for (let attempt = 1; attempt <= 3; attempt++) {
            backendData = await api.fetchPrompts();
            if (backendData && backendData.length > 0) break;
            console.warn(`Backend fetch attempt ${attempt}/3 returned no data, retrying...`);
            await new Promise(r => setTimeout(r, 1500 * attempt)); // 1.5s, 3s, 4.5s
        }

        if (backendData && backendData.length > 0) {
            prompts = backendData;
            console.info(`Loaded ${prompts.length} prompts from backend API`);
        } else {
            prompts = initPrompts();
            console.info(`Using local seed data (${prompts.length} prompts)`);
        }

        renderCategoryFilters();
        renderPromptList();
        updateStats();
        initSortControls();
        addResetButton();
        initSearchBar();
    });

})();
