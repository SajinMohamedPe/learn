# GoogleADKSample — Multi-Agent Website Builder

This project demonstrates Google ADK's multi-agent capabilities using a `SequentialAgent` pipeline. Four specialist agents work in sequence — design, HTML, CSS, and assembly — each passing their output to the next via ADK's session state. No manual routing code required.

## Run

```bash
uv venv
source .venv/bin/activate
uv sync --all-groups
adk web ./agents
```

---

## 📦 Features

- ✅ Gemini-powered LLM agent using Google ADK
- ✅ Takes natural language queries like “Create a landing page with a red button”
- ✅ Generates clean, complete HTML pages with inline CSS/JS
- ✅ Saves output as a timestamped `.html` file
- ✅ Easily extendable with sub-agents and more tools

---

## 📂 Project Structure

```text
version_1_website_builder_simple
├── website_builder_simple/        # Main agent
│   ├── agent.py
│   ├── __init__.py
│   ├── instructions.txt
│   └── description.txt
├── tools/
│   ├── __init__.py
│   └── file_writer_tool.py        # Tool to write HTML files
├── utils/
│   ├── __init__.py
│   └── file_loader.py             # Utility for reading prompt files
├── output/                        # Auto-generated folder with HTML outputs
└── __init__.py                    # Exposes `root_agent` to ADK
```

---

## 🚀 Quickstart

### 1. Clone the Repo

```bash
git clone https://github.com/theailanguage/adk_samples.git
```

### 2. Set Up Python Environment
Required - Python 3.11+, uv, vs code and git
```bash
cd adk_samples/version_1_website_builder_simple
uv venv
source .venv/bin/activate  # or .venv\Scripts\activate.bat on Windows
uv sync --all-groups
```

### 3. Add Your API Key

Create a `.env` file in the project root inside version_1_website_builder_simple:

```env
GOOGLE_API_KEY=your-google-api-key
GOOGLE_GENAI_USE_VERTEXAI=FALSE
```

You can get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey).

---

### 4. Run the Agent UI

```bash
cd adk_samples/version_1_website_builder_simple
adk web ./agents
```

Then open `http://localhost:8000` in your browser and select `website_builder_simple` from the agents list.

---
### **Four Ways to Run Your ADK Agent**

| S.No. | Method & Command | Description | When to Use |
|------:|------------------|-------------|-------------|
| 1 | **ADK Web**  <br>`adk web ./agents` | - Launches a browser-based UI | - Ideal for debugging or quick demos |
| 2 | **ADK API Server** <br>`adk api_server ./agents` | - Starts an HTTP API server | - Useful for REST API-based automation. |
| 3 | **Programmatic Python Script** <br>`uv run python3 -m agent_runner` | - Fully code-driven interaction using Python and the ADK SDK | - Ideal for building your own CLI tools or backend pipelines |
| 4 | **ADK CLI Run** <br>`adk run agents/root_website_builder` | - Command-line way to run a specific agent directly | - Great for quick runs or testing |

---

## 💬 Example Prompt

```
Create a webpage with a pink background and a green heading that says Hello ADK! Write this to an output file using tht tool.
```

This will generate a complete `.html` file in the `output/` folder.

---

## 🧠 How It Works

- The agent loads instructions from `instructions.txt`
- When you type a prompt, the agent generates the HTML
- It uses the `write_to_file` tool to save it
- Output file: `output/240610_132455_generated_page.html`

---

## Key ADK Features Visible in the Code

### Three Core ADK Concepts

- **`SequentialAgent`** — the pipeline runs with zero routing code. No `if/else`, no manual "pass this to the next agent."
- **`output_key`** — each `LlmAgent` saves its response to session state with one line: `output_key="design_plan"`. That's it.
- **`{variable}` in instructions** — `html_agent` reads `{design_plan}` and `css_agent` reads `{design_plan}` automatically. ADK substitutes it at runtime.

### Practical Benefits

- `write_to_file` tool is only given to `assembler_agent` — not every agent. In a single-agent design you'd have to give every tool to the one agent and trust it not to misuse them.
- Each agent is small, focused, and testable independently.
- Adding a 6th agent (e.g. a `review_agent` that checks accessibility) is one line: add it to `sub_agents`.
- Run with `python agent_runner.py` — you'll see 6 separate `event.author` values in the logs showing each agent firing in sequence.

---

## 🛠️ Extending the Project

You can easily:
- Add sub-agents (e.g. requirement writer, layout planner)
- Add new tools (e.g. browser launcher, image fetcher)
- Support more output formats (e.g. React, Tailwind)

---

## 📜 License

This repository is licensed under the **GNU General Public License v3.0**.
See the [LICENSE](./LICENSE) file for full details.

---

Happy building with ADK! 🛠