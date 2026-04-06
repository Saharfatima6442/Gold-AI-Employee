#!/usr/bin/env python3
"""
Weekly AI Content Poster — Gold Tier AI Employee
Posts a rotating AI-topic article every week to LinkedIn AND Facebook.

Topics covered (cycles automatically):
  MCP Server, Docker, Claude AI, Playwright, Odoo+AI, Agentic AI, etc.

State is tracked in Data/weekly_post_state.json
Run via Windows Task Scheduler every Sunday at 8:00 PM.
"""

import os, sys, json
from datetime import datetime, date
from pathlib import Path

os.environ.setdefault("DISPLAY", ":0")

VAULT      = Path(__file__).parent.parent
STATE_FILE = VAULT / "Data" / "weekly_post_state.json"
LOG_DIR    = VAULT / "Audit_Logs"

# ── 16-topic rotating content library ──────────────────────────────────────
# Each entry has linkedin + facebook versions (tone differs per platform)

TOPICS = [
    {
        "slug": "what_is_mcp",
        "title": "What is MCP (Model Context Protocol)?",
        "linkedin": """\
🔌 What is MCP — the protocol quietly changing AI development?

MCP (Model Context Protocol) is an open standard that lets AI assistants like Claude connect to real tools, databases, and services — instead of being trapped in a chat window.

Think of it like USB for AI:
• USB lets any device connect to any computer
• MCP lets any AI connect to any tool or data source

Before MCP, every AI integration was custom-built, fragile, and hard to maintain.

With MCP, you build a server once and every MCP-compatible AI can use it — no re-integration needed.

📦 What can MCP servers do?
✅ Query databases and return live data
✅ Call external APIs (weather, finance, CRM)
✅ Read/write files and manage local resources
✅ Execute code and return results
✅ Browse the web and retrieve page content

We use MCP in our Gold Tier AI Employee to connect Claude directly to Odoo ERP, our social media scheduler, and our audit logging system.

The result: an AI that doesn't just chat — it acts.

#MCP #ModelContextProtocol #AI #Claude #AIAutomation #Developer""",
        "facebook": """\
🔌 MCP — the protocol changing how AI works!

MCP (Model Context Protocol) is what makes AI assistants actually USEFUL in real business settings.

Instead of AI just answering questions, MCP lets it:
✅ Query your database live
✅ Post to social media
✅ Create invoices in your ERP
✅ Read your files and take action

We use it in our Gold Tier AI Employee system — and it's a game changer! 🚀

The AI isn't just chatting anymore. It's DOING things.

#MCP #AIAutomation #Productivity #Innovation #ClaudeAI"""
    },
    {
        "slug": "mcp_tools_resources",
        "title": "MCP Tools, Resources & Prompts Explained",
        "linkedin": """\
⚙️ MCP has three primitives. Most developers only know one.

If you're building with MCP (Model Context Protocol), you'll use:

1️⃣ TOOLS — Functions the AI can call
   → "createInvoice", "sendEmail", "queryDatabase"
   → AI decides when to call them based on context
   → Returns data or confirms actions

2️⃣ RESOURCES — Data the AI can read
   → Files, database records, API responses
   → Exposed as URI-accessible content
   → Think: read-only context injection

3️⃣ PROMPTS — Reusable prompt templates
   → Pre-configured instructions for specific tasks
   → Users can invoke them by name
   → Great for standardizing AI behavior

Most tutorials only show Tools. But combining all three gives you:
• Tools for actions
• Resources for context
• Prompts for behavior templates

In our AI Employee system, we use all three:
- Tools: createInvoice, postToLinkedIn, logAuditEvent
- Resources: weekly reports, error logs
- Prompts: CEO briefing template, post generation

Build smarter MCP servers by using all three primitives. 🧠

#MCP #AITools #ClaudeAI #DeveloperTips #AIArchitecture""",
        "facebook": """\
⚙️ 3 things MCP can do that most people don't know about!

MCP (Model Context Protocol) has 3 building blocks:

🔧 TOOLS — AI calls functions (create invoice, send email, post to social media)
📂 RESOURCES — AI reads data (files, DB records, reports)
📝 PROMPTS — Reusable AI templates (CEO briefing, weekly summary)

We use all 3 in our Gold Tier AI Employee!

The result: an AI that reads context, takes actions, and follows templates — automatically! 🤖

#MCP #AIEmployee #ClaudeAI #Automation #TechTips"""
    },
    {
        "slug": "docker_for_ai",
        "title": "Docker for AI Applications",
        "linkedin": """\
🐳 Why every AI project should use Docker from day one.

I learned this the hard way. Our AI Employee system worked perfectly on my machine — and broke on every other environment.

The fix: Docker.

Here's why Docker is essential for AI projects:

📦 DEPENDENCY ISOLATION
AI projects have complex dependency trees (Python versions, CUDA drivers, ML libraries). Docker locks all of it into one image.

🔄 REPRODUCIBILITY
"Works on my machine" is not a deployment strategy. Docker ensures the exact same environment everywhere — dev, staging, production.

⚡ RAPID ITERATION
Need to test a different Python version? Spin up a new container in seconds. No environment pollution.

🏗️ MICROSERVICES ARCHITECTURE
Our AI Employee runs as separate services:
• Odoo ERP container
• PostgreSQL container
• MCP server container
• Automation container

Each can be updated, scaled, or replaced independently.

📊 REAL EXAMPLE — Our docker-compose.yml:
```yaml
services:
  db:
    image: postgres:15
  odoo:
    image: odoo:17
    ports: ["8069:8069"]
```

Two lines. Full ERP system. Anywhere.

If you're building AI systems that need to run reliably — Docker is not optional.

#Docker #AI #DevOps #Containerization #AIArchitecture #Python""",
        "facebook": """\
🐳 Docker changed how we build AI systems!

Before Docker: "It works on my machine" 😅
After Docker: Works EVERYWHERE 🎉

For our Gold Tier AI Employee, we run:
✅ Odoo 17 ERP in a container
✅ PostgreSQL database in a container
✅ All AI services in containers

One `docker-compose up` command starts the entire system!

No more dependency hell. No more "it worked yesterday". Just clean, isolated, reproducible AI infrastructure.

Are you using Docker for your AI projects? Drop a comment! 👇

#Docker #AI #DevOps #AIEmployee #Automation"""
    },
    {
        "slug": "docker_compose_microservices",
        "title": "Docker Compose for AI Microservices",
        "linkedin": """\
🔧 Docker Compose: the secret weapon for AI microservice architecture.

Single containers are great. But real AI systems need multiple services talking to each other.

That's where Docker Compose comes in.

A real-world example from our Gold Tier AI Employee system:

```yaml
version: '3.8'
services:
  database:
    image: postgres:15
    environment:
      POSTGRES_USER: admin
      POSTGRES_DB: ai_employee
    volumes:
      - db_data:/var/lib/postgresql/data

  erp:
    image: odoo:17
    depends_on: [database]
    ports: ["8069:8069"]
    volumes:
      - ./config:/etc/odoo

  automation:
    build: ./automation
    depends_on: [erp, database]
    environment:
      - PYTHONUNBUFFERED=1
```

With one command (`docker-compose up -d`), you get:
✅ PostgreSQL database — ready
✅ Odoo 17 ERP — connected to DB
✅ Automation service — connected to both

Key Docker Compose features for AI projects:
• `depends_on` — service startup ordering
• `volumes` — persistent data across restarts
• `networks` — isolated service communication
• `env_file` — secrets management

Stop hardcoding service connections. Let Docker Compose handle it.

#Docker #DockerCompose #Microservices #AI #DevOps #BackendEngineering""",
        "facebook": """\
🔧 One command to start your entire AI system — Docker Compose!

`docker-compose up -d`

That's it. That one command starts:
✅ Database
✅ ERP system
✅ All automation services

Everything connected, everything ready.

We use this for our Gold Tier AI Employee. Odoo 17 ERP + PostgreSQL + automation — all running with one command! 🚀

If you're building multi-service AI systems, Docker Compose is your best friend.

#Docker #DockerCompose #AI #Automation #DevTips #AIEmployee"""
    },
    {
        "slug": "claude_ai_capabilities",
        "title": "Claude AI Capabilities Deep Dive",
        "linkedin": """\
🧠 I've been building with Claude AI for months. Here's what actually impresses me.

Most AI discussions focus on "can it pass a coding test?" That's the wrong question.

The right question: "Can it understand and act on complex, multi-step business workflows?"

After building our Gold Tier AI Employee with Claude, here's what stands out:

📋 INSTRUCTION FOLLOWING
Claude follows detailed, multi-step instructions reliably. Give it a 10-step process — it executes all 10.

🔍 CONTEXT AWARENESS
Claude understands context across a long conversation. It remembers decisions made 20 messages ago.

🛠️ TOOL USE (via MCP)
With MCP servers attached, Claude doesn't just suggest — it executes. Create invoices, post to social media, query databases.

📝 STRUCTURED OUTPUT
Ask Claude for JSON, YAML, markdown — you get exactly that, every time. Essential for automation pipelines.

🔄 SELF-CORRECTION
When Claude makes an error, you can describe what went wrong and it adjusts. No re-prompting from scratch.

🏢 BUSINESS CONTEXT
Claude understands business concepts natively — ERP workflows, financial reporting, customer communications.

The combination of all these makes Claude not just an assistant — but a genuine automation partner.

#ClaudeAI #AI #Anthropic #LLM #AIAutomation #BusinessAI""",
        "facebook": """\
🧠 What makes Claude AI different from other AI assistants?

After months of building our AI Employee system with Claude, here's what impressed me most:

✅ Follows complex multi-step instructions perfectly
✅ Remembers context across long conversations
✅ Uses tools via MCP to actually DO things (not just answer)
✅ Outputs perfect JSON/YAML/Markdown for automation
✅ Understands business workflows natively

Claude doesn't just chat — it BUILDS and ACTS.

That's why we chose it as the brain of our Gold Tier AI Employee system! 🤖

#ClaudeAI #AI #Anthropic #Automation #AIEmployee #BusinessAI"""
    },
    {
        "slug": "playwright_browser_automation",
        "title": "Playwright for Browser Automation",
        "linkedin": """\
🎭 Playwright changed how I think about browser automation.

I've used Selenium, Puppeteer, and Cypress. Playwright is in a different league.

Here's what makes it exceptional for AI-driven automation:

⚡ SPEED & RELIABILITY
Auto-waits for elements before interacting. No more `time.sleep(5)` everywhere. No more flaky tests.

🌐 MULTI-BROWSER
Chrome, Firefox, Safari — same API. Test and automate everywhere.

📸 SCREENSHOTS & TRACING
Built-in screenshot capability. When something breaks, you know exactly what the browser saw.

```python
page.screenshot(path="debug.png")  # instant visual debugging
```

🔍 POWERFUL SELECTORS
```python
# CSS, XPath, text, role — all supported
page.locator('div[role="button"]:has-text("Post")')
page.get_by_text("Submit", exact=True)
page.get_by_role("dialog").locator("button")
```

🕵️ ANTI-DETECTION
For legitimate automation (your own accounts):
```python
ctx.add_init_script(
  "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"
)
```

🎯 REAL EXAMPLE — Our AI Employee uses Playwright to:
• Post to LinkedIn automatically
• Post to Facebook pages
• Extract data from web dashboards
• Handle multi-step authentication flows

If you're building AI agents that interact with the web — Playwright is the tool.

#Playwright #BrowserAutomation #Python #AI #WebScraping #Automation""",
        "facebook": """\
🎭 The browser automation tool that powers our AI Employee — Playwright!

Our AI Employee automatically:
✅ Logs into LinkedIn and posts content
✅ Logs into Facebook and posts to our page
✅ Takes screenshots to verify everything worked
✅ Handles popups and modals automatically

All of this with Playwright + Python.

The best part? When something goes wrong, it saves a screenshot and you can see EXACTLY what happened! 📸

#Playwright #BrowserAutomation #Python #AI #Automation #TechTips"""
    },
    {
        "slug": "ai_employee_concept",
        "title": "The AI Employee Concept",
        "linkedin": """\
👔 What if your most reliable employee never slept, never got sick, and never forgot a task?

That's the AI Employee concept — and we've built one.

Our Gold Tier AI Employee runs 24/7 and handles:

📊 FINANCE & ERP
→ Odoo 17 ERP on Docker
→ Invoice generation on request
→ Financial report summaries

📱 SOCIAL MEDIA
→ Weekly posts to LinkedIn & Facebook
→ Topic rotation (AI, Docker, MCP, automation)
→ Session management & anti-detection

📋 REPORTING
→ Weekly CEO briefing every Sunday 8PM
→ Audit log of every action
→ Error recovery with fallback logic

🔧 TOOLS (via MCP)
→ 15+ tools connected to Claude
→ Direct AI-to-system integration
→ No manual copy-paste needed

The key insight: AI doesn't replace humans — it handles the REPEATABLE work so humans can focus on CREATIVE work.

An AI Employee doesn't need breaks. It doesn't miss deadlines. It doesn't forget to send the weekly report.

The future of operations is AI-first.

#AIEmployee #Automation #BusinessAI #Productivity #FutureOfWork #AI""",
        "facebook": """\
👔 What if you had an employee who worked 24/7 and never forgot anything?

That's exactly what we built — the Gold Tier AI Employee!

It automatically handles:
✅ Creating invoices in Odoo ERP
✅ Posting to LinkedIn & Facebook weekly
✅ Generating CEO briefings every Sunday
✅ Logging every action for audits
✅ Recovering from errors automatically

The AI doesn't replace people — it handles the repetitive stuff so you can focus on what matters! 🧠

Are you using AI to automate parts of your business? Tell me below! 👇

#AIEmployee #Automation #BusinessAI #GoldTier #AI #Innovation"""
    },
    {
        "slug": "agentic_ai",
        "title": "Agentic AI — AI That Acts, Not Just Answers",
        "linkedin": """\
🤖 Agentic AI is the biggest shift in AI since ChatGPT launched.

The difference:

❌ TRADITIONAL AI: You ask → AI answers → You act
✅ AGENTIC AI: You ask → AI plans → AI acts → AI reports back

Agentic AI can:
• Break complex tasks into sub-tasks
• Use tools to gather information
• Make decisions based on results
• Retry when something fails
• Complete multi-step workflows end-to-end

Real example from our system:

"Create an invoice for client ABC for $5,000 for consulting services, post a summary to LinkedIn, and log it in the audit trail."

Agentic Claude:
1. Calls `createInvoice` tool → Odoo creates invoice ✅
2. Calls `getInvoiceDetails` → fetches the data ✅
3. Calls `postToLinkedIn` → publishes the summary ✅
4. Calls `logAuditEvent` → records the action ✅

All in one prompt. Zero manual steps.

The key enablers:
📌 Tool use (MCP) — gives AI hands
📌 Long context — gives AI memory
📌 Reasoning — gives AI judgment

We are at the beginning of the agentic era. The AIs that just answer questions are already becoming obsolete.

#AgenticAI #AIAgents #MCP #Claude #Automation #FutureOfAI""",
        "facebook": """\
🤖 Agentic AI — the BIGGEST shift happening in tech right now!

Old AI: You ask a question, AI gives an answer, YOU do the work.

New Agentic AI: You describe a goal, AI breaks it down, AI DOES the work.

Example with our AI Employee:
"Create an invoice for $5,000 and post a summary to LinkedIn"

Result:
✅ Invoice created in Odoo ERP
✅ Post published on LinkedIn
✅ Everything logged in the audit trail

ONE instruction. Everything done. 🚀

This is agentic AI — and it's changing everything!

#AgenticAI #AI #Automation #Claude #Innovation #FutureOfWork"""
    },
    {
        "slug": "python_automation",
        "title": "Python for AI Automation",
        "linkedin": """\
🐍 Python is still the best language for AI automation. Here's why I stopped questioning it.

I've tried Node.js, Go, and even Rust for automation tasks. I keep coming back to Python.

For AI/automation specifically, the ecosystem is unmatched:

🤖 AI & LLM LIBRARIES
```
anthropic     → Claude API
openai        → GPT API
transformers  → HuggingFace models
langchain     → LLM orchestration
```

🌐 WEB AUTOMATION
```
playwright    → Modern browser automation
requests      → HTTP requests
beautifulsoup → HTML parsing
```

📊 DATA PROCESSING
```
pandas        → Data manipulation
polars        → Fast data processing
pydantic      → Data validation
```

⚙️ WORKFLOW & SCHEDULING
```
schedule      → Simple task scheduling
celery        → Distributed task queue
apscheduler   → Advanced scheduling
```

🔌 INTEGRATIONS
```
xmlrpc        → Odoo/ERP integration
boto3         → AWS services
google-cloud  → GCP services
```

The real advantage: prototyping speed.

I can go from idea to working prototype in an afternoon with Python. That speed compounds over months and years.

For our AI Employee system: 100% Python for automation, 100% Node.js for MCP servers (TypeScript SDK), 100% Docker for deployment.

Each tool in its sweet spot.

#Python #AI #Automation #Programming #DeveloperTools""",
        "facebook": """\
🐍 Why Python is still the #1 language for AI automation in 2026!

For our Gold Tier AI Employee, we use Python for:
✅ Browser automation (Playwright)
✅ Scheduling and task management
✅ ERP integration (Odoo XML-RPC)
✅ Audit logging
✅ Error recovery

The AI/automation ecosystem in Python is just unbeatable!

What's your go-to language for automation? 👇

#Python #AI #Automation #Programming #Tech #AIEmployee"""
    },
    {
        "slug": "odoo_ai_integration",
        "title": "Odoo ERP + AI Integration",
        "linkedin": """\
📊 Integrating AI with Odoo ERP unlocked capabilities I didn't think were possible.

Odoo 17 is already a powerful ERP. Add AI via MCP and it becomes something entirely different.

Here's how our integration works:

🔌 CONNECTION LAYER
```javascript
// MCP Server connects Claude to Odoo via XML-RPC
const client = new OdooClient({
  url: 'http://localhost:8069',
  db: 'gold_employee',
  username: 'admin',
  password: process.env.ODOO_PASSWORD
});
```

🛠️ AI-CALLABLE TOOLS
```
createInvoice(customer, amount, description)
  → Creates draft invoice in Odoo
  → Returns invoice ID and PDF link

getInvoiceList(limit, state)
  → Returns recent invoices with status
  → Supports filtering by draft/posted/paid

getCustomerList()
  → Returns all customers with balances
```

📋 REAL USE CASES
• "Create an invoice for TechCorp for $12,000 for API development services"
• "Show me all unpaid invoices over $5,000"
• "What's our total revenue this month?"

The AI handles the natural language. Odoo handles the data. MCP connects them.

No more switching between chat and ERP. No more copying data manually.

Result: Finance tasks that used to take 10 minutes now take 10 seconds.

#Odoo #ERP #AI #MCP #BusinessAutomation #Finance""",
        "facebook": """\
📊 What happens when you connect AI to your ERP system?

We connected Claude AI to Odoo 17 ERP via MCP, and now:

✅ "Create invoice for $5,000" → Invoice created instantly
✅ "Show unpaid invoices" → List appears immediately
✅ "Revenue this month?" → Answer in seconds

No more manually navigating the ERP!
No more copy-pasting data!

The AI understands what you need, Odoo stores the data, and MCP connects them. 🔌

This is the future of business operations! 🚀

#Odoo #ERP #AI #Automation #Business #Innovation"""
    },
    {
        "slug": "mcp_server_build",
        "title": "Building Your First MCP Server",
        "linkedin": """\
🔨 How to build your first MCP server in under 30 minutes.

MCP (Model Context Protocol) lets Claude use custom tools. Here's the minimal setup:

```typescript
// server.ts
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";

const server = new Server(
  { name: "my-tools", version: "1.0.0" },
  { capabilities: { tools: {} } }
);

// Define your tool
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [{
    name: "get_weather",
    description: "Get current weather for a city",
    inputSchema: {
      type: "object",
      properties: {
        city: { type: "string", description: "City name" }
      },
      required: ["city"]
    }
  }]
}));

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  if (request.params.name === "get_weather") {
    const city = request.params.arguments?.city;
    // Your logic here
    return { content: [{ type: "text", text: `Weather in ${city}: Sunny, 22°C` }] };
  }
});

// Start server
const transport = new StdioServerTransport();
await server.connect(transport);
```

Register with Claude Code:
```bash
claude mcp add my-tools -- node dist/server.js
```

That's it. Claude can now call `get_weather` as a tool.

The pattern scales to any tool: database queries, API calls, file operations, browser automation — anything your backend can do, Claude can now do through conversation.

#MCP #Claude #TypeScript #AI #DeveloperGuide #BuildInPublic""",
        "facebook": """\
🔨 Built your first MCP server? It's easier than you think!

MCP (Model Context Protocol) lets you give Claude AI custom tools. Here's the idea:

1. Write a server that defines "tools" (functions)
2. Register it with Claude Code
3. Claude can now CALL those tools!

Example tools we built:
✅ createInvoice → Creates invoice in Odoo
✅ postToLinkedIn → Posts to LinkedIn
✅ logAuditEvent → Saves to audit log

Once connected, you just tell Claude what you need — it picks the right tool automatically!

#MCP #Claude #AI #Developer #BuildInPublic #Innovation"""
    },
    {
        "slug": "audit_logging_ai",
        "title": "Audit Logging in AI Systems",
        "linkedin": """\
📋 The most underrated requirement for production AI systems: audit logging.

When AI takes actions in your business, you need to know:
• What action was taken
• When it was taken
• What triggered it
• What the result was
• What failed (and why)

In our Gold Tier AI Employee, every action gets logged:

```python
def log_event(event_type: str, details: str):
    log_file = LOG_DIR / f"audit_{date.today()}.md"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f'''
## [{timestamp}] {event_type}

{details}

---
'''
    with open(log_file, "a") as f:
        f.write(entry)
```

What we log:
✅ Every invoice created (customer, amount, invoice ID)
✅ Every social media post (platform, content snippet, success/failure)
✅ Every CEO briefing generated
✅ Every error and its recovery action
✅ Every MCP tool call made by Claude

Why this matters:
• Compliance — you can prove what the AI did
• Debugging — you can see exactly where things went wrong
• Trust — management can review AI actions weekly
• Improvement — patterns in errors guide system improvements

AI without audit trails is a black box. AI with audit trails is a trustworthy team member.

#AuditLogging #AI #AIGovernance #Compliance #ProductionAI #EnterpriseAI""",
        "facebook": """\
📋 If your AI is taking actions, you NEED audit logging!

In our Gold Tier AI Employee, every single action is logged:
✅ Invoice created → logged with amount and client
✅ Post published → logged with platform and content
✅ CEO briefing generated → logged with timestamp
✅ Error occurred → logged with recovery action

Why? Because when AI acts on your behalf, you need to know EXACTLY what it did!

Audit logs = Trust in AI systems 🔍

Does your AI system keep an audit trail? #AI #AuditLog #AIGovernance #Trust #Business"""
    },
    {
        "slug": "error_recovery_ai",
        "title": "Self-Healing AI Systems",
        "linkedin": """\
🔄 The difference between a fragile AI demo and a production AI system: error recovery.

Most AI automation demos look amazing. Then they hit production and break on the first edge case.

The solution: build error recovery from the start.

Our approach in the Gold Tier AI Employee:

```python
def safe_run(func, source_name: str, fallback=None):
    try:
        return func()
    except Exception as e:
        log_error(source_name, str(e), "fallback executed")
        if fallback:
            try:
                return fallback()
            except Exception as fe:
                log_error(source_name, str(fe), "fallback also failed")
        return None

# Usage
result = safe_run(
    func=lambda: post_to_linkedin(message),
    source_name="LinkedInPoster",
    fallback=lambda: queue_for_manual_review(message)
)
```

Recovery patterns we use:
🔁 RETRY — Transient failures (network timeouts, rate limits)
📥 QUEUE — Store failed tasks for retry on next run
📢 ALERT — Notify via audit log for manual review
🔄 FALLBACK — Alternative method if primary fails
⏭️ SKIP & CONTINUE — Don't let one failure stop the whole pipeline

The result: our AI Employee runs Sunday to Sunday without manual intervention. When something breaks, it logs it, recovers, and keeps going.

Production AI systems need to be designed to fail gracefully.

#ErrorRecovery #AI #ResilienceEngineering #ProductionAI #SoftwareArchitecture""",
        "facebook": """\
🔄 Building an AI that fixes itself when things go wrong!

Our Gold Tier AI Employee uses "error recovery" — when something fails, it:
1. Logs the error with details
2. Tries a fallback approach
3. If that fails too, queues it for manual review
4. Continues with the rest of the tasks

No crashes. No silent failures. No missed posts!

The AI keeps running even when individual steps break. That's what makes it truly autonomous! 💪

#AI #Automation #ErrorRecovery #SelfHealing #AIEmployee #Business"""
    },
    {
        "slug": "ai_weekly_briefings",
        "title": "Automated Weekly CEO Briefings",
        "linkedin": """\
📊 Every Sunday at 8PM, our AI generates a CEO briefing automatically. Here's how.

The briefing covers:
• Invoices created this week
• Social media posts published
• Errors encountered and recovered
• System health summary
• Next week's scheduled actions

The generation process:

1. COLLECT — Scan audit logs from the past 7 days
2. PARSE — Extract events by category (finance, social, errors)
3. SUMMARIZE — Claude writes a professional summary
4. FORMAT — Output as structured Markdown
5. SAVE — Write to CEO_Briefings/ folder

Sample output:
```markdown
# CEO Briefing — Week of 2026-03-09

## Financial Activity
- 3 invoices created: $14,500 total
- 0 payment failures

## Social Media
- LinkedIn: 1 post published (AI automation topic)
- Facebook: 1 post published (same content)

## System Health
- 0 critical errors
- 1 recovered error (LinkedIn session refresh)

## Next Week
- Weekly AI post: Docker Compose topic
- Scheduled reports: Monday morning
```

Total time to generate: ~8 seconds.
Time saved vs manual preparation: ~45 minutes per week.

At 52 weeks a year, that's 39 hours saved per year — from one automated script.

#CEO #Automation #AI #BusinessIntelligence #Reporting #Productivity""",
        "facebook": """\
📊 Every Sunday at 8PM, our AI writes the CEO's weekly briefing!

What it covers:
✅ Invoices created this week + total value
✅ Social media posts published
✅ Any errors and how they were recovered
✅ System health summary
✅ Next week's planned actions

Time to generate: ~8 seconds ⚡
Time saved vs doing it manually: ~45 minutes

52 weeks × 45 minutes = 39 HOURS saved per year — just from this one automation!

That's the power of an AI Employee. 🤖

#Automation #AI #CEO #Productivity #BusinessAI #GoldTier"""
    },
    {
        "slug": "prompt_engineering",
        "title": "Prompt Engineering for Business AI",
        "linkedin": """\
✍️ After months of building AI business systems, here are the prompt engineering patterns that actually work.

Most advice online is about creative prompting. This is about RELIABLE prompting for automation.

🎯 RULE 1: BE SPECIFIC ABOUT OUTPUT FORMAT
Bad: "Summarize this report"
Good: "Summarize this report as a JSON object with keys: summary (string), key_metrics (list), action_items (list)"

🔢 RULE 2: NUMBER YOUR REQUIREMENTS
Bad: "Create an invoice, then email it, then log it"
Good: "Complete these steps in order:
1. Create invoice using createInvoice tool
2. Send confirmation email using sendEmail tool
3. Log the action using logAuditEvent tool
Return the invoice ID when complete."

🚨 RULE 3: DEFINE FAILURE BEHAVIOR
Bad: "Post this to LinkedIn"
Good: "Post this to LinkedIn. If posting fails, log the error with logAuditEvent and return {success: false, reason: 'posting failed'}. Do not retry."

🔒 RULE 4: SET BOUNDARIES EXPLICITLY
Bad: "Manage our social media"
Good: "Only post content that I provide. Never generate or modify post content. If content is missing, return an error."

✅ RULE 5: INCLUDE VERIFICATION STEPS
Bad: "Create the invoice"
Good: "Create the invoice and verify it was created by calling getInvoice with the returned ID. Confirm the amount and customer name match."

Reliable AI automation = reliable prompts.

#PromptEngineering #AI #Claude #BusinessAI #Automation #AIBestPractices""",
        "facebook": """\
✍️ The 5 prompt engineering rules we use for our AI Employee!

1️⃣ Be specific about output format (ask for JSON when you need JSON)
2️⃣ Number your requirements (Step 1, Step 2, Step 3...)
3️⃣ Define what to do on failure (log it, don't retry, report back)
4️⃣ Set boundaries (only do what I say, nothing extra)
5️⃣ Ask for verification (confirm the action actually worked)

These 5 rules turned our AI from "usually works" to "reliably works" in production! 💪

#PromptEngineering #AI #Claude #Automation #TechTips #Business"""
    },
    {
        "slug": "windows_task_scheduler_ai",
        "title": "Windows Task Scheduler for AI Automation",
        "linkedin": """\
⏰ Running AI automation on Windows without a server — Task Scheduler is underrated.

For our Gold Tier AI Employee running on Windows/WSL2, we use Windows Task Scheduler for all scheduled jobs. No cron, no cloud, no extra infrastructure.

Setup via PowerShell:

```powershell
$action = New-ScheduledTaskAction `
    -Execute "wsl.exe" `
    -Argument "-e bash -c 'DISPLAY=:0 python3 /path/to/script.py >> /tmp/ai.log 2>&1'"

$trigger = New-ScheduledTaskTrigger `
    -Weekly `
    -DaysOfWeek Sunday `
    -At "8:00PM"

Register-ScheduledTask `
    -TaskName "WeeklyAIPost" `
    -Action $action `
    -Trigger $trigger `
    -RunLevel Highest
```

Our scheduled jobs:
• 🕗 Every Sunday 8PM — Weekly social media post (LinkedIn + Facebook)
• 🕗 Every Sunday 8PM — CEO weekly briefing
• 🕗 Every day 9AM — Check for any pending scheduled posts
• 🕗 Every day 7AM — System health check

Key tips:
✅ Use `-RunLevel Highest` for admin access
✅ Redirect output to a log file for debugging
✅ Set `DISPLAY=:0` for WSLg browser automation
✅ Use full absolute paths (relative paths fail in Task Scheduler)

Total cost: $0. Total infrastructure: your existing Windows machine.

For small-to-medium AI systems, Task Scheduler is all you need.

#Windows #TaskScheduler #WSL #Automation #AI #DevOps""",
        "facebook": """\
⏰ Running AI automation on your Windows machine — no server needed!

We use Windows Task Scheduler to run our AI Employee automatically:

🤖 Every Sunday 8PM:
  → Weekly social media post published
  → CEO briefing generated

🤖 Every day 9AM:
  → Check for pending scheduled posts

All running on our regular Windows machine via WSL2 — no cloud server needed!

Total extra cost: $0 💰

Sometimes the simplest solution is the best one! 😄

#Windows #Automation #AI #WSL #TaskScheduler #AIEmployee"""
    },
]


# ── State management ────────────────────────────────────────────────────────

def load_state() -> dict:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"next_index": 0, "history": []}


def save_state(state: dict):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2))


def audit(msg: str):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log = LOG_DIR / f"audit_{date.today()}.md"
    ts  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log, "a") as f:
        f.write(f"## [{ts}] WEEKLY_AI_POST\n\n{msg}\n\n---\n\n")


# ── Main ────────────────────────────────────────────────────────────────────

def run(dry_run: bool = False):
    print(f"\n=== Weekly AI Poster — {datetime.now().strftime('%Y-%m-%d %H:%M')} ===\n")

    state = load_state()
    idx   = state["next_index"] % len(TOPICS)
    topic = TOPICS[idx]

    print(f"Topic #{idx + 1}/{len(TOPICS)}: {topic['title']}")
    print(f"Slug: {topic['slug']}\n")

    if dry_run:
        print("── LinkedIn post preview ──────────────────────")
        print(topic["linkedin"])
        print("\n── Facebook post preview ──────────────────────")
        print(topic["facebook"])
        print("\n[DRY RUN] Nothing posted.")
        return

    # ── Post to LinkedIn ────────────────────────────────────────────────────
    print("[1/2] Posting to LinkedIn...")
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from linkedin_bot import post_to_linkedin
        ok_li, msg_li = post_to_linkedin(topic["linkedin"])
        if ok_li:
            print(f"  ✅ LinkedIn: {msg_li}")
        else:
            print(f"  ❌ LinkedIn: {msg_li}")
    except Exception as e:
        ok_li  = False
        msg_li = str(e)
        print(f"  ❌ LinkedIn exception: {e}")

    # ── Post to Facebook ────────────────────────────────────────────────────
    print("[2/2] Posting to Facebook...")
    try:
        from facebook_bot import post_to_facebook
        env_file = VAULT / "MCP_Servers" / "linkedin-mcp" / ".env"
        page_id  = ""
        if env_file.exists():
            for line in env_file.read_text().splitlines():
                if line.strip().startswith("FACEBOOK_PAGE_ID"):
                    page_id = line.split("=", 1)[1].strip()
                    break
        if not page_id:
            page_id = "61580726393195"  # fallback
        ok_fb, msg_fb = post_to_facebook(topic["facebook"], page_id=page_id)
        if ok_fb:
            print(f"  ✅ Facebook: {msg_fb}")
        else:
            print(f"  ❌ Facebook: {msg_fb}")
    except Exception as e:
        ok_fb  = False
        msg_fb = str(e)
        print(f"  ❌ Facebook exception: {e}")

    # ── Update state ─────────────────────────────────────────────────────────
    state["history"].append({
        "date":     str(date.today()),
        "index":    idx,
        "slug":     topic["slug"],
        "title":    topic["title"],
        "linkedin": ok_li,
        "facebook": ok_fb,
    })
    state["next_index"] = idx + 1
    save_state(state)

    # ── Audit log ────────────────────────────────────────────────────────────
    audit(
        f"Topic: {topic['title']}\n"
        f"LinkedIn: {'✅' if ok_li else '❌'} {msg_li}\n"
        f"Facebook: {'✅' if ok_fb else '❌'} {msg_fb}"
    )

    print(f"\n── Summary ───────────────────────────────────────")
    print(f"  LinkedIn : {'✅ Published' if ok_li else '❌ Failed'}")
    print(f"  Facebook : {'✅ Published' if ok_fb else '❌ Failed'}")
    print(f"  Next week: Topic #{(idx + 2)}/{len(TOPICS)} — "
          f"{TOPICS[(idx + 1) % len(TOPICS)]['title']}")
    print(f"──────────────────────────────────────────────────\n")


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv or "-d" in sys.argv
    run(dry_run=dry)
