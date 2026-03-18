import os
import random
import re
import yaml
import discord
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
GUILD_ID = os.getenv("DEV_GUILD_ID")  # Το ID του server σου για γρήγορο sync

# Intents – δεν χρειάζονται message content για slash commands
intents = discord.Intents.default()

# Δημιουργία client με CommandTree
class RuleBot(discord.Client):
    def __init__(self, **options):
        super().__init__(**options)
        self.tree = app_commands.CommandTree(self)
        self.rules = []
        self.fallback_responses = []
        self.load_rules()

    def load_rules(self):
        """Φορτώνει το rules.yaml"""
        try:
            with open("rules.yaml", "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except FileNotFoundError:
            print("⚠️ Το rules.yaml δεν βρέθηκε! Χρησιμοποιείται fallback.")
            data = {}

        self.rules = []
        for intent in data.get("intents", []):
            compiled = [re.compile(p) for p in intent.get("patterns", [])]
            responses = intent.get("responses", [])
            self.rules.append({"name": intent.get("name"), "patterns": compiled, "responses": responses})

        self.fallback_responses = data.get("fallback", {}).get("responses", ["Δεν έχω απάντηση για αυτό."])

    def match_response(self, text: str) -> str:
        for intent in self.rules:
            if any(p.search(text) for p in intent["patterns"]):
                return random.choice(intent["responses"]) if intent["responses"] else random.choice(self.fallback_responses)
        return random.choice(self.fallback_responses)

bot = RuleBot(intents=intents)

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user} (ID: {bot.user.id})")

    # Sync μόνο σε συγκεκριμένο guild για να εμφανιστούν άμεσα οι slash commands
    try:
        if GUILD_ID:
            guild = discord.Object(id=int(GUILD_ID))
            await bot.tree.sync(guild=guild)
            print(f"🔄 Slash commands synced to guild {GUILD_ID}")
        else:
            await bot.tree.sync()
            print("🌍 Slash commands synced globally")
    except Exception as e:
        print(f"⚠️ Sync failed: {e}")

# /ask command
@bot.tree.command(name="ask", description="Κάνε μια ερώτηση και πάρε απάντηση")
@app_commands.describe(question="Η ερώτησή σου")
async def ask(interaction: discord.Interaction, question: str):
    response = bot.match_response(question)
    await interaction.response.send_message(f"🤖 Εσύ ρώτησες: {question}\n📌 Απάντηση: {response}")

# /help command
@bot.tree.command(name="help", description="Οδηγίες χρήσης και συμβουλές")
async def helper(interaction: discord.Interaction):
    msg = (
        "Χρησιμοποίησε `/ask <ερώτηση>`.\n"
        "Παράδειγμα: `/ask τι είναι chatbot;`\n"
        "Μπορείς να επεκτείνεις τους κανόνες στο `rules.yaml` (regex patterns)."
    )
    await interaction.response.send_message(msg, ephemeral=True)

bot.run(TOKEN)


