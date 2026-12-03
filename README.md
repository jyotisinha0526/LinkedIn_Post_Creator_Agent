# LinkedIn Post Creator Agent - LangChain Single Agent

A LangChain + OpenAI agent that acts as a personal-branding strategist. You share a rough idea, achievement, or lesson learned, and it finds the most engaging angle, then writes a polished, ready-to-publish LinkedIn post.

## How It Works

```
User's rough idea + target audience
       |
       v
  [Agent thinks: "I need the best angle first"]
       |
       v
  [Tool: find_post_angle] --> core insight, chosen angle, key message, 3 hooks
       |
       v
  [Agent thinks: "Now write the post from this brief"]
       |
       v
  [Tool: write_linkedin_post] --> 120-180 word post with hook, example, question, hashtags
       |
       v
  Final LinkedIn post returned to user
```

### Tools

| Tool | Input | Output |
|------|-------|--------|
| `find_post_angle` | Rough idea + target audience | Post brief: angle (lesson learned / contrarian take / behind-the-scenes / how-to), key message, 3 hook options |
| `write_linkedin_post` | The brief from tool 1 | 120-180 word post: best hook, short lines, one concrete example, closing question, 3-5 hashtags |

`write_linkedin_post` also checks the word count and revises once if the post falls outside 120-180 words.

## Prerequisites

- Python 3.10 or higher
- An OpenAI API key ([get one here](https://platform.openai.com/api-keys))

## Setup

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv

If error while running the activate due to set executionPloicy user the command below

set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

.venv\Scripts\activate
```

On macOS/Linux:

```bash
python -m venv .venv
source venv/bin/activate
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure your OpenAI API key

```powershell
copy .env.example .env
```

Edit `.env` and add your API key:

```text
OPENAI_API_KEY=sk-...
```

Never commit your real `.env` file.

### 4. Run the project

```bash
python linkedin_post_agent.py
```

Example session:

```
Your idea: I automated our nightly batch recovery and cut manual restarts from 20 a week to 2
Target audience (press Enter to skip): IT operations professionals
```

You'll see a log line for each tool the agent calls, followed by the final post.

Output:
Tired of waking up to fix batch failures? Automation changed everything for us.
We used to manually restart failed nightly batches about 20 times each week. It was exhausting, time-consuming, and left room for mistakes.
To fix this, we created an automated script that monitors batch failures overnight and triggers recovery steps without any human intervention.
The result? Manual restarts dropped from 20 to just 2 per week.
This freed up valuable time for our team and significantly reduced errors.
If you’re still handling batch recovery manually, what’s one repetitive task you think automation could solve in your workflow?

#ITOperations #Automation #BatchProcessing #Efficiency #DevOps

## Project Structure

```
.
├── linkedin_post_agent.py   # Agent code
├── requirements.txt         # Python dependencies
├── .env.example             # API key template
├── .gitignore               # Keeps secrets and venv out of git
└── README.md                # This file
```

## Tech Stack

- [LangChain](https://python.langchain.com/) - agent framework
- [OpenAI GPT-4.1-mini](https://platform.openai.com/) - the LLM
- [python-dotenv](https://pypi.org/project/python-dotenv/) - environment variables
