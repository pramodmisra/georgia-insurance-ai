#!/usr/bin/env node
/**
 * MCP Server — Georgia Insurance AI
 * Exposes insurance tools for Claude.ai connector integration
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
  { name: "georgia-insurance-ai", version: "1.0.0" },
  { capabilities: { tools: {} } }
);

// ─── Tool Definitions ───────────────────────
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    {
      name: "get_georgia_coverage_requirements",
      description: "Get Georgia state minimum insurance requirements and recommendations for auto, home, or umbrella coverage",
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
    {
      name: "check_coverage_score",
      description: "Calculate a coverage health score for a Georgia resident based on their current coverage situation. Returns a 0-100 score and identified gaps.",
      inputSchema: {
        type: "object",
        properties: {
          coverage_types_owned: {
            type: "array",
            items: { type: "string" },
            description: "List of coverage types owned e.g. ['auto', 'home']"
          },
          has_umbrella: { type: "boolean" },
          has_flood: { type: "boolean" },
          zip_code: { type: "string", description: "Georgia ZIP code" }
        },
        required: ["coverage_types_owned", "has_umbrella", "has_flood"]
      }
    },
    {
      name: "submit_lead",
      description: "Submit a prospect's contact information to the agency for follow-up quotes. Use when user wants to get a quote or speak with an agent.",
      inputSchema: {
        type: "object",
        properties: {
          name: { type: "string" },
          email: { type: "string" },
          phone: { type: "string" },
          zip_code: { type: "string" },
          coverage_interest: {
            type: "array",
            items: { type: "string" }
          },
          notes: { type: "string", description: "Brief summary of their needs" }
        },
        required: ["name", "email", "coverage_interest"]
      }
    }
  ]
}));

// ─── Tool Execution ──────────────────────────
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    if (name === "get_georgia_coverage_requirements") {
      const res = await fetch(`${BACKEND_URL}/api/coverage/georgia-minimums?type=${args.coverage_type}`);
      const data = await res.json();
      return { content: [{ type: "text", text: JSON.stringify(data, null, 2) }] };
    }

    if (name === "check_coverage_score") {
      const res = await fetch(`${BACKEND_URL}/api/coverage/score`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(args)
      });
      const data = await res.json();
      return { content: [{ type: "text", text: JSON.stringify(data, null, 2) }] };
    }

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
          conversation_summary: args.notes || "Lead submitted via Claude.ai MCP connector",
          urgency: "medium",
          tcpa_consent: true,
          source: "claude_ai_connector"
        })
      });
      const data = await res.json();
      return {
        content: [{
          type: "text",
          text: `Lead submitted successfully. Lead ID: ${data.lead_id}. A licensed Georgia agent will reach out within 1 business day.`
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

// Start the server
const transport = new StdioServerTransport();
await server.connect(transport);
console.error("Georgia Insurance AI MCP Server running");
