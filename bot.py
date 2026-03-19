
import os
import random
import re
import yaml
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Load .env
load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")

# Intents
intents = discord.Intents.default()
intents.message_content = True  # ΠΟΛΥ ΣΗΜΑΝΤΙΚΟ

bot = commands.Bot(command_prefix="!", intents=intents)

# Load rules from YAML
def load_rules():
    try:
        with open("rules.yaml", "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except:
        data = {}

    rules = []
    for intent in data.get("intents", []):
        patterns = [re.compile(p) for p in intent.get("patterns", [])]
        responses = intent.get("responses", [])
        rules.append({"patterns": patterns, "responses": responses})

    fallback = data.get("fallback", {}).get(
        "responses",
        ["Δεν είμαι σίγουρος τι εννοείς"]
    )

    return rules, fallback


rules, fallback_responses = load_rules()


def match_response(text):
    for intent in rules:
        if any(p.search(text) for p in intent["patterns"]):
            return random.choice(intent["responses"])
    return random.choice(fallback_responses)


@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    text = message.content.lower()

    response = match_response(text)

    await message.channel.send(response)

    await bot.process_commands(message)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Λείπει το DISCORD_BOT_TOKEN στο .env")
    bot.run(TOKEN)