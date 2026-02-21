# ============================================================
# Seed Script — populates Cosmos DB with initial prompt data
# Run: python seed_data.py
# ============================================================

import sys
import os

# Add parent to path so imports work
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from services.db_service import get_db
from models.prompt import Prompt

SEED_PROMPTS = [
    Prompt(
        id="p1",
        category="Check-in",
        question="How do I reset my password?",
        answer="To reset your password, go to the Brussels Airlines login page and click \"Forgot password.\" Enter the email address associated with your account. You'll receive a password reset link within a few minutes. Click the link, create a new password that meets our security requirements (minimum 8 characters, one uppercase letter, one number), and confirm. If you don't receive the email, check your spam folder or contact our support team.",
        clicks=50,
        daily_relevance=1.0,
        follow_ups=[
            {"q": "What if I don't receive the reset email?", "a": "If you haven't received the password reset email within 10 minutes, first check your spam/junk folder. Make sure you entered the correct email address associated with your account. If the issue persists, try using a different email client or contact our support team at +32 2 723 23 23 who can manually reset your password."},
            {"q": "Can I change my password without the reset link?", "a": "Yes — if you're currently logged in, go to My Profile → Security Settings → Change Password. You'll need to enter your current password and then set a new one. This method doesn't require an email reset link."}
        ],
    ),
    Prompt(
        id="p2",
        category="Booking",
        question="Where can I view my order history?",
        answer="You can view your complete order history by logging into your Brussels Airlines account and navigating to \"My Bookings.\" This section displays all past and upcoming reservations including flight details, booking references, payment history, and e-tickets. You can also access this directly at brusselsairlines.com/my-bookings by entering your booking reference and last name, even without an account.",
        clicks=34,
        daily_relevance=0.95,
        follow_ups=[
            {"q": "How far back does the order history go?", "a": "Your booking history is retained for up to 3 years from the date of travel. For older records, you can contact our customer service team who can look up historical bookings using your frequent flyer number or email address."},
            {"q": "Can I download my booking receipts?", "a": "Yes, from the My Bookings page, open any reservation and click \"Download receipt\" or \"E-ticket confirmation\" to get a PDF. This includes the full fare breakdown, taxes, and payment method used."}
        ],
    ),
    Prompt(
        id="p3",
        category="Booking",
        question="Can I change my plan later?",
        answer="Yes, you can modify your booking depending on your fare type. Flex and Bizz fares allow free changes, while Light and Economy fares may incur a change fee plus any fare difference. Changes can be made through \"My Bookings\" on brusselsairlines.com, the Brussels Airlines app, or by contacting our Service Center. Changes must be made before the scheduled departure time.",
        clicks=21,
        daily_relevance=0.88,
        follow_ups=[
            {"q": "What changes are free of charge?", "a": "Flex fares allow free date and time changes. Name corrections (minor spelling errors) are typically free for all fare types. Upgrades can be purchased at any time."},
            {"q": "Can I change to a different airline?", "a": "If your booking includes a codeshare flight, changes depend on the interline agreement. Generally, you can change the date and time while staying on the same route."}
        ],
    ),
    Prompt(
        id="p4",
        category="Help & Service",
        question="How do I contact support?",
        answer="You can reach Brussels Airlines support through multiple channels: Phone: +32 2 723 23 23 (available daily 8:00–22:00 CET). Live chat: Available on brusselsairlines.com during business hours. Social media: Message us on Twitter/X (@FlyingBrussels) or Facebook. Email: Through the contact form on our website. For urgent issues at the airport, visit our service desk in the terminal.",
        clicks=11,
        daily_relevance=0.92,
        follow_ups=[
            {"q": "What is the fastest way to get help?", "a": "The live chat on our website typically has the shortest wait time (under 5 minutes during off-peak hours). For immediate airport-related issues, the service desk at the terminal is your fastest option."},
            {"q": "Is there 24/7 support?", "a": "Our phone line operates 8:00–22:00 CET. For after-hours emergencies, an automated system can rebook you, or you can use the Brussels Airlines app self-service features."}
        ],
    ),
    Prompt(
        id="p5",
        category="On board amenities",
        question="What inflight entertainment does United Airlines offer?",
        answer="United Airlines offers a personal on-demand entertainment system on most aircraft. Enjoy hundreds of movies, TV shows, music, podcasts, and games on seatback screens or stream to your personal device via the United app. International long-haul flights feature an expanded library with content in multiple languages.",
        clicks=18,
        daily_relevance=0.72,
        follow_ups=[
            {"q": "Do I need to download anything before the flight?", "a": "Yes, we recommend downloading the United Airlines app before your flight. On aircraft without seatback screens, the app is required to stream entertainment."},
            {"q": "Is Wi-Fi available on all flights?", "a": "Wi-Fi is available on most United flights, though connectivity and speed vary by aircraft type. Basic messaging may be complimentary on select aircraft. Full internet packages start at $8 per segment."}
        ],
    ),
    Prompt(
        id="p6",
        category="Baggage",
        question="What are the carry-on and checked baggage rules?",
        answer="Carry-on: One bag (max 56×35×22 cm) plus one personal item. Checked baggage varies by fare: Economy Light — no free checked bag; Economy — 1 bag (23 kg max); Flex — 2 bags (23 kg each); Business — 2 bags (32 kg each). For codeshare flights with United Airlines, the operating carrier's rules apply.",
        clicks=42,
        daily_relevance=1.0,
        follow_ups=[
            {"q": "How much does an extra bag cost?", "a": "Extra bag fees depend on the route. For transatlantic flights: 1st extra bag is approximately €70 online (€100 at airport), 2nd extra bag is €100 online (€150 at airport)."},
            {"q": "Can I bring sports equipment?", "a": "Yes, sports equipment like skis, golf clubs, surfboards, and bicycles can be transported as checked baggage. These must be pre-booked and packed in appropriate protective cases."}
        ],
    ),
    Prompt(
        id="p7",
        category="Baggage",
        question="My baggage is delayed — what do I do?",
        answer="Report it immediately at the airport baggage service counter before leaving arrivals. A Property Irregularity Report (PIR) will be filed and you'll receive a tracking reference number. Most delayed bags are delivered within 24-48 hours. Keep all receipts for essential purchase reimbursement.",
        clicks=29,
        daily_relevance=0.96,
        follow_ups=[
            {"q": "Will the airline deliver my bag to my hotel?", "a": "Yes, once your delayed bag is located, it will typically be delivered to your hotel or address free of charge."},
            {"q": "What if my bag is never found?", "a": "If your bag hasn't been found within 21 days, it's classified as lost. You can file a formal claim for compensation up to approximately €1,600 under the Montreal Convention."}
        ],
    ),
    Prompt(
        id="p8",
        category="Check-in",
        question="What check-in options are available?",
        answer="Online check-in opens 24 hours before departure on brusselsairlines.com or the Brussels Airlines app. Mobile check-in gives you a digital boarding pass. Airport check-in is available at self-service kiosks (from 3 hours before) and staffed counters.",
        clicks=37,
        daily_relevance=0.98,
        follow_ups=[
            {"q": "When does check-in close?", "a": "Online check-in closes 1 hour before departure. Airport counters close 45 minutes before European flights and 60 minutes before intercontinental flights."},
            {"q": "Can I check in for all connecting flights at once?", "a": "Yes, if all flights are on the same booking, online check-in will typically issue boarding passes for all segments."}
        ],
    ),
    Prompt(
        id="p9",
        category="Connecting flights",
        question="Will my luggage transfer automatically on connecting flights?",
        answer="When both flights are on the same booking, your checked luggage is automatically transferred in most cases. However, for flights arriving in the United States, you must collect your luggage at the first US port of entry, clear customs, and re-check your bags.",
        clicks=26,
        daily_relevance=0.85,
        follow_ups=[
            {"q": "How do I know if my bags will transfer?", "a": "When you check in, the agent or system will issue baggage tags showing the final destination. If the tag shows your end destination, bags transfer automatically."},
            {"q": "What's the minimum connection time?", "a": "At Brussels Airport: 40 minutes for Schengen, 50 minutes for international. At major US hubs: typically 90-120 minutes due to customs."}
        ],
    ),
    Prompt(
        id="p10",
        category="Help & Service",
        question="What are my rights if my flight is cancelled?",
        answer="Under EU Regulation 261/2004, you're entitled to: re-routing or full refund; care (meals, hotel); compensation of €250-€600 depending on distance, unless cancelled 14+ days in advance or due to extraordinary circumstances.",
        clicks=33,
        daily_relevance=0.94,
        follow_ups=[
            {"q": "How much compensation am I entitled to?", "a": "Under 1,500 km — €250; 1,500-3,500 km — €400; Over 3,500 km — €600. Extraordinary circumstances exempt the airline from compensation."},
            {"q": "How do I claim compensation?", "a": "Submit a claim through brusselsairlines.com under Help & Contact → Flight Irregularities → Submit a Claim. Claims are typically processed within 30 days."}
        ],
    ),
    Prompt(
        id="p11",
        category="Additional services",
        question="How do I select a special meal?",
        answer="Request a special meal through \"Manage My Booking\" → \"Special Meals.\" Options include vegetarian, vegan, kosher, halal, gluten-free, and more. Requests must be made at least 24 hours before departure.",
        clicks=15,
        daily_relevance=0.65,
        follow_ups=[
            {"q": "What special meal codes are available?", "a": "Common codes: VGML (vegan), VLML (vegetarian), KSML (kosher), MOML (halal), GFML (gluten-free), DBML (diabetic), CHML (child meal)."},
            {"q": "Can I change my meal after booking?", "a": "Yes, up to 24 hours before departure through Manage My Booking. After that deadline, changes cannot be guaranteed."}
        ],
    ),
    Prompt(
        id="p12",
        category="Additional services",
        question="What are the rules for travelling with pets?",
        answer="Small dogs and cats (up to 8 kg including carrier) can travel in the cabin. Cabin pet fee is approximately €50-200 depending on the route. Larger animals travel in the cargo hold. Book pet transport at least 48 hours in advance.",
        clicks=12,
        daily_relevance=0.70,
        follow_ups=[
            {"q": "Which breeds are restricted?", "a": "Brachycephalic (short-nosed) breeds like Pugs, Bulldogs, and French Bulldogs are restricted from cargo hold transport due to breathing difficulties at altitude."},
            {"q": "What documents do I need for my pet?", "a": "Pet passport with up-to-date rabies vaccination, microchip number, and health certificate issued within 10 days of travel."}
        ],
    ),
    Prompt(
        id="p13",
        category="Connecting flights",
        question="What if I miss my connecting flight?",
        answer="If you miss your connection due to a delay on a previous flight within the same booking, the airline will rebook you at no cost. Visit the transfer desk or use the Brussels Airlines app for rebooking options.",
        clicks=19,
        daily_relevance=0.82,
        follow_ups=[
            {"q": "Can I rebook myself through the app?", "a": "Yes, the Brussels Airlines app has a rebooking feature for irregular operations. Go to My Bookings → select the affected flight → Rebooking options."},
            {"q": "Who pays for the hotel if I'm stranded?", "a": "If the missed connection was caused by the airline, they provide accommodation and meals. You'll typically receive vouchers at the airport."}
        ],
    ),
    Prompt(
        id="p14",
        category="Booking",
        question="How do I cancel my booking and get a refund?",
        answer="Go to \"My Bookings,\" select your booking, and click \"Cancel.\" Flex fares get full refunds. Economy minus cancellation fee. Light fares are typically non-refundable (only taxes refunded). Within 24 hours of booking, most fares can be cancelled with a full refund.",
        clicks=38,
        daily_relevance=0.97,
        follow_ups=[
            {"q": "Can I get a refund for a non-refundable fare?", "a": "Only government taxes and airport fees are refunded. However, if the airline cancels your flight, you're entitled to a full refund regardless of fare type."},
            {"q": "How long does the refund take?", "a": "Credit card refunds appear within 7-14 business days. Bank transfers may take up to 20 business days."}
        ],
    ),
    Prompt(
        id="p15",
        category="On board amenities",
        question="What inflight services does United Airlines offer?",
        answer="Economy (long-haul): complimentary meals, beverages, blanket, and pillow. Business/Polaris: multi-course dining, lie-flat seats, amenity kits. All cabins have USB/power outlets on most aircraft. Wi-Fi available for purchase.",
        clicks=14,
        daily_relevance=0.68,
        follow_ups=[
            {"q": "Can I pre-order my meal?", "a": "On United Polaris international flights, you can pre-select your main course through the United app starting 30 days before departure."},
            {"q": "Is there a buy-on-board menu?", "a": "On short-haul flights in Economy, United offers a buy-on-board menu with sandwiches, snacks, and beverages via credit/debit card only."}
        ],
    ),
    Prompt(
        id="p16",
        category="Baggage",
        question="How do I report damaged baggage?",
        answer="Report damage immediately at the airport baggage service counter. A Damage Report will be filed. You must file a written claim within 7 days. Provide photos of damage, baggage tags, boarding passes, and purchase receipts.",
        clicks=16,
        daily_relevance=0.78,
        follow_ups=[
            {"q": "What counts as damage?", "a": "Covered: broken wheels, torn fabric, crushed structure, broken handles, damaged zippers. NOT covered: normal wear and tear (scratches, scuffs, minor dents)."},
            {"q": "Can I get a replacement bag?", "a": "Some airlines offer immediate replacement bags at the airport. Otherwise, submit a repair invoice for reimbursement or claim the depreciated replacement value."}
        ],
    ),
]


def seed():
    """Seed all prompts into Cosmos DB."""
    db = get_db()
    print(f"Seeding {len(SEED_PROMPTS)} prompts into Cosmos DB...")
    for prompt in SEED_PROMPTS:
        doc = prompt.model_dump()
        db.upsert_prompt(doc)
        print(f"  ✓ {prompt.id}: {prompt.question[:50]}...")
    print("Done! All prompts seeded.")


if __name__ == "__main__":
    seed()
