# ============================================================
# Bulk Import — loads the full 350-question FAQ into Cosmos DB
# All prompts start at 0 clicks. Ranking is purely traffic-driven.
# Run: python bulk_import.py
# ============================================================

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from services.db_service import get_db
from models.prompt import Prompt
import hashlib

# ── Helper: deterministic ID from question text ──
def qid(cat_prefix, idx):
    return f"{cat_prefix}{idx:03d}"


# ============================================================
# ALL QUESTIONS — grouped by category
# ============================================================

QUESTIONS = {

# ─────────────────────────────────────────────
"Booking": [
    "How can I book a Brussels Airlines flight online?",
    "Can I reserve a seat before paying?",
    "How long can I hold a booking before confirming?",
    "Why is my payment for the ticket failing?",
    "Can I book a multi-city itinerary?",
    "What forms of payment does Brussels Airlines accept?",
    "Can I book a ticket for someone else?",
    "Why did the fare change during my booking?",
    "How do I check the status of my reservation?",
    "What is the difference between Light, Classic, and Flex fares?",
    "Can I book travel for a group?",
    "Can infants travel for free?",
    "Is there a discount for children?",
    "Can I add travel insurance to my booking?",
    "How do I apply a voucher or discount code?",
    "Can I reassign a ticket to another passenger?",
    "How far in advance can I book flights?",
    "Can I book special assistance during reservation?",
    "How do I book an unaccompanied minor ticket?",
    "Do I need an account to book flights?",
    "Can I book connecting flights with partner airlines?",
    "How do I request a business class upgrade?",
    "Are refundable tickets available?",
    "Can I split my reservation into two separate bookings?",
    "Can I add bags while booking?",
    "Can I purchase carbon-offset options?",
    "How do I know if my booking is confirmed?",
    "Can I book flights over the phone?",
    "What documents do I need to provide during booking?",
    "Can I book flights using airline miles?",
    "Does Brussels Airlines allow open-jaw itineraries?",
    "What if I enter the wrong email during booking?",
    "Can I book flights for my entire family at once?",
    "Can I combine miles and cash when paying?",
    "How do I modify meal selections after booking?",
    "Are taxes refundable if I cancel?",
    "Can I book a stopover via Brussels?",
    "What is the minimum age to book a flight?",
    "Does Brussels Airlines offer student fares?",
    "How can I check seat availability before purchasing?",
    "Can I request wheelchair service during booking?",
    "Do Brussels Airlines fares include meals?",
    "Can I book with multiple currencies?",
    "Where can I download my booking invoice?",
    "What happens if my booking fails but I was charged?",
],

# ─────────────────────────────────────────────
"Baggage": [
    "What is the cabin baggage allowance on Brussels Airlines?",
    "What is the checked baggage weight limit?",
    "What items are prohibited in baggage?",
    "Can I carry liquids in my hand luggage?",
    "What happens if my suitcase exceeds weight limits?",
    "Can I add extra baggage after booking?",
    "How much does extra baggage cost?",
    "Can I bring sports equipment?",
    "Can I take musical instruments onboard?",
    "Are drones allowed in checked bags?",
    "Are lithium batteries allowed?",
    "Can I bring food items from home?",
    "What are the rules for transporting alcohol?",
    "Can I check in a bicycle?",
    "Are pets allowed as baggage or cabin?",
    "How do I pack medication properly?",
    "What happens if my baggage is lost?",
    "How do I file a baggage claim?",
    "How do I track delayed baggage?",
    "What compensation is available for damaged luggage?",
    "Can I bring baby strollers?",
    "Can I carry fragile items?",
    "Will my baggage transfer during layovers?",
    "What labels must I put on my luggage?",
    "Can I pre-purchase luggage online?",
    "Are cabin baggage size rules strict?",
    "Can I share baggage allowance with a partner?",
    "Can I carry duty-free bags onboard?",
    "Can I bring a garment bag?",
    "Are there special rules for musical instruments?",
    "What if my baggage does not arrive in Brussels?",
    "What are the rules for soft vs. hard suitcases?",
    "Can I check electronic devices?",
    "Can I carry medical devices onboard?",
    "Are there special baggage rules for Africa flights?",
    "What documents do I need for pet transport?",
    "Can I travel with frozen food?",
    "Can I bring souvenirs like knives?",
    "Are hoverboards allowed?",
    "Can I check large artwork?",
    "What happens to unclaimed baggage?",
    "How do I appeal a baggage compensation decision?",
    "What if my delayed bag arrives after I leave the airport?",
    "Can someone else pick up my delayed baggage?",
],

# ─────────────────────────────────────────────
"Check-in & Boarding": [
    "When does online check-in open?",
    "Why can't I check-in online?",
    "When does online check-in close?",
    "Do I need to print my boarding pass?",
    "Can I use mobile boarding passes?",
    "What is the latest time to drop bags?",
    "How early should I arrive at Brussels Airport?",
    "How do I know my boarding gate?",
    "What if my gate changes suddenly?",
    "Can I change seats after check-in?",
    "Why was my seat changed?",
    "How do boarding groups work?",
    "Do families board early?",
    "Can I get priority boarding?",
    "What if I miss boarding?",
    "Why was I denied boarding?",
    "Can I check-in for partner airline flights?",
    "Can I check-in at the airport kiosks?",
    "Can I check-in multiple passengers at once?",
    "What documents do I need for check-in?",
    "What if my boarding pass won't scan?",
    "Can I board with expired ID?",
    "Can infants travel without ID?",
    "How are standby passengers boarded?",
    "What if I lose my boarding pass?",
    "Can I change my seat to an exit row?",
    "Can I bring my own food through security?",
    "Do I need document verification for certain destinations?",
    "Does Brussels Airlines offer fast-track security?",
    "How do I confirm my boarding zone?",
    "What if my flight is overbooked?",
    "Can I request early boarding due to anxiety or medical reasons?",
    "Can I check-in with only a booking reference?",
],

# ─────────────────────────────────────────────
"Refunds & Changes": [
    "What is the refund policy for Brussels Airlines?",
    "How do I cancel my flight online?",
    "Are cancellation fees refundable?",
    "How long do refunds take to process?",
    "Can I change my flight date?",
    "Can I rebook to a different destination?",
    "What happens if Brussels Airlines cancels my flight?",
    "Can I get compensation for delays?",
    "What if I miss my flight?",
    "Can I change only one segment of my trip?",
    "Can I get a refund for my add-ons?",
    "How does EU261 compensation work?",
    "What if my visa was rejected?",
    "What if my passport expired before travel?",
    "Can I switch to an earlier flight?",
    "Why was my refund request denied?",
    "Can I cancel a flight booked through a travel agent?",
    "What are the rules for medical refunds?",
    "Can I change a non-refundable ticket?",
    "What if the fare drops after I book?",
    "Can I cancel only one passenger in a booking?",
    "How do I track the status of my refund?",
    "What is an involuntary refund?",
    "What is a voluntary refund?",
    "Can I get travel credits instead of cash?",
    "How do I submit medical documents?",
    "What if I entered the wrong passenger name?",
    "Can I modify my booking after check-in?",
    "Can I change my cabin class?",
    "Can I request a refund for unused baggage fees?",
    "Can I request compensation for missed connections?",
    "How do schedule changes affect my booking?",
    "Can I reopen a closed refund request?",
],

# ─────────────────────────────────────────────
"Travel Requirements": [
    "Do I need a passport to fly within EU?",
    "Do I need a visa for flights to Africa?",
    "Can minors travel alone?",
    "What are vaccine requirements?",
    "What if my passport expires soon?",
    "Do I need travel insurance?",
    "What documents are required for U.S. travel?",
    "Can I travel with a temporary passport?",
    "Are COVID-19 restrictions still active?",
    "What documents do children need?",
    "Are birth certificates accepted for domestic travel?",
    "What if my travel documents are lost?",
    "Do I need a return ticket for immigration?",
    "Can I travel while pregnant?",
    "Do I need permission to travel with someone else's child?",
    "Are pets allowed to travel internationally?",
    "Can I carry prescription medication?",
    "Are there restrictions for carrying cash?",
    "What is ESTA?",
    "Can I enter Schengen with a visa on arrival?",
    "What items must be declared at customs?",
    "Can I bring cultural artifacts home?",
    "Do I need hotel confirmation?",
    "Can I fly if my ID expired yesterday?",
    "What if I am denied boarding due to documents?",
    "Do I need a work visa if transiting?",
    "Do I need biometrics?",
    "Can I travel with dual citizenship?",
    "What are travel rules for refugees?",
    "Can I travel with digital ID?",
],

# ─────────────────────────────────────────────
"Special Assistance": [
    "How do I request wheelchair assistance?",
    "Can I fly with a service animal?",
    "Can blind or visually impaired passengers travel alone?",
    "Does Brussels Airlines offer medical oxygen?",
    "Can I bring a CPAP machine?",
    "What support exists for autistic passengers?",
    "How do I request special meals?",
    "Can I pre-board if I need assistance?",
    "What documents do I need for medical clearance?",
    "Are there seats for passengers with limited mobility?",
    "Can I travel after surgery?",
    "Can I bring my own wheelchair?",
    "What if I need help transferring between gates?",
    "How do I request onboard storage for equipment?",
    "Is emotional support animal accepted?",
    "Can someone accompany me to the gate?",
    "How early should I arrive if I need assistance?",
    "Can I get priority check-in?",
    "What assistance is available at Brussels Airport?",
    "Can seniors get travel assistance?",
    "Do I need paperwork for mental-health-related travel support?",
],

# ─────────────────────────────────────────────
"In-flight Experience": [
    "Is Wi-Fi available on Brussels Airlines flights?",
    "What meals are offered onboard?",
    "Can I request a vegan meal?",
    "Are drinks complimentary?",
    "Does the aircraft have charging ports?",
    "What entertainment options exist?",
    "Can I change seats during flight?",
    "Do you provide blankets and pillows?",
    "Can I upgrade onboard?",
    "Are bassinets available?",
    "Can I bring my own snacks?",
    "Is alcohol served?",
    "Are seats comfortable for long-haul flights?",
    "What languages do cabin crew speak?",
    "Can I use Bluetooth devices?",
    "Do you serve halal meals?",
    "Are toiletries provided?",
    "Can I move to an empty row?",
    "What if I feel unwell during flight?",
    "Can I request noise-canceling headphones?",
    "Are overhead bins first-come, first-served?",
    "Are there kid activity packs?",
],

# ─────────────────────────────────────────────
"Loyalty Program": [
    "How do I earn miles?",
    "How do I redeem miles?",
    "Do miles expire?",
    "How do I claim missing miles?",
    "Can I transfer miles?",
    "Is there a family miles account?",
    "What are elite tiers?",
    "Can I upgrade with miles?",
    "What partner airlines earn miles?",
    "What is the difference between status and award miles?",
    "How do I check tier progression?",
    "Can miles be refunded after cancellation?",
    "Are miles earned on promotional fares?",
    "Can I buy additional miles?",
    "How do I link miles to my booking?",
],

# ─────────────────────────────────────────────
"Customer Support": [
    "How do I contact Brussels Airlines support?",
    "What are call center hours?",
    "Can I chat with customer service online?",
    "How long do support responses take?",
    "Where do I file a complaint?",
    "How do I compliment crew members?",
    "Where can I submit lost item reports?",
    "How do I request written confirmation of disruptions?",
    "Can I speak to airport staff directly?",
    "What if I cannot reach support?",
    "Can I request call-back service?",
    "Can I request documentation for insurance?",
    "How do I report service issues?",
    "How do I follow up on a case?",
    "Can I get assistance in French or Dutch?",
],

# ─────────────────────────────────────────────
"Website & Account": [
    "Why can't I log in to my account?",
    "How do I reset my password?",
    "Why is the website not loading?",
    "How do I change my email?",
    "Can I manage multiple bookings in my account?",
    "Why are my miles not showing?",
    "How do I update personal information?",
    "How do I enable notifications?",
    "Are my payment details stored securely?",
    "Why can't I add my passport details?",
    "How do I switch website language?",
    "Why am I getting duplicate emails?",
    "Where can I download receipts?",
    "How do I close my account?",
    "How do I view past trips?",
    "Why is the mobile app crashing?",
    "Can I sync my bookings to my phone calendar?",
],

# ─────────────────────────────────────────────
"Safety & Operations": [
    "Why was my flight delayed?",
    "What happens during turbulence?",
    "Are Brussels Airlines aircraft safe?",
    "How often are planes inspected?",
    "What weather conditions cause cancellations?",
    "What happens if the pilot becomes unwell?",
    "Can I visit the cockpit?",
    "Are there restrictions on photography onboard?",
    "What should I do if I lose something at the airport?",
    "How eco-friendly is Brussels Airlines?",
    "Does Brussels Airlines use sustainable fuel?",
    "How do I learn aircraft types for my flight?",
    "Why was my luggage opened for inspection?",
    "What happens during emergency landings?",
    "Can I fly if I have a cold?",
    "Why is my flight route different each time?",
    "Can I bring gifts wrapped in paper?",
    "Why did my flight get diverted?",
    "What happens if cabin crew strike?",
    "How does Brussels Airlines handle severe weather?",
    "What is the policy for pets in cabin?",
    "What aircraft does Brussels Airlines operate?",
    "Why was my flight rescheduled?",
    "How loud is the cabin environment?",
    "Can I tour the hangar?",
],

}  # end QUESTIONS


# ============================================================
# CATEGORY PREFIXES for IDs
# ============================================================
CAT_PREFIX = {
    "Booking":              "bk",
    "Baggage":              "bg",
    "Check-in & Boarding":  "ci",
    "Refunds & Changes":    "rf",
    "Travel Requirements":  "tr",
    "Special Assistance":   "sa",
    "In-flight Experience": "if",
    "Loyalty Program":      "lp",
    "Customer Support":     "cs",
    "Website & Account":    "wa",
    "Safety & Operations":  "so",
}


def build_prompts():
    """Build Prompt objects from the question bank."""
    prompts = []
    for category, questions in QUESTIONS.items():
        prefix = CAT_PREFIX[category]
        for i, q in enumerate(questions, start=1):
            prompts.append(Prompt(
                id=f"{prefix}{i:03d}",
                category=category,
                question=q,
                answer="",           # AI will generate answers on-demand
                clicks=0,            # Start at zero — ranking is traffic-driven
                daily_relevance=1.0, # Equal relevance to start
                follow_ups=[],
            ))
    return prompts


def clear_old_prompts(db):
    """Delete all existing prompts from Cosmos DB."""
    print("Clearing old prompts...")
    old = db.get_all_prompts()
    count = 0
    for doc in old:
        try:
            db.delete_prompt(doc["id"], doc["category"])
            count += 1
        except Exception as e:
            print(f"  ⚠ Could not delete {doc['id']}: {e}")
    print(f"  Deleted {count} old prompt(s).")


def seed():
    db = get_db()

    # Step 1: Clear old data
    clear_old_prompts(db)

    # Step 2: Insert new prompts
    prompts = build_prompts()
    total = len(prompts)
    print(f"\nImporting {total} prompts across {len(QUESTIONS)} categories...\n")

    success = 0
    for i, p in enumerate(prompts, start=1):
        try:
            db.upsert_prompt(p.model_dump())
            success += 1
            if i % 25 == 0 or i == total:
                print(f"  [{i:3d}/{total}] {p.category:22s} — {p.question[:55]}...")
        except Exception as e:
            print(f"  ✗ {p.id}: {e}")

    print(f"\n✅ Done! {success}/{total} prompts imported successfully.")
    print(f"\n📊 Category breakdown:")
    for cat, qs in QUESTIONS.items():
        print(f"   {cat:24s}  {len(qs):3d} questions")
    print(f"   {'─'*24}  {'─'*3}")
    print(f"   {'Total':24s}  {total:3d} questions")
    print(f"\n🎯 All prompts start at 0 clicks. Ranking is now purely traffic-driven.")


if __name__ == "__main__":
    seed()
