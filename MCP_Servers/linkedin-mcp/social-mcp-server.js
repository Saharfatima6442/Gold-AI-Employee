#!/usr/bin/env node
/**
 * Social Media MCP Server — Gold Tier AI Employee
 * Platforms: LinkedIn, Twitter/X, Facebook, Instagram
 * Load credentials from .env before running
 */

require("dotenv").config();
const { Server } = require("@modelcontextprotocol/sdk/server/index.js");
const { StdioServerTransport } = require("@modelcontextprotocol/sdk/server/stdio.js");
const {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} = require("@modelcontextprotocol/sdk/types.js");
const fetch = (...args) => import("node-fetch").then(({ default: f }) => f(...args));

// --- LinkedIn ---
async function postToLinkedIn({ text }) {
  const token = process.env.LINKEDIN_ACCESS_TOKEN;
  if (!token || token.startsWith("YOUR_")) throw new Error("LINKEDIN_ACCESS_TOKEN not configured");

  // Get user profile ID first
  const profileRes = await fetch("https://api.linkedin.com/v2/me", {
    headers: { Authorization: `Bearer ${token}` },
  });
  const profile = await profileRes.json();
  const authorId = `urn:li:person:${profile.id}`;

  const res = await fetch("https://api.linkedin.com/v2/ugcPosts", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      "X-Restli-Protocol-Version": "2.0.0",
    },
    body: JSON.stringify({
      author: authorId,
      lifecycleState: "PUBLISHED",
      specificContent: {
        "com.linkedin.ugc.ShareContent": {
          shareCommentary: { text },
          shareMediaCategory: "NONE",
        },
      },
      visibility: { "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC" },
    }),
  });
  const data = await res.json();
  return { platform: "linkedin", success: res.ok, response: data };
}

// --- Twitter/X ---
async function postToTwitter({ text }) {
  const apiKey = process.env.TWITTER_API_KEY;
  if (!apiKey || apiKey.startsWith("YOUR_")) throw new Error("TWITTER_API_KEY not configured");
  // OAuth 1.0a signing required — placeholder for real implementation
  return { platform: "twitter", success: false, message: "OAuth 1.0a signing required. Use twitter-api-v2 library for production." };
}

// --- Facebook ---
async function postToFacebook({ message, page_id }) {
  const token = process.env.FACEBOOK_ACCESS_TOKEN;
  if (!token || token.startsWith("YOUR_")) throw new Error("FACEBOOK_ACCESS_TOKEN not configured");

  const res = await fetch(`https://graph.facebook.com/v19.0/${page_id}/feed`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, access_token: token }),
  });
  const data = await res.json();
  return { platform: "facebook", success: res.ok, response: data };
}

// --- Instagram ---
async function postToInstagram({ image_url, caption, ig_user_id }) {
  const token = process.env.INSTAGRAM_ACCESS_TOKEN;
  if (!token || token.startsWith("YOUR_")) throw new Error("INSTAGRAM_ACCESS_TOKEN not configured");

  // Step 1: Create media container
  const containerRes = await fetch(
    `https://graph.facebook.com/v19.0/${ig_user_id}/media?image_url=${encodeURIComponent(image_url)}&caption=${encodeURIComponent(caption)}&access_token=${token}`,
    { method: "POST" }
  );
  const container = await containerRes.json();
  if (!container.id) return { platform: "instagram", success: false, response: container };

  // Step 2: Publish
  const publishRes = await fetch(
    `https://graph.facebook.com/v19.0/${ig_user_id}/media_publish?creation_id=${container.id}&access_token=${token}`,
    { method: "POST" }
  );
  const published = await publishRes.json();
  return { platform: "instagram", success: publishRes.ok, response: published };
}

// --- MCP Server ---
const server = new Server(
  { name: "social-media-mcp", version: "1.0.0" },
  { capabilities: { tools: {} } }
);

server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    {
      name: "post_to_linkedin",
      description: "Post text content to LinkedIn",
      inputSchema: {
        type: "object",
        properties: { text: { type: "string", description: "Post text content" } },
        required: ["text"],
      },
    },
    {
      name: "post_to_twitter",
      description: "Post a tweet to Twitter/X",
      inputSchema: {
        type: "object",
        properties: { text: { type: "string", description: "Tweet text (max 280 chars)" } },
        required: ["text"],
      },
    },
    {
      name: "post_to_facebook",
      description: "Post to a Facebook Page",
      inputSchema: {
        type: "object",
        properties: {
          message: { type: "string", description: "Post message" },
          page_id: { type: "string", description: "Facebook Page ID" },
        },
        required: ["message", "page_id"],
      },
    },
    {
      name: "post_to_instagram",
      description: "Post an image to Instagram Business account",
      inputSchema: {
        type: "object",
        properties: {
          image_url: { type: "string", description: "Public URL of the image" },
          caption: { type: "string", description: "Post caption" },
          ig_user_id: { type: "string", description: "Instagram User ID" },
        },
        required: ["image_url", "caption", "ig_user_id"],
      },
    },
  ],
}));

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  try {
    let result;
    if (name === "post_to_linkedin") result = await postToLinkedIn(args);
    else if (name === "post_to_twitter") result = await postToTwitter(args);
    else if (name === "post_to_facebook") result = await postToFacebook(args);
    else if (name === "post_to_instagram") result = await postToInstagram(args);
    else throw new Error(`Unknown tool: ${name}`);
    return { content: [{ type: "text", text: JSON.stringify(result, null, 2) }] };
  } catch (err) {
    return { content: [{ type: "text", text: `Error: ${err.message}` }], isError: true };
  }
});

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Social Media MCP Server running (stdio)");
}

main().catch((err) => { console.error("Fatal:", err); process.exit(1); });
