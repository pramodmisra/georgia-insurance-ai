# Claude Marketplace Submission Guide

## Plugin Overview

**Name:** Georgia Insurance Advisor
**Version:** 1.0.0
**Category:** Finance & Insurance
**Provider:** Snellings Walters Insurance Agency

### Description (Short)
Georgia personal lines insurance advisor. Get coverage recommendations, quote estimates, and connect with licensed agents for auto, home, and umbrella insurance.

### Description (Long)
The Georgia Insurance Advisor helps Georgia residents understand and optimize their personal lines insurance coverage. Powered by Snellings Walters Insurance Agency, this tool provides:

- **Coverage Requirements**: Georgia state minimums and expert recommendations
- **Quote Estimates**: Ballpark pricing for auto, home, umbrella, and renters insurance
- **Gap Analysis**: Coverage health scores and identified protection gaps
- **Policy Comparisons**: Side-by-side comparison of coverage options
- **Claims Guidance**: Step-by-step Georgia-specific claims processes
- **Agent Connection**: Submit leads to connect with licensed Georgia agents

All recommendations consider Georgia-specific factors including:
- State minimum requirements (25/50/25 auto liability)
- High uninsured motorist rate (~13%)
- Large verdict history in Georgia courts
- Regional rate variations (Metro Atlanta, Coastal, Rural)
- Flood exclusions and separate policy requirements

---

## Tools Provided

| Tool | Description |
|------|-------------|
| `get_georgia_coverage_requirements` | State minimums and recommendations by coverage type |
| `get_quote_estimate` | Rough premium estimates (not binding) |
| `check_coverage_score` | Coverage health score (0-100) with gap analysis |
| `compare_policy_options` | Side-by-side coverage comparisons |
| `explain_insurance_term` | Plain-English explanations of insurance terms |
| `find_discount_opportunities` | Applicable discounts by profile |
| `get_claims_checklist` | Georgia-specific claims process steps |
| `submit_lead` | Connect user with licensed agent |

---

## Setup Instructions

### For Users (Claude.ai)
1. Go to Claude.ai Settings → Integrations
2. Search for "Georgia Insurance Advisor"
3. Click "Enable"
4. Start chatting about insurance

### For Developers (Self-Hosted)

```bash
# Clone repository
git clone <repo-url>
cd georgia-insurance-ai

# Start backend
cd backend
pip install -r requirements.txt
cp ../.env.example .env
# Edit .env with your Anthropic API key
uvicorn main:app --port 8000

# Start MCP server
cd ../mcp-server
npm install
BACKEND_URL=http://localhost:8000 node server.js
```

---

## MCP Server Configuration

**manifest.json** (for Claude.ai registration)
```json
{
  "name": "georgia-insurance-advisor",
  "version": "1.0.0",
  "description": "Georgia personal lines insurance advisor with quote estimates and agent connection",
  "author": {
    "name": "Snellings Walters Insurance Agency",
    "email": "ai@snellingswalters.com",
    "url": "https://snellingswalters.com"
  },
  "repository": {
    "type": "git",
    "url": "https://github.com/pramodmisra/georgia-insurance-ai"
  },
  "categories": ["finance", "insurance", "productivity"],
  "keywords": ["insurance", "georgia", "auto", "home", "umbrella", "quotes"],
  "capabilities": {
    "tools": true,
    "resources": false,
    "prompts": false
  },
  "server": {
    "command": "node",
    "args": ["server.js"],
    "env": {
      "BACKEND_URL": "https://georgia-insurance-api.onrender.com"
    }
  },
  "pricing": "free",
  "support": {
    "email": "ai@snellingswalters.com",
    "docs": "https://github.com/pramodmisra/georgia-insurance-ai/tree/main/docs"
  }
}
```

---

## Compliance & Disclaimers

### Required Disclaimers
All quote estimates include:
> "This is a rough estimate based on Georgia market averages, NOT a binding quote. Actual premiums depend on your complete profile, credit history, claims history, and carrier. A licensed agent can provide accurate quotes."

### Regulatory Compliance
- Tool does NOT bind coverage or provide official quotes
- All rate discussions are market averages, not carrier-specific
- Users are always directed to licensed agents for actual coverage
- Georgia OIC regulations followed
- TCPA consent collected before phone contact

### Data Handling
- Contact info submitted only to Snellings Walters agents
- No PII stored in MCP server
- Backend follows standard data protection practices

---

## Submission Checklist

- [x] MCP server implemented with all tools
- [x] Backend API fully functional
- [x] All tools tested
- [x] Disclaimers included in all estimates
- [x] Lead submission working
- [x] Documentation complete
- [x] Deploy backend to production URL (https://georgia-insurance-api.onrender.com)
- [x] Update BACKEND_URL in manifest
- [ ] Submit to platform.claude.com/plugins/submit
- [ ] Await review approval

---

## Contact

**Technical:** ai@snellingswalters.com
**Business:** Snellings Walters Insurance Agency
**Website:** https://snellingswalters.com
