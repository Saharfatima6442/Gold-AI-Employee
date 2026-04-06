#!/usr/bin/env node
/**
 * Odoo MCP Server — Gold Tier AI Employee
 * Tools: create_invoice, get_invoices
 * Uses Odoo JSON-RPC at http://localhost:8069
 */

const { Server } = require("@modelcontextprotocol/sdk/server/index.js");
const { StdioServerTransport } = require("@modelcontextprotocol/sdk/server/stdio.js");
const {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} = require("@modelcontextprotocol/sdk/types.js");
const axios = require("axios");

const ODOO_URL = "http://localhost:8069";
const ODOO_DB = "odoo";
const ODOO_USER = "odoo";
const ODOO_PASSWORD = "odoo";

let sessionId = null;
let uid = null;

// --- Odoo JSON-RPC helpers ---
async function odooRpc(endpoint, params) {
  const response = await axios.post(
    `${ODOO_URL}${endpoint}`,
    {
      jsonrpc: "2.0",
      method: "call",
      id: Date.now(),
      params,
    },
    {
      headers: { "Content-Type": "application/json" },
      withCredentials: true,
    }
  );
  if (response.data.error) {
    throw new Error(`Odoo RPC error: ${JSON.stringify(response.data.error)}`);
  }
  return response.data.result;
}

async function authenticate() {
  if (uid) return uid;
  const result = await odooRpc("/web/session/authenticate", {
    db: ODOO_DB,
    login: ODOO_USER,
    password: ODOO_PASSWORD,
  });
  if (!result || !result.uid) {
    throw new Error("Odoo authentication failed — is Odoo running at localhost:8069?");
  }
  uid = result.uid;
  return uid;
}

async function callModel(model, method, args = [], kwargs = {}) {
  const authedUid = await authenticate();
  return odooRpc("/web/dataset/call_kw", {
    model,
    method,
    args,
    kwargs: { context: { uid: authedUid }, ...kwargs },
  });
}

// --- Tool implementations ---
async function createInvoice({ customer, amount, description }) {
  await authenticate();

  // Find or create partner
  let partnerIds = await callModel("res.partner", "search", [[["name", "=", customer]]]);
  let partnerId;
  if (partnerIds.length > 0) {
    partnerId = partnerIds[0];
  } else {
    partnerId = await callModel("res.partner", "create", [{ name: customer }]);
  }

  // Create invoice
  const invoiceId = await callModel("account.move", "create", [
    {
      move_type: "out_invoice",
      partner_id: partnerId,
      invoice_line_ids: [
        [
          0,
          0,
          {
            name: description,
            quantity: 1,
            price_unit: amount,
          },
        ],
      ],
    },
  ]);

  return {
    success: true,
    invoice_id: invoiceId,
    customer,
    amount,
    description,
    message: `Invoice #${invoiceId} created for ${customer} — amount: $${amount}`,
  };
}

async function getInvoices() {
  await authenticate();
  const invoiceIds = await callModel("account.move", "search", [
    [["move_type", "=", "out_invoice"]],
  ]);
  const invoices = await callModel("account.move", "read", [
    invoiceIds,
    ["name", "partner_id", "amount_total", "state", "invoice_date"],
  ]);
  return { success: true, count: invoices.length, invoices };
}

// --- MCP Server setup ---
const server = new Server(
  { name: "odoo-mcp", version: "1.0.0" },
  { capabilities: { tools: {} } }
);

server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    {
      name: "create_invoice",
      description: "Create a customer invoice in Odoo",
      inputSchema: {
        type: "object",
        properties: {
          customer: { type: "string", description: "Customer name" },
          amount: { type: "number", description: "Invoice amount in dollars" },
          description: { type: "string", description: "Invoice line description" },
        },
        required: ["customer", "amount", "description"],
      },
    },
    {
      name: "get_invoices",
      description: "Retrieve all customer invoices from Odoo",
      inputSchema: { type: "object", properties: {} },
    },
  ],
}));

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  try {
    let result;
    if (name === "create_invoice") {
      result = await createInvoice(args);
    } else if (name === "get_invoices") {
      result = await getInvoices();
    } else {
      throw new Error(`Unknown tool: ${name}`);
    }
    return { content: [{ type: "text", text: JSON.stringify(result, null, 2) }] };
  } catch (err) {
    return {
      content: [{ type: "text", text: `Error: ${err.message}` }],
      isError: true,
    };
  }
});

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Odoo MCP Server running (stdio)");
}

main().catch((err) => {
  console.error("Fatal:", err);
  process.exit(1);
});
