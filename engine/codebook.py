"""Codebook for the re-booking discovery engine.

Each feedback item is tagged on four axes (multi-label where noted):
  1. stage     - where in the journey the text sits
  2. return    - what it says about the person's own repeat behaviour
  3. drivers   - WHY they did / did not come back (multi-label)
  4. category  - service category mentioned (multi-label)
plus city mentions and a 'customer-side controllable' flag per driver.

The same definitions are used in the Claude prompt (llm_prompt) and in the
keyword fallback (RULES) so both layers can be compared against the
hand-labelled golden set.
"""

STAGES = {
    "need": "Deciding a service is needed / timing / trigger",
    "booking": "Searching, choosing, slots, price shown, booking",
    "delivery": "The visit itself: professional, quality, time, behaviour",
    "after": "After the job: payment, rating, redo, warranty, refund, support",
    "next_need": "A later need: same or different service, where they went",
}

RETURN = {
    "repeat": "Says they have used UC more than once / regularly",
    "lapsed": "Says they stopped, will not use again, uninstalled, switched",
    "first": "Talks about a first or only booking",
    "unknown": "No signal",
}

# driver code -> (label, customer-side controllable?, description)
DRIVERS = {
    "D01_no_trigger": ("No reason to come back yet", True,
        "Need is infrequent or not top of mind; nothing prompted a next booking"),
    "D02_category_blindspot": ("Didn't know / think UC does X", True,
        "Uses UC for one category only; unaware or does not think of it for others"),
    "D03_direct_to_pro": ("Went direct to the professional", True,
        "Saved the pro's number, called them directly next time, pro asked to book offline"),
    "D04_local_network": ("Local guy / neighbour / society group", True,
        "Uses a local provider, building staff, society WhatsApp group, family referral, maid"),
    "D05_price": ("Price felt high", False,
        "Expensive, cheaper outside, platform fee, visit charges (pricing is out of scope)"),
    "D06_pro_variance": ("Inconsistent professional quality", False,
        "Good once, bad next time; cannot get the same pro; skill varies"),
    "D07_availability": ("No slot / no pro / cancelled", False,
        "No professionals available, last-minute cancellation, long wait"),
    "D08_upsell_parts": ("Upsell / parts / rate card surprise", True,
        "Unexpected extra charges, spare parts, gas refill, 'needs repair' pressure"),
    "D09_after_service_gap": ("Problem after the job, hard to resolve", True,
        "Issue came back, redo/warranty/refund friction, support bots, no follow-up"),
    "D10_app_support": ("App, payment or support friction", True,
        "App bugs, payment, address, chatbot, can't reach a human"),
    "D11_trust_safety": ("Trust, safety, damage", False,
        "Damage to property, safety concern, behaviour"),
    "D12_habit_convenience": ("Convenience / reliability habit (positive)", True,
        "On time, hassle-free, 'my go-to', 'always use', trust built"),
    "D13_favourite_pro": ("Wants the same pro again (positive)", True,
        "Asks for same professional, rebooks a named pro"),
    "D14_multi_category": ("Expanded to other categories (positive)", True,
        "Uses UC for several services, discovered another category"),
    "D15_planned_maintenance": ("Planned / routine maintenance mindset", True,
        "Seasonal or scheduled: AC before summer, pest every 3 months, Diwali clean"),
}

CATEGORIES = {
    "cleaning": ["clean", "deep clean", "sofa", "bathroom", "kitchen clean", "carpet", "cleaning"],
    "ac_appliance": [" ac ", "ac service", "air condition", "fridge", "refrigerator", "washing machine",
                      "geyser", "microwave", "chimney", "ro ", "water purifier", "appliance", "gas refill"],
    "plumb_elec_carp": ["plumb", "electrician", "carpenter", "tap", "leak", "wiring", "fan install",
                        "switch", "drill", "door", "furniture"],
    "pest": ["pest", "cockroach", "termite", "bed bug", "bedbug", "mosquito"],
    "salon_women": ["salon", "waxing", "facial", "threading", "pedicure", "manicure", "parlour",
                    "parlor", "beautician", "makeup", "spa"],
    "salon_men": ["haircut", "hair cut", "beard", "men's salon", "mens salon", "massage"],
    "painting": ["paint", "waterproof"],
    "instahelp": ["instahelp", "insta help", "maid", "house help", "10 min", "15 min"],
    "native": ["native", "smart lock", "native ro"],
}

CITIES = ["bangalore", "bengaluru", "mumbai", "delhi", "gurgaon", "gurugram", "noida", "pune",
          "hyderabad", "chennai", "kolkata", "ahmedabad", "jaipur", "lucknow", "chandigarh",
          "indore", "kochi", "dubai", "singapore", "thane", "navi mumbai", "ghaziabad"]

# Keyword fallback. Deliberately simple and auditable; its errors are measured
# against the golden set in eval.py, not hidden.
RULES = {
    "D01_no_trigger": ["once a year", "only when needed", "rarely need", "haven't needed", "not needed since",
                       "no need", "occasional", "forgot", "forget"],
    "D02_category_blindspot": ["didn't know", "did not know", "didnt know", "only use for", "only for salon",
                               "only for cleaning", "also provide", "they also do", "never knew"],
    "D03_direct_to_pro": ["his number", "her number", "directly", "contact number", "outside the app",
                          "offline", "without app", "personal number", "call him", "call her", "whatsapp him"],
    "D04_local_network": ["local", "neighbour", "neighbor", "society", "watchman", "building",
                          "whatsapp group", "my maid", "known person", "justdial", "nearby shop"],
    "D05_price": ["expensive", "costly", "overpriced", "over priced", "high price", "price is high",
                  "cheaper", "too much money", "platform fee", "visiting charge", "visit charge", "rate is high",
                  "loot", "mehenga", "mehnga"],
    "D06_pro_variance": ["not skilled", "inexperienced", "unprofessional", "poor quality", "bad service",
                         "not trained", "worst service", "didn't clean", "did not clean", "half done",
                         "not properly", "rookie", "untrained"],
    "D07_availability": ["no professional", "not available", "no slot", "slot not", "cancelled", "canceled",
                         "cancel", "didn't show", "did not show", "no show", "not assigned", "waited",
                         "late", "delay", "unavailable"],
    "D08_upsell_parts": ["spare part", "parts", "extra charge", "extra money", "gas refill", "hidden",
                         "additional charge", "rate card", "upsell", "forced to", "charged extra", "replacement"],
    "D09_after_service_gap": ["again after", "same problem", "within a week", "within days", "warranty",
                              "redo", "re-do", "rework", "refund", "complaint", "not resolved", "stopped working",
                              "came back", "again started"],
    "D10_app_support": ["app is", "bug", "glitch", "payment", "customer care", "customer support", "chatbot",
                        "chat bot", "no option", "can't contact", "cannot contact", "no call", "support team",
                        "help center", "otp", "login"],
    "D11_trust_safety": ["damage", "broke", "broken", "stole", "theft", "unsafe", "misbehav", "rude",
                         "harass", "scratch"],
    "D12_habit_convenience": ["always use", "go-to", "go to app", "hassle free", "hassle-free", "convenient",
                              "on time", "punctual", "reliable", "every time", "never disappoint",
                              "my first choice", "trust urban"],
    "D13_favourite_pro": ["same professional", "same person", "same partner", "same beautician",
                          "same lady", "same guy", "book him again", "book her again", "favourite",
                          "favorite", "request the same"],
    "D14_multi_category": ["all services", "every service", "all my", "multiple services", "many services",
                           "for everything", "variety of services", "different services", "all home"],
    "D15_planned_maintenance": ["every year", "every month", "every 3 months", "every three months",
                                "regular", "before summer", "before diwali", "annual", "periodic",
                                "routine", "monsoon", "subscription"],
}

RETURN_RULES = {
    "repeat": ["many times", "multiple times", "several times", "always use", "regular", "since years",
               "for years", "every time", "2nd time", "second time", "third time", "again and again",
               "loyal", "frequently", "have been using", "been using", "many bookings", "every month"],
    "lapsed": ["never again", "never use", "uninstall", "uninstalling", "deleted the app", "last time",
               "not using", "stopped using", "won't use", "will not use", "never book", "switch to",
               "switched to", "goodbye", "never recommend", "never going to"],
    "first": ["first time", "1st time", "first booking", "first experience", "tried for the first"],
}


def llm_prompt(items):
    """Prompt used by classify.py when ANTHROPIC_API_KEY is set."""
    drivers = "\n".join(f"- {k}: {v[0]} - {v[2]}" for k, v in DRIVERS.items())
    stages = "\n".join(f"- {k}: {v}" for k, v in STAGES.items())
    rets = "\n".join(f"- {k}: {v}" for k, v in RETURN.items())
    cats = ", ".join(CATEGORIES)
    body = "\n".join(f"[{i['id']}] {i['text'][:700]}" for i in items)
    return f"""You label Indian customer feedback about Urban Company (home services) for a
product team studying why customers do or do not book again within 90 days.
Label only what the text says. Do not infer a reason that is not written.

STAGES (pick one):
{stages}
RETURN SIGNAL (pick one):
{rets}
DRIVERS (zero or more; most texts have 0-2):
{drivers}
CATEGORIES (zero or more): {cats}

Also: city (lowercase name if one is mentioned, else ""), and
evidence: the shortest verbatim phrase (max 15 words) that justifies the main driver, else "".

Return ONLY a JSON array, one object per item:
{{"id":..., "stage":..., "return":..., "drivers":[...], "categories":[...], "city":"", "evidence":""}}

ITEMS:
{body}"""
