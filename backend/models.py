import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))  # read .env

GROQ_URL = "https://api.groq.com/openai/v1"     # Groq accepts OpenAI-style calls
SMALL = "openai/gpt-oss-20b"                    # cheap model
BIG = "openai/gpt-oss-120b"                     # expensive model

# US dollars per 1 million tokens: (input, output) from Groq's pricing docs.
PRICE = {SMALL: (0.17, 0.36), BIG: (0.33, 0.71)}


def ask(prompt, model, key=None, url=GROQ_URL):
    """Send one question. Return (reply, input_tokens, output_tokens)."""
    client = OpenAI(base_url=url, api_key=key or os.getenv("GROQ_API_KEY"),
                    max_retries=5)              # waits and retries on rate limits
    r = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": prompt}])
    return (r.choices[0].message.content or "",
            r.usage.prompt_tokens, r.usage.completion_tokens)


def cost_of(model, tokens_in, tokens_out):
    """Cost in dollars, or None if we don't know this model's price."""
    if model not in PRICE:
        return None
    price_in, price_out = PRICE[model]
    return (tokens_in * price_in + tokens_out * price_out) / 1_000_000
