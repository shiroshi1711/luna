# Luna 

### LLM-Powered Personal Knowledge Management Assistant

Luna is an AI-powered personal knowledge management assistant built with Python, Google Gemini, Telegram, and Obsidian.

It allows users to interact with their Obsidian vault through natural-language conversations on Telegram. Using Gemini's function-calling capabilities, Luna can interpret user requests, select available tools, retrieve Markdown notes, and prepare knowledge-base modifications for user approval.

The project explores how Large Language Models (LLMs) can interact with external tools to create a practical, user-controlled knowledge management workflow.

---

## Features

### AI-Powered Interaction
- Natural-language interaction through Telegram.
- Google Gemini integration for language understanding and response generation.
- Function calling for connecting the LLM with Python tools.
- Conversation history for maintaining conversational context.

### Obsidian Integration
- Reads Markdown notes from an Obsidian vault.
- Uses the vault as the primary knowledge source.
- Supports note paths relative to the configured vault directory.
- Validates file paths to prevent unauthorized access outside the vault.

### Knowledge Management
Luna provides tools for preparing knowledge-base modifications:

- Create new Markdown notes.
- Edit existing notes by replacing specific text.
- Append content to existing notes.
- Prepare deletion of entire notes.

### User-Controlled Changes
Luna does not directly modify the vault when proposing changes.

Instead:
1. The user requests a modification.
2. Gemini selects the appropriate tool.
3. Luna prepares the proposed change.
4. The user receives an approval request.
5. The change is applied only after approval.

This approach keeps the user in control of their knowledge base.

### Security and Access Control
- Telegram user authentication through middleware.
- Restricted access to authorized Telegram users.
- Validation of Markdown file paths.
- Protection against path traversal.
- File-size and content validation.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Google Gemini API | LLM and function calling |
| Google Gen AI SDK | Gemini API integration |
| aiogram | Telegram bot framework |
| Obsidian | Knowledge management and Markdown storage |
| SQLite | Conversation history and operational records |
| Pydantic Settings | Application configuration |
| asyncio | Asynchronous execution |

---

## Architecture

Luna follows a modular architecture that separates language-model interaction, agent orchestration, tool execution, and storage.

```text
                  USER
                   |
                   v
                TELEGRAM
                   |
                   v
             TELEGRAM BOT
                   |
                   v
              AGENT LOOP
                   |
                   v
             GOOGLE GEMINI
                   |
            Function Calling
                   |
                   v
              TOOL REGISTRY
                   |
          +--------+--------+
          |        |        |
          v        v        v
        READ    CREATE    MODIFY
        NOTE     NOTE      NOTE
          |        |        |
          +--------+--------+
                   |
                   v
             OBSIDIAN VAULT
                   |
                   v
             TOOL RESULTS
                   |
                   v
                GEMINI
                   |
                   v
             TELEGRAM REPLY
```

### Main Components

- **Bot Layer:** Handles Telegram messages, authentication, and user interaction.
- **LLM Provider:** Connects the application to Google Gemini.
- **Agent Layer:** Manages function calling, tool execution, and response generation.
- **Tool Registry:** Defines the Python functions available to the LLM.
- **Tools Layer:** Handles Obsidian note reading and proposed file modifications.
- **Storage Layer:** Maintains conversation history and pending change records.
- **Configuration Layer:** Manages environment variables and application settings.

---

## Project Structure

```text
Luna/
│
├── app/
│   ├── agent/
│   │   ├── loop.py
│   │   └── tool_registry.py
│   │
│   ├── bot/
│   │   ├── handlers.py
│   │   └── middleware.py
│   │
│   ├── config/
│   │   └── settings.py
│   │
│   ├── llm/
│   │   └── gemini_provider.py
│   │
│   ├── storage/
│   │   ├── database.py
│   │   └── memory.py
│   │
│   └── tools/
│       ├── read.py
│       └── write.py
│
├── main.py
├── requirements.txt
├── .env
└── .gitignore
```

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or newer
- A Telegram Bot Token from [BotFather](https://t.me/BotFather)
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/)
- An existing Obsidian vault

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/luna.git
cd luna
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
ALLOWED_TELEGRAM_USER_ID=your_telegram_user_id

VAULT_PATH=/absolute/path/to/your/obsidian/vault

LLM_PROVIDER=gemini
LLM_API_KEY=your_gemini_api_key
LLM_MODEL=your_gemini_model_id
```

Replace the example values with your actual configuration.

**Important:** Never commit your `.env` file or expose your API keys and Telegram credentials.

### 5. Run Luna

```bash
python main.py
```

Once started, Luna will connect to Telegram and wait for authorized user messages.

---

## Current AI Architecture

Luna uses Google Gemini's function-calling capabilities.

The model does not directly execute Python functions or access the filesystem.

Instead, the workflow is:

1. Gemini interprets the user's request.
2. Gemini selects an available function.
3. The agent receives the function name and arguments.
4. The Python backend validates and executes the requested tool.
5. The tool result is returned to Gemini.
6. Gemini generates a natural-language response.

Tool execution is managed by the Python application, allowing the backend to enforce execution limits, validate arguments, and control consequential file operations.

---

## Future Development

Luna currently uses direct Markdown file access for its knowledge-management workflow.

Since the initial Obsidian vault is still empty, advanced retrieval infrastructure is intentionally deferred.

Planned improvements include:

### Retrieval-Augmented Generation (RAG)
- Document chunking.
- Text embeddings.
- Semantic search.
- Hybrid keyword and semantic retrieval.
- Context-aware retrieval across multiple notes.

### Knowledge Intelligence
- Improved knowledge discovery.
- Better contextual question answering.
- Cross-note information retrieval.
- Source-grounded answers.
- Detection of missing or conflicting information.

### Advanced Agent Capabilities
- More sophisticated multi-step workflows.
- Automated vault organization proposals.
- Improved knowledge maintenance.
- Expanded tool capabilities.

These features are planned and are not represented as currently implemented functionality.

---

## Project Goals

Luna aims to explore the development of an LLM-powered knowledge management system that:

- Connects language models to external tools.
- Makes personal knowledge bases accessible through natural language.
- Automates repetitive knowledge-management operations.
- Maintains user control over changes to stored information.
- Provides a modular foundation for future retrieval and agent capabilities.

---

##  Project Status

**Active Development**

The current implementation focuses on Telegram integration, Gemini-powered agent orchestration, Obsidian Markdown access, and approval-based note modifications.

Advanced retrieval capabilities, including RAG and semantic search, are planned for future development.


## Author

Novia F Malia

Developed as a personal software engineering project exploring Large Language Models, AI agents, function calling, and personal knowledge management.