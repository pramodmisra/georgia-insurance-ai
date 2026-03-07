"""
Tool definitions for the Georgia Insurance AI Agent (Gia)
All tools Claude can call during a conversation
"""
import json
import os
import asyncio
from pathlib import Path
import anthropic
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = Path(__file__).parent.parent / "data"

# Claude client for document/image analysis
_analysis_client = None

def get_analysis_client():
    global _analysis_client
    if _analysis_client is None:
        _analysis_client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    return _analysis_client


def load_json(filename: str) -> dict:
    with open(DATA_DIR / filename) as f:
        return json.load(f)


# ─────────────────────────────────────────────
# Tool schemas (passed to Anthropic API)
# ─────────────────────────────────────────────

TOOL_DEFINITIONS = [
    {
        "name": "check_georgia_minimums",
        "description": "Returns Georgia state minimum insurance requirements and Gia's recommendations for a given coverage type. Use when user asks about legal requirements or minimum coverage.",
        "input_schema": {
            "type": "object",
            "properties": {
                "coverage_type": {
                    "type": "string",
                    "enum": ["auto", "home", "umbrella", "flood"],
                    "description": "The type of insurance coverage"
                }
            },
            "required": ["coverage_type"]
        }
    },
    {
        "name": "calculate_coverage_score",
        "description": "Calculates a coverage health score (0-100) based on the user's current coverage situation. Returns a score, letter grade, identified gaps, and priority recommendations. Use after collecting coverage type, current limits, and life situation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "coverage_types_owned": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of coverages the user currently has, e.g. ['auto', 'home']"
                },
                "has_umbrella": {
                    "type": "boolean",
                    "description": "Whether user has umbrella/personal liability policy"
                },
                "has_flood": {
                    "type": "boolean",
                    "description": "Whether user has flood insurance"
                },
                "auto_liability_limits": {
                    "type": "string",
                    "description": "Current auto liability limits e.g. '25/50/25' or '100/300/100'",
                    "default": "unknown"
                },
                "home_dwelling_coverage": {
                    "type": "number",
                    "description": "Home dwelling coverage amount in dollars. 0 if unknown.",
                    "default": 0
                },
                "home_value_estimate": {
                    "type": "number",
                    "description": "Estimated current home replacement value. 0 if unknown.",
                    "default": 0
                },
                "life_situation": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Life factors e.g. ['homeowner', 'young_driver', 'high_net_worth', 'renter', 'new_baby']"
                },
                "zip_code": {
                    "type": "string",
                    "description": "Georgia ZIP code for flood zone and risk context"
                }
            },
            "required": ["coverage_types_owned", "has_umbrella", "has_flood"]
        }
    },
    {
        "name": "estimate_rate_benchmark",
        "description": "Compares a user's stated premium against Georgia market averages for their coverage type. Helps identify if they're overpaying. Returns comparison data and switching motivation signals.",
        "input_schema": {
            "type": "object",
            "properties": {
                "coverage_type": {
                    "type": "string",
                    "enum": ["auto", "home", "umbrella"]
                },
                "annual_premium": {
                    "type": "number",
                    "description": "User's current annual premium in dollars"
                },
                "zip_code": {
                    "type": "string",
                    "description": "Georgia ZIP code"
                },
                "vehicle_type": {
                    "type": "string",
                    "description": "For auto: sedan, SUV, truck, sports car, etc.",
                    "default": "sedan"
                }
            },
            "required": ["coverage_type", "annual_premium"]
        }
    },
    {
        "name": "explain_coverage_term",
        "description": "Returns a plain-English explanation of any insurance term or concept. Use whenever introducing a technical term.",
        "input_schema": {
            "type": "object",
            "properties": {
                "term": {
                    "type": "string",
                    "description": "The insurance term to explain e.g. 'deductible', 'subrogation', 'replacement cost', 'actual cash value'"
                }
            },
            "required": ["term"]
        }
    },
    {
        "name": "get_discount_opportunities",
        "description": "Returns a list of applicable insurance discounts based on user profile. Helps show users potential savings.",
        "input_schema": {
            "type": "object",
            "properties": {
                "profile": {
                    "type": "object",
                    "description": "User profile factors",
                    "properties": {
                        "coverage_type": {"type": "string"},
                        "has_multiple_policies": {"type": "boolean"},
                        "good_driver": {"type": "boolean"},
                        "home_security": {"type": "boolean"},
                        "new_home": {"type": "boolean"},
                        "good_credit": {"type": "boolean"},
                        "occupation": {"type": "string"},
                        "age_group": {"type": "string", "enum": ["under_25", "25_50", "over_50"]}
                    }
                }
            },
            "required": ["profile"]
        }
    },
    {
        "name": "generate_claims_checklist",
        "description": "Returns a step-by-step claims process checklist specific to Georgia and the type of claim. Use when user asks about filing a claim.",
        "input_schema": {
            "type": "object",
            "properties": {
                "claim_type": {
                    "type": "string",
                    "enum": ["auto_accident", "auto_theft", "home_fire", "home_storm", "home_water", "liability"],
                    "description": "The type of claim"
                },
                "urgency": {
                    "type": "string",
                    "enum": ["emergency", "routine"],
                    "description": "Is this an active emergency or planning/informational?"
                }
            },
            "required": ["claim_type"]
        }
    },
    {
        "name": "capture_lead",
        "description": "Triggers the lead capture form in the frontend UI. Call this ONLY when the user explicitly asks to get a quote, speak with an agent, or take action. Do NOT call for information-only conversations.",
        "input_schema": {
            "type": "object",
            "properties": {
                "trigger_reason": {
                    "type": "string",
                    "description": "Why we're capturing this lead, for agent context e.g. 'Rate shock on auto', 'Coverage gap - no flood', 'Shopping for home bundle'"
                },
                "coverage_interest": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Coverage types user is interested in"
                },
                "urgency": {
                    "type": "string",
                    "enum": ["high", "medium", "low"],
                    "description": "Lead urgency based on conversation"
                },
                "conversation_summary": {
                    "type": "string",
                    "description": "2-3 sentence summary of the conversation for the agent"
                }
            },
            "required": ["trigger_reason", "coverage_interest", "urgency", "conversation_summary"]
        }
    },
    {
        "name": "identify_coverage_gaps",
        "description": "Analyzes a user's life situation and returns specific coverage gaps with severity ratings. Use after learning about their home, auto, family, and asset situation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "life_events": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Recent or current life events: ['bought_home', 'had_baby', 'got_married', 'teen_driver', 'home_renovation', 'retirement', 'started_business', 'high_value_items']"
                },
                "current_coverages": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "What they currently have: ['auto', 'home', 'renters', 'umbrella', 'flood']"
                },
                "zip_code": {
                    "type": "string"
                }
            },
            "required": ["life_events", "current_coverages"]
        }
    },
    {
        "name": "analyze_policy_document",
        "description": "Analyzes an uploaded insurance policy document (PDF). Extracts coverage limits, deductibles, exclusions, and compares against Georgia benchmarks. Use when user has uploaded a policy document and asks about their coverage.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_id": {
                    "type": "string",
                    "description": "The file ID of the uploaded policy document"
                },
                "session_id": {
                    "type": "string",
                    "description": "The user's session ID"
                },
                "coverage_type": {
                    "type": "string",
                    "enum": ["auto", "home", "umbrella", "unknown"],
                    "description": "The type of insurance policy (if known)"
                }
            },
            "required": ["file_id", "session_id"]
        }
    },
    {
        "name": "analyze_damage_image",
        "description": "Analyzes an uploaded damage photo (car accident, home damage, etc.). Identifies visible damage and suggests what may be covered under standard insurance policies. Use when user has uploaded a damage image and asks about coverage or claims.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_id": {
                    "type": "string",
                    "description": "The file ID of the uploaded damage image"
                },
                "session_id": {
                    "type": "string",
                    "description": "The user's session ID"
                },
                "damage_type": {
                    "type": "string",
                    "enum": ["auto", "home", "property", "unknown"],
                    "description": "The type of damage (if known)"
                }
            },
            "required": ["file_id", "session_id"]
        }
    },
    {
        "name": "get_quote_estimate",
        "description": "Provides a rough premium estimate for Georgia insurance based on user profile. This is NOT a binding quote - just a ballpark range to help users understand typical costs. Use when user asks 'how much would insurance cost' or wants a rough idea of pricing.",
        "input_schema": {
            "type": "object",
            "properties": {
                "coverage_type": {
                    "type": "string",
                    "enum": ["auto", "home", "umbrella", "renters"],
                    "description": "Type of insurance to estimate"
                },
                "zip_code": {
                    "type": "string",
                    "description": "Georgia ZIP code (affects rates significantly)"
                },
                "driver_age": {
                    "type": "integer",
                    "description": "Primary driver age (for auto)"
                },
                "driver_record": {
                    "type": "string",
                    "enum": ["clean", "minor_violations", "major_violations", "dui"],
                    "description": "Driving record status"
                },
                "vehicle_type": {
                    "type": "string",
                    "enum": ["sedan", "suv", "truck", "sports_car", "luxury", "electric"],
                    "description": "Type of vehicle (for auto)"
                },
                "vehicle_year": {
                    "type": "integer",
                    "description": "Vehicle model year"
                },
                "home_value": {
                    "type": "number",
                    "description": "Home value/replacement cost (for home insurance)"
                },
                "home_year_built": {
                    "type": "integer",
                    "description": "Year home was built"
                },
                "coverage_level": {
                    "type": "string",
                    "enum": ["minimum", "standard", "enhanced"],
                    "description": "Desired coverage level"
                },
                "has_bundling": {
                    "type": "boolean",
                    "description": "Whether bundling auto+home for discount"
                }
            },
            "required": ["coverage_type", "zip_code"]
        }
    },
    {
        "name": "compare_policy_options",
        "description": "Compares different policy options side-by-side. Use when user is deciding between coverage levels, policy types, or wants to understand trade-offs.",
        "input_schema": {
            "type": "object",
            "properties": {
                "comparison_type": {
                    "type": "string",
                    "enum": ["auto_coverage_levels", "home_policy_types", "liability_limits", "deductible_options"],
                    "description": "What to compare"
                },
                "context": {
                    "type": "object",
                    "description": "Additional context like home value, vehicle type, etc.",
                    "properties": {
                        "home_value": {"type": "number"},
                        "vehicle_value": {"type": "number"},
                        "annual_miles": {"type": "integer"},
                        "risk_tolerance": {"type": "string", "enum": ["low", "medium", "high"]}
                    }
                }
            },
            "required": ["comparison_type"]
        }
    }
]


# ─────────────────────────────────────────────
# Tool execution functions
# ─────────────────────────────────────────────

def check_georgia_minimums(coverage_type: str) -> dict:
    data = load_json("georgia_coverage_rules.json")
    return data.get(coverage_type, {"error": f"No data for {coverage_type}"})


def calculate_coverage_score(
    coverage_types_owned: list,
    has_umbrella: bool,
    has_flood: bool,
    auto_liability_limits: str = "unknown",
    home_dwelling_coverage: float = 0,
    home_value_estimate: float = 0,
    life_situation: list = None,
    zip_code: str = None
) -> dict:
    score = 0
    gaps = []
    strengths = []
    max_score = 100

    # Base coverage scoring
    if "auto" in coverage_types_owned:
        # Check auto limits
        if auto_liability_limits == "unknown":
            score += 15
            gaps.append({"gap": "Unknown auto limits", "severity": "medium", "action": "Verify your current liability limits — many people are on state minimums without knowing it"})
        elif auto_liability_limits == "25/50/25":
            score += 10
            gaps.append({"gap": "Auto at state minimums only", "severity": "high", "action": "Consider upgrading to 100/300/100 — the cost difference is ~$10-20/month but the protection is dramatically better"})
        else:
            score += 20
            strengths.append("Auto liability above state minimums")
    else:
        gaps.append({"gap": "No auto insurance detected", "severity": "critical", "action": "Auto insurance is legally required in Georgia"})

    if "home" in coverage_types_owned or "renters" in coverage_types_owned:
        score += 20
        if home_dwelling_coverage > 0 and home_value_estimate > 0:
            ratio = home_dwelling_coverage / home_value_estimate
            if ratio < 0.8:
                gaps.append({"gap": "Possible underinsurance on dwelling", "severity": "high", "action": f"Your coverage may be ~{int((1-ratio)*100)}% below current replacement cost due to inflation"})
            else:
                strengths.append("Dwelling coverage appears adequate")
        else:
            gaps.append({"gap": "Dwelling coverage level unknown", "severity": "medium", "action": "Verify your dwelling limit reflects current rebuild costs — inflation has increased these significantly"})
    else:
        gaps.append({"gap": "No property insurance", "severity": "critical", "action": "Renters or homeowners insurance is strongly recommended"})

    if has_umbrella:
        score += 20
        strengths.append("✅ Personal umbrella coverage in place")
    else:
        gaps.append({"gap": "No umbrella/excess liability", "severity": "high" if (life_situation and "homeowner" in life_situation) else "medium",
                     "action": "A $1M personal umbrella typically costs $15-25/month in Georgia and covers catastrophic liability events"})

    if has_flood:
        score += 15
        strengths.append("✅ Flood coverage in place")
    else:
        gaps.append({"gap": "No flood insurance", "severity": "medium", "action": "Standard homeowners does NOT cover flooding. Even moderate-risk zones can flood — especially with Georgia's severe storm seasons"})

    # Life situation modifiers
    if life_situation:
        if "teen_driver" in life_situation:
            gaps.append({"gap": "Teen driver — verify liability limits", "severity": "high", "action": "Teen drivers significantly increase accident risk. Make sure you have at least 100/300/100 liability"})
        if "home_renovation" in life_situation:
            gaps.append({"gap": "Recent renovation — dwelling value may be outdated", "severity": "medium", "action": "Report home improvements to your carrier to avoid being underinsured"})
        if "high_value_items" in life_situation:
            gaps.append({"gap": "High-value personal property may need scheduled endorsements", "severity": "medium", "action": "Jewelry, art, electronics over standard limits need separate floaters/endorsements"})

    # Grade
    if score >= 85: grade = "A"
    elif score >= 70: grade = "B"
    elif score >= 55: grade = "C"
    elif score >= 40: grade = "D"
    else: grade = "F"

    return {
        "score": min(score, 100),
        "grade": grade,
        "max_score": max_score,
        "strengths": strengths,
        "gaps": gaps,
        "critical_gaps": [g for g in gaps if g["severity"] in ["critical", "high"]],
        "summary": f"Coverage score: {score}/100 ({grade}). {len([g for g in gaps if g['severity'] in ['critical','high']])} high-priority gaps identified."
    }


def estimate_rate_benchmark(
    coverage_type: str,
    annual_premium: float,
    zip_code: str = None,
    vehicle_type: str = "sedan"
) -> dict:
    # Georgia market averages (approximate 2024-2025 data)
    benchmarks = {
        "auto": {
            "sedan": {"low": 1200, "avg": 2100, "high": 3200},
            "SUV": {"low": 1400, "avg": 2400, "high": 3600},
            "truck": {"low": 1300, "avg": 2200, "high": 3400},
            "sports car": {"low": 2000, "avg": 3500, "high": 5000},
        },
        "home": {"low": 1500, "avg": 2800, "high": 5000},
        "umbrella": {"low": 150, "avg": 250, "high": 400}
    }

    if coverage_type == "auto":
        bench = benchmarks["auto"].get(vehicle_type, benchmarks["auto"]["sedan"])
    else:
        bench = benchmarks.get(coverage_type, {"low": 0, "avg": 0, "high": 0})

    position = "average"
    if annual_premium < bench["low"]: position = "below_market"
    elif annual_premium < bench["avg"] * 0.85: position = "competitive"
    elif annual_premium < bench["avg"] * 1.15: position = "average"
    elif annual_premium < bench["high"]: position = "above_average"
    else: position = "significantly_above"

    overpay_estimate = max(0, annual_premium - bench["avg"])

    return {
        "coverage_type": coverage_type,
        "your_annual_premium": annual_premium,
        "georgia_avg": bench["avg"],
        "georgia_range": f"${bench['low']:,} – ${bench['high']:,}",
        "your_position": position,
        "potential_savings": overpay_estimate if overpay_estimate > 100 else None,
        "recommendation": "Worth shopping if you haven't in 2+ years" if position in ["above_average", "significantly_above"] else "Your rate appears competitive",
        "note": "These are Georgia market averages. Your exact rate depends on driving record, credit, home characteristics, and carrier."
    }


def explain_coverage_term(term: str) -> dict:
    explanations = {
        "deductible": "The amount YOU pay out of pocket before your insurance kicks in. A $1,000 deductible means you cover the first $1,000 of a claim — your insurer covers the rest. Higher deductible = lower premium.",
        "liability": "Covers damage or injury you cause TO OTHER PEOPLE or their property. This is the coverage that protects your assets if you're sued.",
        "collision": "Covers damage to YOUR car from a collision, regardless of who's at fault.",
        "comprehensive": "Covers damage to YOUR car from non-collision events: theft, fire, hail, flood, animal strikes.",
        "replacement cost": "Pays to replace your stuff with new items of similar quality. Better than actual cash value because it doesn't factor in depreciation.",
        "actual cash value": "Pays the depreciated value of your item — what it was worth at time of loss, not what it costs to replace. Usually means you get less than you expect.",
        "umbrella": "An extra layer of liability coverage that sits on top of your auto and home policies. Kicks in when your primary liability limit is exhausted. Typically sold in $1M increments.",
        "uninsured motorist": "Protects YOU if you're hit by a driver with no insurance. About 13% of Georgia drivers are uninsured — this matters.",
        "subrogation": "When your insurer pays your claim and then pursues the at-fault party for reimbursement. You generally don't need to worry about this — your insurer handles it.",
        "endorsement": "An add-on or modification to your standard policy. Like adding scheduled jewelry coverage to your homeowners.",
        "floater": "A type of endorsement that covers specific high-value personal items (jewelry, art, musical instruments) separately.",
        "sr-22": "Not insurance — it's a certificate your insurer files with the state proving you have minimum required coverage. Required in Georgia after DUI or serious violations.",
        "pip": "Personal Injury Protection — covers medical expenses for you and your passengers regardless of fault. Not required in Georgia but available.",
    }
    term_lower = term.lower()
    explanation = explanations.get(term_lower, f"'{term}' is an insurance term. In plain English: it relates to the conditions or limits of your policy coverage. Ask your agent for a specific definition in the context of your policy.")
    return {"term": term, "plain_english": explanation}


def get_discount_opportunities(profile: dict) -> dict:
    discounts = []
    coverage_type = profile.get("coverage_type", "auto")

    if coverage_type in ["auto", "home"]:
        if profile.get("has_multiple_policies"):
            discounts.append({"discount": "Multi-policy bundle", "typical_savings": "5-15%", "how": "Bundle auto + home with same carrier"})
        if profile.get("good_driver"):
            discounts.append({"discount": "Good driver", "typical_savings": "10-26%", "how": "3+ years no accidents or violations"})
        if profile.get("good_credit"):
            discounts.append({"discount": "Credit-based discount", "typical_savings": "5-25%", "how": "Good credit score (Georgia allows this)"})
        if profile.get("age_group") == "over_50":
            discounts.append({"discount": "Mature driver", "typical_savings": "5-10%", "how": "Some carriers offer discounts for drivers 55+"})

    if coverage_type == "home":
        if profile.get("home_security"):
            discounts.append({"discount": "Security system", "typical_savings": "5-20%", "how": "Burglar alarm, smoke detectors, deadbolts"})
        if profile.get("new_home"):
            discounts.append({"discount": "New home", "typical_savings": "10-15%", "how": "Homes built within last 10-15 years"})
        discounts.append({"discount": "Loyalty discount", "typical_savings": "5-10%", "how": "Staying with same carrier 3+ years"})
        discounts.append({"discount": "Higher deductible", "typical_savings": "10-30%", "how": "Increasing deductible from $1K to $2.5K can significantly reduce premium"})

    return {
        "applicable_discounts": discounts,
        "total_potential_savings": f"Up to {sum([int(d['typical_savings'].split('-')[1].replace('%','')) for d in discounts])}% depending on qualifications",
        "action": "Ask your agent to run all applicable discounts — many carriers don't automatically apply every discount"
    }


def generate_claims_checklist(claim_type: str, urgency: str = "routine") -> dict:
    base_checklist = {
        "auto_accident": {
            "immediate": [
                "1. Check for injuries — call 911 if anyone is hurt",
                "2. Move vehicles out of traffic if safely possible",
                "3. Call police — always get a police report in Georgia",
                "4. Exchange info: name, phone, insurance company, policy number, license plate",
                "5. Take photos: all vehicle damage, scene, road conditions, other driver's license/insurance",
                "6. Do NOT admit fault at the scene"
            ],
            "within_24_hours": [
                "7. Report claim to YOUR insurer even if you weren't at fault",
                "8. Get the police report number",
                "9. Seek medical attention even if you feel OK — document any symptoms",
            ],
            "georgia_specific": [
                "Georgia is a fault state — the at-fault driver's insurance is responsible",
                "You have 2 years to file a personal injury lawsuit in Georgia",
                "If other driver is uninsured, file under your UM coverage",
            ]
        },
        "home_storm": {
            "immediate": [
                "1. Ensure your family's safety first",
                "2. Document ALL damage with photos/video before any cleanup",
                "3. Make temporary repairs to prevent further damage (keep receipts!)",
                "4. Call your insurer to report the claim — most have 24/7 claim lines"
            ],
            "within_48_hours": [
                "5. Get your claim number and adjuster assignment",
                "6. Don't make permanent repairs until adjuster visits",
                "7. Keep all receipts for temporary repairs and additional living expenses",
                "8. Create a detailed inventory of damaged personal property"
            ],
            "georgia_specific": [
                "Georgia has a 1-year 'suit limitation' — you must file suit within 1 year if claim is denied",
                "Wind vs. flood distinction is critical — standard policy covers wind, NOT flood",
                "If adjuster's estimate seems low, you can hire a public adjuster or attorney"
            ]
        },
        "home_fire": {
            "immediate": [
                "1. Get everyone out — do NOT go back in",
                "2. Call 911",
                "3. Document from outside once safe — photos, video",
                "4. Call your insurer immediately — most have 24/7 lines"
            ],
            "within_48_hours": [
                "5. Secure your property (board-up service — insurer often arranges this)",
                "6. Keep ALL receipts for alternative living arrangements (hotel, food)",
                "7. Do not re-enter without fire marshal clearance",
                "8. Start documenting lost personal property from memory — photos from social media, receipts"
            ],
            "georgia_specific": [
                "Additional Living Expenses (ALE) coverage pays for hotel/food while home is uninhabitable",
                "Contents claim: create detailed inventory — insurers may use Xactimate pricing",
                "Consider hiring a public adjuster for large fire claims — they work on contingency"
            ]
        }
    }

    checklist = base_checklist.get(claim_type, {
        "immediate": ["Document everything with photos", "Call your insurer", "Get a claim number"],
        "georgia_specific": ["Keep all records and receipts"]
    })

    return {
        "claim_type": claim_type,
        "urgency": urgency,
        "checklist": checklist,
        "insurer_hotline_tip": "Your carrier's 24/7 claims number is on the back of your insurance ID card",
        "georgia_doi": "If your claim is handled unfairly, file a complaint with the Georgia Office of Insurance and Safety Fire Commissioner: 800-656-2298"
    }


def capture_lead(
    trigger_reason: str,
    coverage_interest: list,
    urgency: str,
    conversation_summary: str
) -> dict:
    """Signal to the frontend to show the lead capture modal"""
    return {
        "action": "show_lead_capture_modal",
        "trigger_reason": trigger_reason,
        "coverage_interest": coverage_interest,
        "urgency": urgency,
        "conversation_summary": conversation_summary,
        "message": "Great — let me connect you with one of our licensed Georgia agents who can get you accurate quotes and check for all applicable discounts."
    }


def identify_coverage_gaps(
    life_events: list,
    current_coverages: list,
    zip_code: str = None
) -> dict:
    gaps = []
    
    event_gap_map = {
        "bought_home": {
            "check": "flood" not in current_coverages,
            "gap": "No flood insurance on new home",
            "severity": "high",
            "action": "Georgia flooding has increased — get a flood zone determination for your new address"
        },
        "had_baby": {
            "check": "umbrella" not in current_coverages,
            "gap": "No personal umbrella — new parents have increased liability exposure",
            "severity": "medium",
            "action": "Playdates, childcare-related incidents can create liability. A $1M umbrella is ~$20/month"
        },
        "teen_driver": {
            "check": True,  # Always flag
            "gap": "Teen driver added to auto — verify liability limits",
            "severity": "high",
            "action": "Teen drivers are the highest-risk demographic. Ensure at least 100/300/100 liability and consider adding UM coverage"
        },
        "home_renovation": {
            "check": True,
            "gap": "Home renovation may have increased replacement cost",
            "severity": "medium",
            "action": "Notify your insurer of improvements. Kitchen/bath remodels, additions can create coverage gaps"
        },
        "high_value_items": {
            "check": True,
            "gap": "High-value items may exceed standard policy limits",
            "severity": "medium",
            "action": "Jewelry over $1,500-$2,500, art, collections need scheduled endorsements or a floater"
        },
        "started_business": {
            "check": True,
            "gap": "Home-based business activity typically EXCLUDED from homeowners",
            "severity": "high",
            "action": "If you run any business from home — even part-time — you likely need a home business endorsement or separate BOP"
        },
        "retirement": {
            "check": "umbrella" not in current_coverages,
            "gap": "Retirement assets need umbrella protection",
            "severity": "high",
            "action": "Retirement savings are a prime target in liability lawsuits. An umbrella policy protects these assets for ~$20/month"
        }
    }

    for event in life_events:
        if event in event_gap_map:
            gap_info = event_gap_map[event]
            if gap_info["check"]:
                gaps.append({
                    "life_event": event,
                    "gap": gap_info["gap"],
                    "severity": gap_info["severity"],
                    "action": gap_info["action"]
                })

    return {
        "life_events_analyzed": life_events,
        "gaps_found": len(gaps),
        "gaps": sorted(gaps, key=lambda x: {"high": 0, "medium": 1, "low": 2}[x["severity"]]),
        "next_step": "Review these gaps with a licensed agent who can run quotes for the missing coverages"
    }


def analyze_policy_document(
    file_id: str,
    session_id: str,
    coverage_type: str = "unknown"
) -> dict:
    """
    Analyze an uploaded insurance policy document using Claude
    """
    try:
        # Import here to avoid circular dependency
        from services.document_service import get_document, extract_pdf_text

        # Get document - run async in sync context
        loop = asyncio.new_event_loop()
        doc = loop.run_until_complete(get_document(session_id, file_id))
        loop.close()

        if not doc:
            return {
                "error": "Document not found",
                "file_id": file_id,
                "action": "Please upload the policy document first"
            }

        # Extract text from PDF
        file_bytes = doc.get("content")
        if not file_bytes:
            return {"error": "Could not read document content"}

        policy_text = extract_pdf_text(file_bytes)

        if not policy_text or len(policy_text) < 100:
            return {
                "error": "Could not extract readable text from PDF",
                "suggestion": "The PDF may be scanned/image-based. Try uploading a text-based PDF or individual page images."
            }

        # Use Claude to analyze the policy
        client = get_analysis_client()

        analysis_prompt = f"""Analyze this insurance policy document and extract key coverage information.
Focus on Georgia-specific requirements and benchmarks.

Coverage type hint: {coverage_type}

Policy Document Text:
{policy_text[:15000]}  # Truncate to avoid token limits

Please extract and analyze:
1. Policy Type (auto, home, umbrella, etc.)
2. Coverage Limits (liability, property damage, etc.)
3. Deductibles
4. Key Exclusions
5. Named Insureds
6. Policy Period
7. Premium (if visible)

Then compare to Georgia benchmarks:
- For auto: GA minimum is 25/50/25. Recommend 100/300/100.
- For home: Should cover full replacement cost. Check for flood exclusion.
- For umbrella: $1M minimum recommended for homeowners.

Identify any coverage gaps or concerns."""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1500,
            messages=[{"role": "user", "content": analysis_prompt}]
        )

        analysis_text = response.content[0].text

        return {
            "file_id": file_id,
            "coverage_type_detected": coverage_type,
            "analysis": analysis_text,
            "disclaimer": "This is an automated analysis and may not capture all policy details. A licensed agent should review for accuracy.",
            "next_step": "Would you like me to highlight any specific concerns or connect you with an agent to review this policy?"
        }

    except Exception as e:
        return {
            "error": f"Analysis failed: {str(e)}",
            "file_id": file_id
        }


def analyze_damage_image(
    file_id: str,
    session_id: str,
    damage_type: str = "unknown"
) -> dict:
    """
    Analyze an uploaded damage photo using Claude Vision API
    """
    try:
        # Import here to avoid circular dependency
        from services.document_service import get_document, prepare_image_for_vision

        # Get document
        loop = asyncio.new_event_loop()
        doc = loop.run_until_complete(get_document(session_id, file_id))
        loop.close()

        if not doc:
            return {
                "error": "Image not found",
                "file_id": file_id,
                "action": "Please upload the damage photo first"
            }

        file_bytes = doc.get("content")
        content_type = doc.get("file_type", "image/jpeg")

        # Map file_type to actual mime type
        if content_type == "image":
            # Detect from file or default to jpeg
            content_type = "image/jpeg"

        if not file_bytes:
            return {"error": "Could not read image content"}

        # Prepare image for Vision API
        image_data = prepare_image_for_vision(file_bytes, content_type)

        # Use Claude Vision to analyze damage
        client = get_analysis_client()

        damage_context = {
            "auto": "vehicle/car damage from an accident or incident",
            "home": "property/home damage (roof, siding, interior, etc.)",
            "property": "personal property damage",
            "unknown": "damage that needs assessment"
        }.get(damage_type, "damage")

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1200,
            messages=[{
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": image_data
                    },
                    {
                        "type": "text",
                        "text": f"""Analyze this image showing {damage_context}.

Please provide:
1. **Damage Assessment**: Describe the visible damage in detail
2. **Severity Estimate**: Minor / Moderate / Significant / Severe
3. **Likely Cause**: What probably caused this damage (if determinable)
4. **Coverage Considerations**: What types of insurance coverage typically apply to this damage

For Georgia-specific context:
- Auto damage: Collision vs Comprehensive coverage distinction
- Home damage: Standard homeowners vs flood (flood is NOT covered by standard policies)
- Storm damage: Wind is covered, but flooding requires separate flood insurance

Be specific about what you observe, but note any limitations in what can be determined from the photo."""
                    }
                ]
            }]
        )

        analysis_text = response.content[0].text

        return {
            "file_id": file_id,
            "damage_type": damage_type,
            "analysis": analysis_text,
            "disclaimer": "This visual assessment is for informational purposes only. Actual coverage depends on your specific policy terms. File a formal claim with your insurer for official determination.",
            "next_steps": [
                "Document all damage with additional photos if possible",
                "Contact your insurance company to report the claim",
                "Get repair estimates from licensed contractors/shops",
                "A licensed agent can help you understand your coverage"
            ]
        }

    except Exception as e:
        return {
            "error": f"Image analysis failed: {str(e)}",
            "file_id": file_id
        }


def get_quote_estimate(
    coverage_type: str,
    zip_code: str,
    driver_age: int = None,
    driver_record: str = "clean",
    vehicle_type: str = "sedan",
    vehicle_year: int = None,
    home_value: float = None,
    home_year_built: int = None,
    coverage_level: str = "standard",
    has_bundling: bool = False
) -> dict:
    """
    Provide rough premium estimates for Georgia insurance.
    These are market-based estimates, NOT binding quotes.
    """
    import datetime
    current_year = datetime.datetime.now().year

    # Georgia region-based rate factors (Metro Atlanta higher, rural lower)
    metro_atlanta_zips = ["303", "304", "305", "306", "311", "312"]
    coastal_zips = ["313", "314", "315"]

    zip_prefix = zip_code[:3] if zip_code else "300"

    if zip_prefix in metro_atlanta_zips:
        region_factor = 1.15  # Metro Atlanta premium
        region_name = "Metro Atlanta"
    elif zip_prefix in coastal_zips:
        region_factor = 1.20  # Coastal - hurricane risk
        region_name = "Coastal Georgia"
    else:
        region_factor = 0.95  # Rural Georgia discount
        region_name = "Georgia (non-metro)"

    estimates = {}

    if coverage_type == "auto":
        # Base rates by coverage level (annual)
        base_rates = {
            "minimum": {"low": 800, "mid": 1200, "high": 1600},    # 25/50/25 only
            "standard": {"low": 1400, "mid": 2100, "high": 2800},  # 100/300/100 + comp/coll
            "enhanced": {"low": 1800, "mid": 2600, "high": 3400}   # Higher limits + extras
        }

        base = base_rates.get(coverage_level, base_rates["standard"])

        # Age factor
        age_factor = 1.0
        if driver_age:
            if driver_age < 25:
                age_factor = 1.6
            elif driver_age < 30:
                age_factor = 1.2
            elif driver_age > 65:
                age_factor = 1.1

        # Driving record factor
        record_factors = {
            "clean": 1.0,
            "minor_violations": 1.25,
            "major_violations": 1.6,
            "dui": 2.5  # SR-22 territory
        }
        record_factor = record_factors.get(driver_record, 1.0)

        # Vehicle factor
        vehicle_factors = {
            "sedan": 1.0,
            "suv": 1.1,
            "truck": 1.05,
            "sports_car": 1.4,
            "luxury": 1.35,
            "electric": 1.15
        }
        vehicle_factor = vehicle_factors.get(vehicle_type, 1.0)

        # Vehicle age factor
        if vehicle_year:
            vehicle_age = current_year - vehicle_year
            if vehicle_age <= 2:
                vehicle_factor *= 1.1  # New car = higher comp/coll
            elif vehicle_age > 10:
                vehicle_factor *= 0.9  # Old car = lower value

        # Calculate range
        total_factor = region_factor * age_factor * record_factor * vehicle_factor
        if has_bundling:
            total_factor *= 0.9  # 10% bundle discount

        low = int(base["low"] * total_factor)
        mid = int(base["mid"] * total_factor)
        high = int(base["high"] * total_factor)

        estimates = {
            "coverage_type": "Auto Insurance",
            "coverage_level": coverage_level,
            "annual_estimate_range": f"${low:,} - ${high:,}",
            "monthly_estimate_range": f"${low//12:,} - ${high//12:,}",
            "midpoint_annual": f"${mid:,}",
            "midpoint_monthly": f"${mid//12:,}",
            "region": region_name,
            "factors_applied": {
                "region": f"{region_factor:.0%}",
                "age": f"{age_factor:.0%}" if driver_age else "N/A",
                "driving_record": driver_record,
                "vehicle": vehicle_type,
                "bundling": "10% discount" if has_bundling else "No bundle"
            },
            "coverage_includes": {
                "minimum": "Liability only (25/50/25) - GA state minimum",
                "standard": "100/300/100 liability + Comprehensive + Collision",
                "enhanced": "250/500/100 + Comp/Coll + UM/UIM + Rental + Roadside"
            }[coverage_level]
        }

        if driver_record == "dui":
            estimates["sr22_note"] = "DUI history requires SR-22 filing. Expect rates 2-3x standard. SR-22 required for 3 years in Georgia."

    elif coverage_type == "home":
        # Base rates per $1000 of coverage
        if not home_value:
            home_value = 300000  # Default estimate

        base_per_thousand = {
            "minimum": 2.5,   # Basic HO-3
            "standard": 3.5,  # HO-3 with good limits
            "enhanced": 4.5   # HO-5 or high limits
        }

        base_rate = base_per_thousand.get(coverage_level, 3.5)

        # Age of home factor
        home_age_factor = 1.0
        if home_year_built:
            home_age = current_year - home_year_built
            if home_age > 50:
                home_age_factor = 1.3
            elif home_age > 30:
                home_age_factor = 1.15
            elif home_age < 10:
                home_age_factor = 0.9

        # Calculate
        annual_base = (home_value / 1000) * base_rate
        total_factor = region_factor * home_age_factor
        if has_bundling:
            total_factor *= 0.85  # 15% bundle discount on home

        low = int(annual_base * total_factor * 0.8)
        mid = int(annual_base * total_factor)
        high = int(annual_base * total_factor * 1.2)

        estimates = {
            "coverage_type": "Homeowners Insurance",
            "coverage_level": coverage_level,
            "dwelling_coverage": f"${home_value:,}",
            "annual_estimate_range": f"${low:,} - ${high:,}",
            "monthly_estimate_range": f"${low//12:,} - ${high//12:,}",
            "midpoint_annual": f"${mid:,}",
            "midpoint_monthly": f"${mid//12:,}",
            "region": region_name,
            "factors_applied": {
                "region": f"{region_factor:.0%}",
                "home_age": f"{home_age_factor:.0%}" if home_year_built else "N/A",
                "bundling": "15% discount" if has_bundling else "No bundle"
            },
            "flood_warning": "Standard homeowners does NOT include flood coverage. Flood insurance is separate ($400-$2000/year depending on zone).",
            "policy_types": {
                "minimum": "HO-3 (named perils on contents)",
                "standard": "HO-3 with replacement cost on contents",
                "enhanced": "HO-5 (open perils on contents) + higher liability"
            }[coverage_level]
        }

    elif coverage_type == "umbrella":
        # Umbrella is relatively straightforward
        estimates = {
            "coverage_type": "Personal Umbrella",
            "coverage_options": {
                "$1M": {"annual": "$150 - $300", "monthly": "$12 - $25"},
                "$2M": {"annual": "$225 - $400", "monthly": "$19 - $33"},
                "$3M": {"annual": "$275 - $475", "monthly": "$23 - $40"},
                "$5M": {"annual": "$350 - $600", "monthly": "$29 - $50"}
            },
            "recommendation": "$1M minimum recommended for any homeowner. Georgia courts award large verdicts.",
            "requirements": "Most carriers require underlying auto liability of at least 250/500 and home liability of $300K+",
            "what_it_covers": "Liability above your auto/home limits: auto accidents, injuries on your property, lawsuits, libel/slander"
        }

    elif coverage_type == "renters":
        estimates = {
            "coverage_type": "Renters Insurance",
            "annual_estimate_range": "$150 - $350",
            "monthly_estimate_range": "$12 - $30",
            "typical_coverage": "$30K personal property + $100K liability",
            "note": "Renters insurance is inexpensive but highly valuable. Covers your belongings + liability if someone is injured in your apartment."
        }

    estimates["disclaimer"] = "This is a rough estimate based on Georgia market averages, NOT a binding quote. Actual premiums depend on your complete profile, credit history, claims history, and carrier. A licensed agent can provide accurate quotes."
    estimates["next_step"] = "Would you like me to connect you with a licensed Georgia agent for an actual quote?"

    return estimates


def compare_policy_options(
    comparison_type: str,
    context: dict = None
) -> dict:
    """
    Compare different policy options side-by-side
    """
    context = context or {}

    if comparison_type == "auto_coverage_levels":
        return {
            "comparison": "Auto Coverage Levels",
            "options": [
                {
                    "level": "Minimum (25/50/25)",
                    "monthly_cost": "$70 - $130",
                    "liability_bi": "$25K per person / $50K per accident",
                    "liability_pd": "$25K property damage",
                    "collision": "Not included",
                    "comprehensive": "Not included",
                    "um_uim": "Not included",
                    "best_for": "Older vehicles with low value, very tight budget",
                    "risk": "HIGH - You're personally liable for anything above these limits. A serious accident can cost $100K+."
                },
                {
                    "level": "Standard (100/300/100)",
                    "monthly_cost": "$120 - $230",
                    "liability_bi": "$100K per person / $300K per accident",
                    "liability_pd": "$100K property damage",
                    "collision": "Included ($500 deductible typical)",
                    "comprehensive": "Included ($500 deductible typical)",
                    "um_uim": "Recommended add-on (~$10-20/mo)",
                    "best_for": "Most drivers - good protection without premium cost",
                    "risk": "MODERATE - Good coverage for most scenarios"
                },
                {
                    "level": "Enhanced (250/500/250)",
                    "monthly_cost": "$160 - $300",
                    "liability_bi": "$250K per person / $500K per accident",
                    "liability_pd": "$250K property damage",
                    "collision": "Included ($250-500 deductible)",
                    "comprehensive": "Included ($250-500 deductible)",
                    "um_uim": "Included (matching limits)",
                    "extras": "Rental reimbursement, roadside assistance",
                    "best_for": "Homeowners, higher net worth, teen drivers in household",
                    "risk": "LOW - Strong protection, pairs well with umbrella"
                }
            ],
            "georgia_note": "Georgia has ~13% uninsured drivers. UM/UIM coverage is strongly recommended.",
            "recommendation": "Most Georgia drivers should have at least 100/300/100. The cost difference from minimum to standard is often only $30-50/month, but the protection increase is dramatic."
        }

    elif comparison_type == "home_policy_types":
        return {
            "comparison": "Homeowners Policy Types",
            "options": [
                {
                    "type": "HO-3 (Special Form)",
                    "dwelling_coverage": "Open perils (everything except exclusions)",
                    "contents_coverage": "Named perils only (16 specific causes)",
                    "cost": "Standard - baseline pricing",
                    "best_for": "Most homeowners - industry standard",
                    "watch_out": "Contents only covered for listed perils. Water damage exclusions."
                },
                {
                    "type": "HO-5 (Comprehensive)",
                    "dwelling_coverage": "Open perils",
                    "contents_coverage": "Open perils (everything except exclusions)",
                    "cost": "10-15% more than HO-3",
                    "best_for": "Higher-value homes, valuable personal property",
                    "watch_out": "Still excludes flood, earthquake, wear & tear"
                },
                {
                    "type": "HO-8 (Older Home)",
                    "dwelling_coverage": "Actual cash value or functional replacement",
                    "contents_coverage": "Named perils",
                    "cost": "Often required for homes 40+ years old",
                    "best_for": "Historic homes where replacement cost exceeds market value",
                    "watch_out": "Lower payouts - depreciation applies"
                }
            ],
            "georgia_specifics": {
                "flood": "NOT covered by any HO policy. Requires separate NFIP or private flood policy.",
                "hurricane_deductible": "Many policies have separate wind/hail deductible (1-5% of dwelling coverage)",
                "sinkhole": "Rare in GA but coverage available if needed"
            }
        }

    elif comparison_type == "liability_limits":
        vehicle_value = context.get("vehicle_value", 30000)
        home_value = context.get("home_value", 300000)

        return {
            "comparison": "Liability Limit Options",
            "why_it_matters": "Liability coverage protects your assets if you're sued. Georgia courts are known for large verdicts.",
            "options": [
                {
                    "limit": "State Minimum (25/50/25)",
                    "protection": "Up to $50K for injuries, $25K for property",
                    "monthly_add": "Baseline",
                    "verdict_coverage": "Would NOT cover a serious injury verdict (avg GA auto injury: $75K+)",
                    "recommendation": "Not recommended except for very low asset situations"
                },
                {
                    "limit": "100/300/100",
                    "protection": "Up to $300K for injuries, $100K for property",
                    "monthly_add": "+$15-30 vs minimum",
                    "verdict_coverage": "Covers most typical accidents",
                    "recommendation": "Minimum recommended for most drivers"
                },
                {
                    "limit": "250/500/250",
                    "protection": "Up to $500K for injuries, $250K for property",
                    "monthly_add": "+$25-45 vs minimum",
                    "verdict_coverage": "Strong coverage, good umbrella foundation",
                    "recommendation": "Recommended for homeowners"
                },
                {
                    "limit": "500/500 or 1M CSL",
                    "protection": "$500K-$1M combined",
                    "monthly_add": "+$40-70 vs minimum",
                    "verdict_coverage": "Excellent - handles most scenarios",
                    "recommendation": "Best for high net worth, or pair with umbrella"
                }
            ],
            "umbrella_note": "For assets over $500K, consider adding a $1M umbrella policy (~$20/month) instead of maxing out auto limits."
        }

    elif comparison_type == "deductible_options":
        return {
            "comparison": "Deductible Trade-offs",
            "principle": "Higher deductible = Lower premium, but more out-of-pocket when you claim",
            "auto_options": [
                {"deductible": "$250", "premium_impact": "Highest premium", "best_for": "Frequent claims history, low emergency fund"},
                {"deductible": "$500", "premium_impact": "Standard - most common", "best_for": "Most drivers"},
                {"deductible": "$1,000", "premium_impact": "10-15% savings", "best_for": "Good emergency fund, clean record"},
                {"deductible": "$2,500", "premium_impact": "20-25% savings", "best_for": "Older vehicles, high savings"}
            ],
            "home_options": [
                {"deductible": "$1,000", "premium_impact": "Standard", "best_for": "Most homeowners"},
                {"deductible": "$2,500", "premium_impact": "15-20% savings", "best_for": "Strong emergency fund"},
                {"deductible": "$5,000", "premium_impact": "25-30% savings", "best_for": "High net worth, self-insure small claims"},
                {"deductible": "1-2% of dwelling", "premium_impact": "Varies", "note": "Common for wind/hail in coastal areas"}
            ],
            "rule_of_thumb": "Only raise your deductible if you could comfortably pay it in an emergency. The premium savings should pay for the higher deductible within 3-4 years."
        }

    return {"error": f"Unknown comparison type: {comparison_type}"}


# ─────────────────────────────────────────────
# Tool dispatcher
# ─────────────────────────────────────────────

def execute_tool(tool_name: str, tool_input: dict) -> dict:
    """Execute a tool by name and return results"""
    tool_map = {
        "check_georgia_minimums": lambda: check_georgia_minimums(**tool_input),
        "calculate_coverage_score": lambda: calculate_coverage_score(**tool_input),
        "estimate_rate_benchmark": lambda: estimate_rate_benchmark(**tool_input),
        "explain_coverage_term": lambda: explain_coverage_term(**tool_input),
        "get_discount_opportunities": lambda: get_discount_opportunities(**tool_input),
        "generate_claims_checklist": lambda: generate_claims_checklist(**tool_input),
        "capture_lead": lambda: capture_lead(**tool_input),
        "identify_coverage_gaps": lambda: identify_coverage_gaps(**tool_input),
        "analyze_policy_document": lambda: analyze_policy_document(**tool_input),
        "analyze_damage_image": lambda: analyze_damage_image(**tool_input),
        "get_quote_estimate": lambda: get_quote_estimate(**tool_input),
        "compare_policy_options": lambda: compare_policy_options(**tool_input),
    }
    
    if tool_name not in tool_map:
        return {"error": f"Unknown tool: {tool_name}"}
    
    try:
        return tool_map[tool_name]()
    except Exception as e:
        return {"error": str(e), "tool": tool_name}
