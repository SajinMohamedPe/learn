# =============================================================================
# FILE: agent.py
# PURPOSE:
#   Demonstrates ADK's multi-agent advantages using a SequentialAgent pipeline.
#   Four specialist agents work in sequence — each does one job and passes its
#   output to the next via ADK's session state. No manual routing code needed.
#
#   Pipeline:
#     design_agent → html_agent → css_agent → assembler_agent
# =============================================================================

import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from google.adk.agents import LlmAgent, SequentialAgent
from tools.file_writer_tool import write_to_file

MODEL = "gemini-2.5-flash"  # You can swap in any model you like here.

# -----------------------------------------------------------------------------
# STEP 1: Design Agent
# Decides the visual plan before any code is written.
#
# ADK FEATURE — output_key:
#   The agent's text response is automatically saved to session.state["design_plan"].
#   Subsequent agents can reference it with {design_plan} in their instructions.
# -----------------------------------------------------------------------------
design_agent = LlmAgent(
    name="design_agent",
    model=MODEL,
    description="Decides the visual design plan for the website.",
    instruction="""
You are a UI/UX designer. The user wants to build a website.

Produce a concise design plan covering:
1. Color scheme (primary, secondary, accent hex codes)
2. Layout sections to include (e.g. hero, features, testimonials, footer)
3. Typography style (modern / classic / playful)
4. Overall tone (e.g. corporate, startup, personal blog)

Be specific with hex codes and section names. A developer will implement this exactly.
Output only the design plan — no extra commentary.
""",
    # ADK saves this agent's output into session state under this key.
    # The next agents reference it as {design_plan} in their instructions.
    output_key="design_plan",
)

# -----------------------------------------------------------------------------
# STEP 2: HTML Agent
# Builds the semantic HTML structure based on the design plan.
#
# ADK FEATURE — session state template variable:
#   {design_plan} is replaced at runtime with what design_agent wrote above.
#   ADK does this substitution automatically — no code needed to pass it manually.
# -----------------------------------------------------------------------------
html_agent = LlmAgent(
    name="html_agent",
    model=MODEL,
    description="Writes the HTML structure of the website.",
    instruction="""
You are an expert HTML developer. Using this design plan:

{design_plan}

Write the HTML structure of the website following these rules:
- Use semantic HTML5 tags (header, main, section, footer, nav)
- Include realistic placeholder content that fits the website's purpose
- Use class names that reflect the design (e.g. .hero, .features-grid)
- Do NOT include any <style> or <script> tags — CSS is handled separately
- Do NOT include a <!DOCTYPE> or <html>/<head>/<body> wrapper — just the inner sections

Output only the raw HTML, no explanation.
""",
    output_key="html_content",
)

# -----------------------------------------------------------------------------
# STEP 3: CSS Agent
# Writes styles that implement the design plan's colors and layout.
#
# ADK FEATURE — same {design_plan} is reused here from session state.
#   Both html_agent and css_agent read from the same design_plan without
#   either of them needing to call each other directly.
# -----------------------------------------------------------------------------
css_agent = LlmAgent(
    name="css_agent",
    model=MODEL,
    description="Writes CSS styles that implement the design plan.",
    instruction="""
You are an expert CSS developer. Using this design plan:

{design_plan}

Write clean CSS that implements the design exactly. Rules:
- Use CSS custom properties (variables) for the color scheme at :root
- Use flexbox or CSS grid for layout
- Include a Google Fonts import if the typography calls for it
- Add smooth hover transitions on buttons and links
- Include one mobile breakpoint (@media max-width: 768px)

Output only the raw CSS, no explanation.
""",
    output_key="css_content",
)


html_reviewer_agent = LlmAgent(
    name="html_reviewer_agent",
    model=MODEL,
    description="Reviews and fixes the HTML structure against the design plan.",
    instruction="""
You are a senior HTML developer doing a code review.

DESIGN PLAN:
{design_plan}

HTML TO REVIEW:
{html_content}

Check for these issues:
1. Are all sections from the design plan present (e.g. hero, features, footer)?
2. Are semantic HTML5 tags used correctly (header, main, section, nav, footer)?
3. Do class names clearly reflect their purpose (e.g. .hero, .features-grid)?
4. Is there any inline style or <style> tag that should not be here?

Fix any issues you find and output the corrected HTML.
Output only the raw HTML — no explanation, no markdown fences.
""",
    output_key="html_content",  # overwrites the original with the reviewed version
)


css_reviewer_agent = LlmAgent(
    name="css_reviewer_agent",
    model=MODEL,
    description="Reviews and fixes the CSS against the design plan.",
    instruction="""
You are a senior CSS developer doing a code review.

DESIGN PLAN:
{design_plan}

CSS TO REVIEW:
{css_content}

Check for these issues:
1. Do the CSS color values match the hex codes specified in the design plan?
2. Are CSS custom properties defined at :root for the color scheme?
3. Is there a mobile breakpoint (@media max-width: 768px)?
4. Are there hover transitions on buttons and links?
5. Are there any class names missing that are referenced in this HTML?

HTML (for cross-referencing class names only):
{html_content}

Fix any issues you find and output the corrected CSS.
Output only the raw CSS — no explanation, no markdown fences.
""",
    output_key="css_content",  # overwrites the original with the reviewed version
)


# -----------------------------------------------------------------------------
# STEP 4: Assembler Agent
# Merges HTML + CSS into one self-contained file and saves it.
#
# ADK FEATURE — this is the only agent that needs a tool.
#   In a single-agent design, every agent would need access to all tools.
#   Here, tools are scoped to only the agent that actually uses them.
# -----------------------------------------------------------------------------
assembler_agent = LlmAgent(
    name="assembler_agent",
    model=MODEL,
    description="Combines HTML and CSS into a single file and saves it.",
    instruction="""
You are a frontend developer. Combine the HTML and CSS below into one
self-contained HTML file by embedding the CSS inside a <style> tag in the <head>.

Wrap everything in a proper HTML5 document structure:
<!DOCTYPE html><html lang="en"><head>...</head><body>...</body></html>

HTML sections:
{html_content}

CSS:
{css_content}

Once assembled, call the write_to_file tool with the complete HTML string as the argument.
""",
    tools=[write_to_file],
    output_key="final_html",
)


# -----------------------------------------------------------------------------
# ROOT AGENT: SequentialAgent
#
# ADK FEATURE — SequentialAgent:
#   Runs sub_agents in order automatically. No if/else routing, no manual
#   "pass output A to agent B" code. ADK handles the pipeline and state.
#   Compare this to LangGraph where you define nodes + edges manually,
#   or raw API calls where you'd write the loop yourself.
# -----------------------------------------------------------------------------
root_agent = SequentialAgent(
    name="website_builder",
    description=(
        "Builds a complete website by coordinating six specialist agents: "
        "design → HTML → CSS → HTML Review → CSS Review → assembly. Each agent has one responsibility."
    ),
    sub_agents=[design_agent, html_agent, css_agent, html_reviewer_agent, css_reviewer_agent, assembler_agent],
)
