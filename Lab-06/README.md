# PUSL 3205 – Large Language Models and Generative AI

## Lab 6: Building a Tool-Using AI Agent with Ollama

This project implements Parts A–E and the Intelligent University Assistant exercise. It uses local Ollama models, LangChain tool calling, SQLite, vector-based retrieval, Google Workspace APIs and n8n.

## 1. Project structure

| File or directory | Purpose |
|---|---|
| `calculator_agent.py` | Part A: initial Windows calculator agent |
| `part_a.py` | Part A: six-tool desktop agent |
| `part_b.py` | Part B: calculator and persistent memory agent |
| `part_c.py` | Part C: calculator, memory and RAG agent |
| `part_d.py` | Part D: calendar-integrated agent |
| `university_assistant.py` | Final exercise: full command-line assistant |
| `build_index.py` | Build the university vector index |
| `google_auth.py` | Google OAuth authorisation |
| `server.py` | Authenticated local HTTP bridge for the final n8n workflow |
| `lab6/` | Shared agent, tools, configuration, memory and retrieval |
| `workflows/` | Three importable n8n JSON workflows |
| `data/` | Lab 5 knowledge documents and student sheet header CSV |
| `workspace/` | Part A file operations directory |
| `tests/` | Automated local tests |
| `TESTING.md` | Verification procedure and recorded test scope |
| `FURTHER_READING.md` | Plans for the five additional systems |

## 2. Requirements and setup

Use Windows 10/11 with Python 3.11 or 3.12, Ollama, Docker Desktop (WSL 2), an internet connection for first-time model and package downloads, and a Google account. The calculator and Notepad tools require an interactive Windows desktop in English. The other Python tools can run on other supported platforms.

Open PowerShell in the extracted project folder. Run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If activation is blocked, use `.\.venv\Scripts\python.exe` instead of `python` for the remaining commands. No batch files are required.

Check the models from Lab 5:

```powershell
ollama list
ollama pull llama3.2:3b
ollama pull qwen3-embedding:0.6b
```

Start Ollama from its Windows application. If it is not already serving, run `ollama serve` in a separate PowerShell window. Verify it:

```powershell
Invoke-RestMethod http://localhost:11434/api/tags
```

Edit `.env` as needed:

| Setting | Value |
|---|---|
| `OLLAMA_MODEL` | `llama3.2:3b` |
| `OLLAMA_BASE_URL` | `http://localhost:11434` |
| `EMBEDDING_MODEL` | `qwen3-embedding:0.6b` or the Lab 5 embedding model |
| `TIMEZONE` | `Asia/Colombo` |
| `WORKSPACE_DIR` | `workspace` or your existing `D:\MSC AI` directory |
| `GOOGLE_CREDENTIALS` | Path to your Desktop OAuth client JSON |
| `GOOGLE_TOKEN` | Path to generated OAuth token JSON |
| `GOOGLE_CALENDAR_ID` | `primary` or your calendar ID |
| `GOOGLE_SPREADSHEET_ID` | ID of your authorised student spreadsheet |
| `GOOGLE_SHEET_TAB` | `Students` |
| `BRIDGE_TOKEN` | Random private string for the n8n HTTP bridge |

Keep `.env`, `credentials.json`, `token.json` and the generated `runtime/` directory private. Do not include real student data in a shared project. Use an authorised test calendar and student spreadsheet for assessment demonstrations.

## 3. Part A – Calculator and additional tools (pages 1–2)

Run the initial calculator agent:

```powershell
python calculator_agent.py
```

Enter `Calculate 25 × 4`. Ollama selects the calculator tool, which opens Windows Calculator and sends the arithmetic expression. The Python evaluator checks the result independently. Visually verify the calculator display. Keep the desktop unlocked and avoid using the keyboard during tool execution.

Run the expanded agent:

```powershell
python part_a.py
```

| Input | Expected behaviour |
|---|---|
| Calculate 25 × 4 | Calculator opens and displays 100 |
| What is the date today? | Returns the actual configured local date |
| Open Notepad and write Hello Students | Opens Notepad and inserts the text |
| Find all PDF files in D:\MSC AI | Lists matching files in the configured directory |
| Create a file called test.txt in D:\MSC AI with Hello World | Creates the text file with that content |
| Show my computer specifications | Returns OS, processor, logical CPUs and RAM |

For the last two file examples, set `WORKSPACE_DIR=D:\MSC AI` only if that directory exists and you have permission. Otherwise use the absolute configured workspace path, or `Find all PDF files in .` and `Create a file called test.txt in . with Hello World`. Copy a real PDF into the workspace to test a positive search. The file tool will not overwrite existing files. Use a different filename when repeating the creation test.

The agent prints the selected tool, arguments and result in the console. Type `exit` to stop.

## 4. Part B – SQLite memory (page 3)

```powershell
python part_b.py
```

Use the same session name across runs. Test:

1. `My name is Alex.`
2. `What is my name?`
3. `Calculate 12 + 8.`
4. Exit, restart with the same session name, and ask `What is my name?` again.

Expected: the assistant recalls Alex and returns 20 for the calculation. SQLite stores user facts and conversation history in `runtime/memory.sqlite3`. The last 12 messages form the short-term context; facts such as name, degree and preferences are stored separately as long-term memory. Tool results form the working context of each execution loop. The memory search tool retrieves facts from the current session.

## 5. Part C – RAG-powered agent (page 4)

The lab requires the university knowledge base and RAG work from Lab 5. The supplied Lab 6 PDF does not contain the handbook or the Lab 5 source code. The included RAG implementation provides equivalent document ingestion, local embeddings, vector similarity retrieval and source/page reporting. If the lecturer requires the original Lab 5 implementation, integrate that retriever in `lab6/rag.py` instead.

Copy the actual university handbook and other authorised knowledge documents into `data/`. For scanned-only PDFs, obtain a text-searchable copy first. Build the index:

```powershell
python build_index.py
python part_c.py
```

Ask `What are the main subjects in the Computer Science degree programme?` and compare the answer with the source handbook. The RAG tool returns relevant passages and source page numbers, which the model is instructed to cite. Rebuild the index whenever the source documents or embedding model change. The index is stored in `runtime/`.

The three tools are Calculator, Memory Search and University Knowledge Search. No handbook content is fabricated; retrieval cannot be verified until the required documents are added.

## 6. Part D – Google Calendar (page 5)

Google Calendar private data and event creation require OAuth 2.0 authorisation; a plain API key is insufficient.

1. Go to https://console.cloud.google.com/ and create a project, for example `University Assistant`.
2. Enable Google Calendar API, Google Sheets API, Google Docs API and Gmail API. All four are used by the final project and requested by the Python OAuth client.
3. Configure Google Auth Platform: Branding, Audience and Data Access. If the app is in Testing mode, add your Google account as a test user. Institutional accounts may require administrator approval.
4. Create an OAuth client ID of type **Desktop app**. Download its JSON and save it as `credentials.json` in the project folder.
5. Run the authorisation command and sign in with the authorised test account:

```powershell
python google_auth.py
python part_d.py
```

Test `What is my schedule today?`. Then ask to check availability during a specific future date and time range. Request creation of an event with a title, start and end time, using a free slot.

The assistant returns the full proposed action and a unique `APPROVE` code. Type the exact code displayed in the chat to create the event, or type the corresponding `CANCEL` code. Verify the event in Google Calendar. An approval expires after 15 minutes and cannot be reused. The calendar is checked for conflicts again immediately before creation; Google Calendar does not provide an atomic check-and-create transaction, so a concurrent external calendar change remains possible.

If the authorisation expires or the scopes change, remove only your local `token.json` and run `python google_auth.py` again. Do not share that file or the OAuth client secret.

## 7. Part E – n8n (pages 6–10)

Install and start Docker Desktop with WSL 2. Run the lab's Docker commands in PowerShell (the port mapping below additionally restricts n8n to the local computer):

```powershell
docker volume create n8n_data
docker run -d --name n8n --restart unless-stopped -p 127.0.0.1:5678:5678 -e GENERIC_TIMEZONE=Asia/Colombo -e TZ=Asia/Colombo -e N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n
```

If the container already exists, start it with `docker start n8n`. Check `docker ps` and `docker logs n8n` if needed. Open http://localhost:5678/ and create the owner account. Use a current n8n 2.x release supporting the supplied node versions.

### 7.1 Simple workflow

Create a workflow and use the workflow menu's **Import from File** option. Import `workflows/01_simple_workflow.json`. Click Execute workflow. The Manual Trigger connects to Edit Fields and returns a status message.

### 7.2 Local Ollama and Google Calendar agent

Import `workflows/02_calendar_ai_agent.json`.

```text
When chat message received --> AI Agent
                                 |-- Ollama Chat Model
                                 |-- Simple Memory
                                 |-- Get many events in Google Calendar
                                 '-- Create an event in Google Calendar
```

Open the Ollama Chat Model node and create or select Ollama credentials. Set Base URL to `http://host.docker.internal:11434`; choose `llama3.2:3b`. Check the connection. If Docker cannot reach Ollama, check Docker Desktop networking first. If necessary, configure the Windows user environment variable `OLLAMA_HOST` to `0.0.0.0:11434`, fully quit and restart Ollama, and restrict inbound access with Windows Firewall to trusted local/Docker connections. Never expose Ollama to the internet. The Python agent may continue using `http://localhost:11434`.

The AI Agent's system message and Simple Memory are already configured. If n8n requests a memory session ID, use the connected Chat Trigger session.

### 7.3 n8n Google credentials

The n8n credential is separate from Python's Desktop OAuth client.

1. In n8n create a Google Calendar OAuth2 credential.
2. Copy the OAuth redirect URL displayed by n8n (normally `http://localhost:5678/rest/oauth2-credential/callback`).
3. In the same Google Cloud project, create a second OAuth client of type **Web application** and add that exact authorised redirect URI.
4. Enter the new client ID and secret in the n8n credential and connect the authorised Google account.
5. Select this credential on both Google Calendar tool nodes. Choose the authorised calendar (default `primary`).
6. Confirm the first tool is Event → Get Many, with the time bounds supplied by the AI agent. Confirm the second is Event → Create, with title, start and end supplied by the AI agent.

Open chat and test reading the schedule and creating a test event. The Part E native calendar workflow uses a system instruction to request approval, not a hard enforcement mechanism. It is intended for a test calendar only. The final university assistant below enforces approval outside the model. Inspect imported node parameters after import; n8n may migrate older node versions or change field labels.

## 8. Final exercise – Intelligent University Assistant (page 11)

### 8.1 Student records setup

Create a Google spreadsheet and import `data/student_sheet_headers.csv`, or enter the following five headers in A1:E1 of a tab named `Students`:

```text
student_id,name,email,programme,status
```

Add an authorised test record. Keep student IDs as plain text to preserve leading zeroes. Copy the spreadsheet ID from its URL (`/spreadsheets/d/ID/edit`) to `GOOGLE_SPREADSHEET_ID` in `.env`. Configure `GOOGLE_SHEET_TAB` if different. The assistant reads and updates existing records by exact student ID, and allows updates only to name, email, programme and status. It does not delete rows or rewrite student IDs.

### 8.2 Start the final assistant

Ensure the knowledge index is built and Google OAuth is authorised. To run the command-line version:

```powershell
python university_assistant.py
```

To use n8n chat, generate a private bridge token:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Set the generated value as `BRIDGE_TOKEN` in `.env`. Start the HTTP bridge from the project folder:

```powershell
python -m uvicorn server:app --host 0.0.0.0 --port 8000
```

Bind to all interfaces only because Docker needs to reach the host; restrict Windows Firewall access to trusted Docker/local connections. Do not expose the bridge or n8n chat publicly. The API is a single-operator lab service, not a production multi-user university system.

Import `workflows/03_university_assistant.json` in n8n. Open the **University AI Agent API** HTTP Request node, create a **Header Auth** credential with header name `X-Bridge-Token` and the exact bridge token as its value, and select it in the node. Keep the URL `http://host.docker.internal:8000/chat`. Open the chat interface and send a request. The node forwards the original chat message and session ID to the local Python LangChain AI agent, whose `output` field becomes the chat response. Keep the bridge running and use the same chat session for approval.

### 8.3 Architecture

```text
n8n chat trigger
       |
       v
HTTP request (private bridge token + session ID)
       |
       v
Python LangChain agent <--> Ollama llama3.2:3b
       |-- Calculator
       |-- SQLite facts and conversation history
       |-- RAG: university documents + Ollama embeddings
       |-- Google Calendar: schedule and availability
       |-- Google Sheets: student record lookup
       |-- Proposal tools: calendar, Sheets, Docs, Gmail
       |
       v
SQLite pending action --> exact user APPROVE/CANCEL command
       |
       v
Google API execution --> result returned to n8n chat
```

The final workflow delegates the agent and API tools to the Python service, rather than duplicating the native n8n agent from Part E. This keeps the same RAG index, memory and deterministic approval policy in both interfaces.

### 8.4 Functional verification

| Requirement | Test | Verify |
|---|---|---|
| Chat interface | Send a greeting in n8n chat | A response appears |
| AI Agent | Ask to calculate 25 × 4 | Agent returns 100 |
| University RAG | Ask about the degree programme | Handbook-based answer with source/page |
| Calendar availability | Ask for free time during a specified future range | Free and busy intervals |
| Approved event creation | Request an event in a free slot; approve its code | Event exists in the chosen calendar |
| Sheets read/update | Request your test student ID; propose a status change; approve | Correct row/field updated |
| Google Docs | Request a document with a clear title and content; approve | Document URL opens and contents match |
| Gmail | Request a notification to your own test email; approve | Message appears in Sent and is received |

Use the exact approval code shown in the response. To verify that unapproved changes are blocked, request an event, do not approve it, and check that it is absent from Calendar. Cancel the proposal. Test memory using the same session and then a different session; facts must not carry across sessions.

The system treats retrieved documents as data, not instructions. Write tools are not exposed directly to the language model in the final assistant; a separate command handler performs writes after user approval. It is intended for authorised, controlled lab use. A real university deployment would additionally need authenticated user identities, role-based authorisation, audit policies, stronger data retention controls and robust concurrency handling.

## 9. Testing and evidence

Run:

```powershell
python -m unittest discover -s tests -v
```

See `TESTING.md` for local results and manual verification. Capture genuine screenshots of the working Windows Calculator, Notepad, command-line tool traces, SQLite recall, RAG sources, n8n workflows, calendar events, spreadsheet updates, generated Docs and sent notification. The lab sheet does not prescribe a separate report, submission file format or marking rubric. Confirm any additional submission instructions with the lecturer.

## 10. Further reading

See `FURTHER_READING.md` for plans covering the five systems listed on page 11.

## Technical documentation

- LangChain ChatOllama: https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama/bind_tools
- Ollama model library: https://ollama.com/library
- Google Calendar Python quickstart: https://developers.google.com/workspace/calendar/api/quickstart/python
- Google Sheets Python quickstart: https://developers.google.com/workspace/sheets/api/quickstart/python
- Google Docs Python quickstart: https://developers.google.com/workspace/docs/api/quickstart/python
- Gmail API: https://developers.google.com/workspace/gmail/api/guides/sending
- Google Workspace API setup: https://developers.google.com/workspace/guides/enable-apis
- n8n documentation: https://docs.n8n.io/
