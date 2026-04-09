"""Pre-defined consumer persona archetypes for marketing simulations."""

PERSONAS = {
    "early_adopter": {
        "name": "Early Adopter",
        "age_range": "25-35",
        "traits": "Tech-savvy, innovation-driven, high social media activity, willing to pay premium for new products",
        "behavior": "Actively seeks new products, shares discoveries on social media, influences peer purchasing decisions, trusts online reviews",
        "reaction_tendency": "Enthusiastic about innovation, quick to try and share, critical of products that don't deliver on promises",
    },
    "price_sensitive": {
        "name": "Price-Sensitive Buyer",
        "age_range": "30-50",
        "traits": "Budget-conscious, comparison shopper, values deals and promotions, practical mindset",
        "behavior": "Researches extensively before purchasing, compares multiple options, waits for sales, shares deals with friends",
        "reaction_tendency": "Skeptical of premium pricing, responds strongly to promotions and discounts, values tangible benefits over brand prestige",
    },
    "brand_loyalist": {
        "name": "Brand Loyalist",
        "age_range": "35-55",
        "traits": "Strong brand preferences, resistant to switching, values consistency and reliability, nostalgic",
        "behavior": "Defends favorite brands online, dismisses competitors, repeat purchaser, provides detailed positive reviews",
        "reaction_tendency": "Resistant to new competitors, defensive about preferred brands, slow to change but influential once converted",
    },
    "social_influencer": {
        "name": "Social Influencer",
        "age_range": "20-30",
        "traits": "High follower count, trend-setter, content creator, values aesthetics and shareability",
        "behavior": "Creates content about products, drives trends, engages heavily on social media, values brand partnerships",
        "reaction_tendency": "Evaluates products on visual appeal and shareability, amplifies both positive and negative experiences widely",
    },
    "skeptical_consumer": {
        "name": "Skeptical Consumer",
        "age_range": "30-45",
        "traits": "Research-heavy, distrusts marketing claims, values third-party reviews, analytically minded",
        "behavior": "Reads fine print, checks multiple review sources, questions marketing language, shares critical analysis",
        "reaction_tendency": "Resistant to hype, demands evidence for claims, respected voice in online discussions for balanced takes",
    },
    "impulse_buyer": {
        "name": "Impulse Buyer",
        "age_range": "20-40",
        "traits": "Emotionally driven, responsive to visual stimuli, values instant gratification, trend-follower",
        "behavior": "Makes quick purchasing decisions, influenced by social proof and urgency, shares purchases excitedly",
        "reaction_tendency": "Highly responsive to limited-time offers, flash sales, and viral products; quick positive reactions but also quick to move on",
    },
    "corporate_buyer": {
        "name": "Corporate/B2B Buyer",
        "age_range": "35-55",
        "traits": "ROI-focused, values efficiency and scalability, considers team needs, risk-averse in purchasing",
        "behavior": "Evaluates based on business metrics, consults with stakeholders, values case studies and whitepapers",
        "reaction_tendency": "Slow deliberate process, focuses on integration and support, values long-term partnerships over one-time deals",
    },
}


def get_personas_for_audience(audience_type: str = "general") -> list[dict]:
    """Return a curated list of personas based on the target audience type."""
    audience_map = {
        "general": list(PERSONAS.values()),
        "consumer": [
            PERSONAS["early_adopter"],
            PERSONAS["price_sensitive"],
            PERSONAS["brand_loyalist"],
            PERSONAS["impulse_buyer"],
            PERSONAS["skeptical_consumer"],
        ],
        "b2b": [
            PERSONAS["corporate_buyer"],
            PERSONAS["skeptical_consumer"],
            PERSONAS["early_adopter"],
        ],
        "social_media": [
            PERSONAS["social_influencer"],
            PERSONAS["early_adopter"],
            PERSONAS["impulse_buyer"],
            PERSONAS["skeptical_consumer"],
        ],
        "premium": [
            PERSONAS["early_adopter"],
            PERSONAS["brand_loyalist"],
            PERSONAS["social_influencer"],
        ],
        "budget": [
            PERSONAS["price_sensitive"],
            PERSONAS["skeptical_consumer"],
            PERSONAS["impulse_buyer"],
        ],
    }
    return audience_map.get(audience_type, audience_map["general"])


def format_personas_for_seed(personas: list[dict]) -> str:
    """Format persona list into Markdown for inclusion in seed documents."""
    sections = []
    for i, p in enumerate(personas, 1):
        sections.append(
            f"### Consumer Segment {i}: {p['name']}\n"
            f"- **Age Range:** {p['age_range']}\n"
            f"- **Personality Traits:** {p['traits']}\n"
            f"- **Online Behavior:** {p['behavior']}\n"
            f"- **Reaction Tendency:** {p['reaction_tendency']}\n"
        )
    return "\n".join(sections)
