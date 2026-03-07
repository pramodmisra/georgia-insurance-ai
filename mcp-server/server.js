#!/usr/bin/env node
/**
 * MCP Server — Georgia Insurance AI
 * Claude.ai Marketplace Connector for Personal Lines Insurance
 *
 * Provides Georgia-specific insurance tools for:
 * - Coverage requirements and recommendations
 * - Quote estimates
 * - Coverage gap analysis
 * - Policy comparisons
 * - Claims guidance
 * - Lead submission
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import fetch from "node-fetch";

const BACKEND_URL = process.env.BACKEND_URL || "http://localhost:8000";

const server = new Server(
  {
    name: "georgia-insurance-advisor",
    version: "1.0.0",
    description: "Georgia Personal Lines Insurance Advisor - Get coverage recommendations, quote estimates, and connect with licensed agents for auto, home, and umbrella insurance in Georgia."
  },
  { capabilities: { tools: {} } }
);

// ─── Tool Definitions ───────────────────────────────────────────────────────
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    // Coverage Requirements
    {
      name: "get_georgia_coverage_requirements",
      description: "Get Georgia state minimum insurance requirements and expert recommendations. Use for auto (25/50/25 minimums), home, umbrella, or flood coverage questions.",
      inputSchema: {
        type: "object",
        properties: {
          coverage_type: {
            type: "string",
            enum: ["auto", "home", "umbrella", "flood"],
            description: "Type of insurance coverage"
          }
        },
        required: ["coverage_type"]
      }
    },

    // Quote Estimates
    {
      name: "get_quote_estimate",
      description: "Get a rough premium estimate for Georgia insurance. NOT a binding quote - provides ballpark pricing based on profile. Use when someone asks 'how much would insurance cost?'",
      inputSchema: {
        type: "object",
        properties: {
          coverage_type: {
            type: "string",
            enum: ["auto", "home", "umbrella", "renters"],
            description: "Type of insurance"
          },
          zip_code: {
            type: "string",
            description: "Georgia ZIP code (required - affects rates)"
          },
          driver_age: {
            type: "integer",
            description: "Primary driver age (for auto)"
          },
          driver_record: {
            type: "string",
            enum: ["clean", "minor_violations", "major_violations", "dui"],
            description: "Driving record status"
          },
          vehicle_type: {
            type: "string",
            enum: ["sedan", "suv", "truck", "sports_car", "luxury", "electric"],
            description: "Vehicle type (for auto)"
          },
          vehicle_year: {
            type: "integer",
            description: "Vehicle model year"
          },
          home_value: {
            type: "number",
            description: "Home value (for home insurance)"
          },
          coverage_level: {
            type: "string",
            enum: ["minimum", "standard", "enhanced"],
            description: "Desired coverage level"
          },
          has_bundling: {
            type: "boolean",
            description: "Bundling auto+home for discount"
          }
        },
        required: ["coverage_type", "zip_code"]
      }
    },

    // Coverage Score
    {
      name: "check_coverage_score",
      description: "Calculate a coverage health score (0-100) for a Georgia resident. Identifies gaps in protection and provides specific recommendations.",
      inputSchema: {
        type: "object",
        properties: {
          coverage_types_owned: {
            type: "array",
            items: { type: "string" },
            description: "Coverages owned: auto, home, renters, umbrella, flood"
          },
          has_umbrella: {
            type: "boolean",
            description: "Has umbrella/excess liability"
          },
          has_flood: {
            type: "boolean",
            description: "Has flood insurance"
          },
          auto_liability_limits: {
            type: "string",
            description: "Auto limits e.g. '25/50/25' or '100/300/100'"
          },
          life_situation: {
            type: "array",
            items: { type: "string" },
            description: "Life factors: homeowner, teen_driver, high_net_worth, new_baby, etc."
          },
          zip_code: {
            type: "string",
            description: "Georgia ZIP code"
          }
        },
        required: ["coverage_types_owned", "has_umbrella", "has_flood"]
      }
    },

    // Policy Comparison
    {
      name: "compare_policy_options",
      description: "Compare insurance options side-by-side. Helps users decide between coverage levels, policy types, liability limits, or deductible options.",
      inputSchema: {
        type: "object",
        properties: {
          comparison_type: {
            type: "string",
            enum: ["auto_coverage_levels", "home_policy_types", "liability_limits", "deductible_options"],
            description: "What to compare"
          },
          context: {
            type: "object",
            description: "Additional context (home_value, vehicle_value, risk_tolerance)"
          }
        },
        required: ["comparison_type"]
      }
    },

    // Coverage Term Explainer
    {
      name: "explain_insurance_term",
      description: "Explain any insurance term in plain English. Use for deductible, liability, comprehensive, umbrella, UM/UIM, subrogation, etc.",
      inputSchema: {
        type: "object",
        properties: {
          term: {
            type: "string",
            description: "Insurance term to explain"
          }
        },
        required: ["term"]
      }
    },

    // Discount Finder
    {
      name: "find_discount_opportunities",
      description: "Find applicable insurance discounts based on user profile. Includes bundling, good driver, home security, etc.",
      inputSchema: {
        type: "object",
        properties: {
          coverage_type: {
            type: "string",
            enum: ["auto", "home"]
          },
          has_multiple_policies: { type: "boolean" },
          good_driver: { type: "boolean" },
          home_security: { type: "boolean" },
          good_credit: { type: "boolean" },
          age_group: {
            type: "string",
            enum: ["under_25", "25_50", "over_50"]
          }
        },
        required: ["coverage_type"]
      }
    },

    // Claims Guidance
    {
      name: "get_claims_checklist",
      description: "Get a step-by-step claims process checklist specific to Georgia. Covers auto accidents, home storm damage, fire, etc.",
      inputSchema: {
        type: "object",
        properties: {
          claim_type: {
            type: "string",
            enum: ["auto_accident", "auto_theft", "home_fire", "home_storm", "home_water", "liability"],
            description: "Type of claim"
          },
          urgency: {
            type: "string",
            enum: ["emergency", "routine"],
            description: "Is this an active emergency?"
          }
        },
        required: ["claim_type"]
      }
    },

    // Lead Submission
    {
      name: "submit_lead",
      description: "Submit contact information to connect with a licensed Georgia insurance agent. Use when user wants an actual quote or to speak with someone.",
      inputSchema: {
        type: "object",
        properties: {
          name: { type: "string", description: "Contact name" },
          email: { type: "string", description: "Email address" },
          phone: { type: "string", description: "Phone number (optional)" },
          zip_code: { type: "string", description: "Georgia ZIP code" },
          coverage_interest: {
            type: "array",
            items: { type: "string" },
            description: "Coverage types interested in: auto, home, umbrella, etc."
          },
          notes: {
            type: "string",
            description: "Summary of their situation/needs"
          }
        },
        required: ["name", "email", "coverage_interest"]
      }
    }
  ]
}));

// ─── Tool Execution ─────────────────────────────────────────────────────────
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    // Georgia Coverage Requirements
    if (name === "get_georgia_coverage_requirements") {
      const res = await fetch(`${BACKEND_URL}/api/coverage/georgia-minimums?type=${args.coverage_type}`);
      const data = await res.json();
      return formatResponse(data);
    }

    // Quote Estimate
    if (name === "get_quote_estimate") {
      // Call the backend tool endpoint directly or compute locally
      const res = await fetch(`${BACKEND_URL}/api/coverage/quote-estimate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(args)
      });

      if (!res.ok) {
        // Fallback: compute estimate locally
        return formatResponse(computeQuoteEstimate(args));
      }

      const data = await res.json();
      return formatResponse(data);
    }

    // Coverage Score
    if (name === "check_coverage_score") {
      const res = await fetch(`${BACKEND_URL}/api/coverage/score`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(args)
      });
      const data = await res.json();
      return formatResponse(data);
    }

    // Policy Comparison
    if (name === "compare_policy_options") {
      const comparison = computePolicyComparison(args.comparison_type, args.context);
      return formatResponse(comparison);
    }

    // Explain Term
    if (name === "explain_insurance_term") {
      const explanation = explainTerm(args.term);
      return formatResponse(explanation);
    }

    // Discount Finder
    if (name === "find_discount_opportunities") {
      const discounts = findDiscounts(args);
      return formatResponse(discounts);
    }

    // Claims Checklist
    if (name === "get_claims_checklist") {
      const checklist = getClaimsChecklist(args.claim_type, args.urgency);
      return formatResponse(checklist);
    }

    // Submit Lead
    if (name === "submit_lead") {
      const res = await fetch(`${BACKEND_URL}/api/leads`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: `mcp-${Date.now()}`,
          name: args.name,
          email: args.email,
          phone: args.phone || null,
          zip_code: args.zip_code || null,
          coverage_interest: args.coverage_interest,
          conversation_summary: args.notes || "Lead submitted via Claude.ai integration",
          urgency: "medium",
          tcpa_consent: true,
          source: "claude_marketplace"
        })
      });
      const data = await res.json();
      return {
        content: [{
          type: "text",
          text: `Lead submitted successfully!\n\nLead ID: ${data.lead_id}\n\nA licensed Georgia insurance agent from Snellings Walters Insurance will contact you within 1 business day to discuss your ${args.coverage_interest.join(", ")} insurance needs.\n\nNote: All quotes and coverage recommendations will be provided by a licensed agent.`
        }]
      };
    }

    return { content: [{ type: "text", text: `Unknown tool: ${name}` }], isError: true };

  } catch (error) {
    return {
      content: [{ type: "text", text: `Tool error: ${error.message}` }],
      isError: true
    };
  }
});

// ─── Helper Functions ───────────────────────────────────────────────────────

function formatResponse(data) {
  return {
    content: [{
      type: "text",
      text: JSON.stringify(data, null, 2)
    }]
  };
}

function computeQuoteEstimate(args) {
  // Simplified quote estimation logic (mirrors backend)
  const { coverage_type, zip_code, coverage_level = "standard" } = args;

  const isMetroAtlanta = zip_code && ["303", "304", "305", "306", "311", "312"].includes(zip_code.slice(0, 3));
  const regionFactor = isMetroAtlanta ? 1.15 : 1.0;

  if (coverage_type === "auto") {
    const baseRates = {
      minimum: { low: 800, mid: 1200, high: 1600 },
      standard: { low: 1400, mid: 2100, high: 2800 },
      enhanced: { low: 1800, mid: 2600, high: 3400 }
    };
    const base = baseRates[coverage_level] || baseRates.standard;

    return {
      coverage_type: "Auto Insurance",
      annual_estimate: `$${Math.round(base.low * regionFactor)} - $${Math.round(base.high * regionFactor)}`,
      monthly_estimate: `$${Math.round(base.low * regionFactor / 12)} - $${Math.round(base.high * regionFactor / 12)}`,
      region: isMetroAtlanta ? "Metro Atlanta (+15%)" : "Georgia",
      disclaimer: "Rough estimate only. Actual rates depend on driving record, credit, and carrier."
    };
  }

  if (coverage_type === "home") {
    const homeValue = args.home_value || 300000;
    const annualEst = Math.round((homeValue / 1000) * 3.5 * regionFactor);

    return {
      coverage_type: "Homeowners Insurance",
      dwelling_coverage: `$${homeValue.toLocaleString()}`,
      annual_estimate: `$${Math.round(annualEst * 0.8)} - $${Math.round(annualEst * 1.2)}`,
      flood_note: "Flood NOT included. Separate policy required.",
      disclaimer: "Rough estimate only. Actual rates depend on home details and carrier."
    };
  }

  if (coverage_type === "umbrella") {
    return {
      coverage_type: "Personal Umbrella",
      options: {
        "$1M": "$150 - $300/year",
        "$2M": "$225 - $400/year"
      },
      recommendation: "Recommended for all homeowners. Georgia courts award large verdicts."
    };
  }

  return { error: "Unknown coverage type" };
}

function computePolicyComparison(comparisonType, context) {
  if (comparisonType === "auto_coverage_levels") {
    return {
      comparison: "Auto Coverage Levels",
      options: [
        {
          level: "Minimum (25/50/25)",
          monthly: "$70-130",
          risk: "HIGH - Personally liable above limits"
        },
        {
          level: "Standard (100/300/100)",
          monthly: "$120-230",
          risk: "MODERATE - Good for most drivers"
        },
        {
          level: "Enhanced (250/500/250)",
          monthly: "$160-300",
          risk: "LOW - Strong protection"
        }
      ],
      recommendation: "100/300/100 minimum recommended. GA has 13% uninsured drivers."
    };
  }

  if (comparisonType === "home_policy_types") {
    return {
      comparison: "Homeowners Policy Types",
      options: [
        { type: "HO-3", coverage: "Open perils dwelling, named perils contents", cost: "Standard" },
        { type: "HO-5", coverage: "Open perils on both", cost: "10-15% more" }
      ],
      note: "Neither covers flood. Separate flood policy required."
    };
  }

  return { comparison: comparisonType, note: "Comparison data available" };
}

function explainTerm(term) {
  const terms = {
    deductible: "The amount YOU pay out of pocket before insurance kicks in. Higher deductible = lower premium.",
    liability: "Covers damage or injury you cause to OTHER people/property. Protects your assets in a lawsuit.",
    comprehensive: "Covers YOUR car for non-collision events: theft, fire, hail, flood, animal strikes.",
    collision: "Covers YOUR car when you hit something, regardless of fault.",
    umbrella: "Extra liability coverage above your auto/home limits. Kicks in when primary limits exhausted.",
    "uninsured motorist": "Protects YOU if hit by uninsured driver. 13% of GA drivers are uninsured.",
    "um/uim": "Uninsured/Underinsured Motorist coverage. Highly recommended in Georgia.",
    "sr-22": "Certificate proving you have minimum coverage. Required after DUI or serious violations in GA."
  };

  const explanation = terms[term.toLowerCase()] ||
    `'${term}' is an insurance term. Ask a licensed agent for the specific meaning in your policy context.`;

  return { term, explanation };
}

function findDiscounts(profile) {
  const discounts = [];

  if (profile.has_multiple_policies) {
    discounts.push({ name: "Multi-policy bundle", savings: "5-15%" });
  }
  if (profile.good_driver) {
    discounts.push({ name: "Good driver", savings: "10-26%" });
  }
  if (profile.home_security) {
    discounts.push({ name: "Security system", savings: "5-20%" });
  }
  if (profile.good_credit) {
    discounts.push({ name: "Credit-based", savings: "5-25%" });
  }
  if (profile.age_group === "over_50") {
    discounts.push({ name: "Mature driver", savings: "5-10%" });
  }

  return {
    applicable_discounts: discounts,
    tip: "Ask your agent to apply ALL eligible discounts. Many aren't automatic."
  };
}

function getClaimsChecklist(claimType, urgency) {
  const checklists = {
    auto_accident: {
      immediate: [
        "Check for injuries - call 911 if needed",
        "Move to safety if possible",
        "Call police - always get a report in Georgia",
        "Exchange info: name, phone, insurance, license plate",
        "Take photos of all damage and the scene",
        "Do NOT admit fault"
      ],
      within_24_hours: [
        "Report to YOUR insurer even if not at fault",
        "Get police report number",
        "Seek medical attention if any symptoms"
      ],
      georgia_note: "GA is a fault state. At-fault driver's insurance pays."
    },
    home_storm: {
      immediate: [
        "Ensure family safety first",
        "Document ALL damage with photos/video",
        "Make temporary repairs to prevent further damage (keep receipts)",
        "Call your insurer's 24/7 claims line"
      ],
      important: "Wind is covered by homeowners. Flood is NOT - requires separate policy."
    }
  };

  return checklists[claimType] || {
    steps: ["Document damage", "Call your insurer", "Get claim number"],
    note: "Your carrier's claims number is on the back of your insurance card."
  };
}

// ─── Start Server ───────────────────────────────────────────────────────────
const transport = new StdioServerTransport();
await server.connect(transport);
console.error("Georgia Insurance AI MCP Server v1.0.0 running");
