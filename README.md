# Engineering Change Copilot
AI assistant for engineering change requests: intake check, drawing finder and review summary.

## Development setup

1. Clone the repository:
   ```bash
   git clone https://github.com/<your-username>/engineering-change-copilot.git
   cd engineering-change-copilot
   ```
2. Create and activate a virtual environment (Windows):
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install dependencies and the project package:
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```
4. Add your Groq API key. Copy `.env.example` to `.env` and fill in your key:
   ```
   GROQ_API_KEY=your-key-here
   ```
   `.env` is in `.gitignore` and must never be committed.
5. Run the tests:
   ```bash
   pytest -v
   ```