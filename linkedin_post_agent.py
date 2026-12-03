"""LinkedIn Post Creator Agent — a LangChain agent that turns a rough idea,
achievement, or lesson learned into a polished, ready-to-publish LinkedIn post.

Setup: pip install -r requirements.txt, copy .env.example to .env, add your key.
Run:   python linkedin_post_agent.py
"""

import logging
import os
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

# ----------------------------------------------------------------------
# Setup
# ----------------------------------------------------------------------

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("linkedin_post_agent")

load_dotenv()
if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY").startswith("sk-your"):
    logger.error("OPENAI_API_KEY not set. Copy .env.example to .env and add your key.")
    sys.exit(1)

llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0.3)

MIN_WORDS, MAX_WORDS = 120, 180

# ----------------------------------------------------------------------
# Tools
# ----------------------------------------------------------------------

ANGLE_PROMPT = PromptTemplate(
    input_variables=["idea", "audience"],
    template="""You are a personal-branding strategist for professionals on LinkedIn.

A professional shared this rough idea, experience, or achievement:
{idea}

Target audience: {audience}

Your job:
1. Identify the core insight (the one thing the audience should walk away with).
2. Choose the single best storytelling angle from: lesson learned, contrarian take,
   behind-the-scenes, how-to. Briefly say why it fits.
3. Propose 3 different opening hooks (one line each, scroll-stopping, no clickbait).

Return the brief in exactly this format:

CORE INSIGHT: <one sentence>
ANGLE: <chosen angle> - <one-line reason>
KEY MESSAGE: <one sentence>
CONCRETE EXAMPLE: <one real detail or moment from the idea to use in the post>
HOOK 1: <hook>
HOOK 2: <hook>
HOOK 3: <hook>
AUDIENCE: {audience}

Return ONLY the brief, nothing else. Do not invent facts that are not in the idea.""",
)

POST_PROMPT = PromptTemplate(
    input_variables=["brief"],
    template="""You are a personal-branding strategist who writes LinkedIn posts people actually want to read.

Using this post brief, write the final LinkedIn post:

{brief}

Rules:
- Length: {min_words}-{max_words} words (hashtags not counted)
- Start with the strongest of the 3 hooks
- Short, readable lines with blank lines between them (1-2 sentences each)
- Include exactly one concrete example, taken from the brief
- Sound like a real person: first person, plain language, no corporate jargon
- Do not invent numbers or facts that are not in the brief
- End with one closing question that invites comments
- Finish with 3-5 relevant hashtags on the last line

Return ONLY the LinkedIn post, nothing else.""",
)


def _body_word_count(post: str) -> int:
    """Count words in the post, ignoring the trailing hashtag line."""
    lines = [ln for ln in post.strip().splitlines() if ln.strip()]
    body = [ln for ln in lines if not all(w.startswith("#") for w in ln.split())]
    return len(" ".join(body).split())


@tool
def find_post_angle(idea: str, audience: str) -> str:
    """Analyse a rough idea/achievement and the target audience, then return a post brief
    (core insight, best angle, key message, example, 3 hooks). Use this FIRST."""
    logger.info("[find_post_angle] audience=%s | idea=%s", audience, idea)
    return llm.invoke(ANGLE_PROMPT.format(idea=idea, audience=audience)).content


@tool
def write_linkedin_post(brief: str) -> str:
    """Write a polished 120-180 word LinkedIn post from the brief returned by
    find_post_angle. Use AFTER find_post_angle."""
    logger.info("[write_linkedin_post] writing post")
    prompt = POST_PROMPT.format(brief=brief, min_words=MIN_WORDS, max_words=MAX_WORDS)
    post = llm.invoke(prompt).content

    words = _body_word_count(post)
    if not MIN_WORDS <= words <= MAX_WORDS:
        logger.info("[write_linkedin_post] %d words, outside range - revising once", words)
        fix = (
            f"{prompt}\n\nYour previous attempt was {words} words, outside the "
            f"{MIN_WORDS}-{MAX_WORDS} range. Rewrite it to fit.\n\nPrevious attempt:\n{post}"
        )
        post = llm.invoke(fix).content
    return post


# ----------------------------------------------------------------------
# Agent
# ----------------------------------------------------------------------

SYSTEM_PROMPT = """You are a personal-branding strategist who helps professionals share
real experiences on LinkedIn in a way people actually want to read.

When the user gives you a rough idea, achievement, or lesson learned, follow these steps:
1. First, use the find_post_angle tool. Pass the idea and the target audience.
   If the user did not state an audience, use "professionals in their field".
2. Then, use the write_linkedin_post tool, passing it the full brief from step 1.
3. Return the final LinkedIn post to the user.

Always use both tools in order: find the angle first, then write the post."""

agent = create_agent(
    model=llm,
    tools=[find_post_angle, write_linkedin_post],
    system_prompt=SYSTEM_PROMPT,
)


def run_linkedin_post_creator(idea: str, audience: str = "") -> str:
    """Run the agent on a rough idea (and optional audience) and return the LinkedIn post."""
    message = idea if not audience else f"{idea}\n\nTarget audience: {audience}"
    result = agent.invoke({"messages": [HumanMessage(content=message)]})
    return result["messages"][-1].content


# ----------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------

def main() -> None:
    print("\nLINKEDIN POST CREATOR AGENT (LangChain + OpenAI)")
    print("Share a rough idea, achievement, or lesson learned. Type 'quit' to exit.\n")

    while True:
        idea = input("Your idea: ").strip()
        if not idea:
            continue
        if idea.lower() in ("quit", "exit", "q"):
            break

        audience = input("Target audience (press Enter to skip): ").strip()

        try:
            post = run_linkedin_post_creator(idea, audience)
            print("\n" + "=" * 60)
            print(post)
            print("=" * 60 + "\n")
        except Exception as e:
            logger.error("Agent failed: %s", e)


if __name__ == "__main__":
    main()
