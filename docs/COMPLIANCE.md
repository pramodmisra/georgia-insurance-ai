# Compliance Guide — Georgia Insurance AI Lead Gen Platform

## Georgia OIC Requirements
- Agent must be licensed in Georgia for personal lines (Property & Casualty)  
- AI tool must NOT: bind coverage, quote specific carrier rates, or imply authorization
- All AI responses must include disclaimer: "Speak with a licensed agent to confirm."
- The AI (Gia) should be identified as AI-powered on all pages

## Data Privacy
- Collect only: name, email, phone, zip code, coverage interest
- Store data encrypted at rest
- Purge session data after 30 days
- Privacy policy must cover: what's collected, how it's used, who it's shared with
- CCPA-lite: Georgia has no state privacy law, but follow CCPA as best practice

## TCPA Compliance
- Phone collection requires explicit opt-in consent checkbox
- Consent language: "I agree to be contacted via phone, email, or text by a licensed agent"
- Log timestamp, IP, and consent text version with each lead
- Do NOT auto-dial without consent

## E&O Protection
- Gia must NEVER: guarantee rates, confirm coverage, or make binding statements
- Required disclaimer on every page footer
- Recommended: maintain a "conversation log" for E&O defense if needed

## Security
- API keys never in frontend code (env vars only)
- Rate limit /api/chat: 30 requests/minute per IP
- Input sanitization on all user inputs
- HTTPS required in production
