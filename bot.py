import os
from dotenv import load_dotenv

from users import Player
load_dotenv()

import discord
from discord import app_commands
from discord.ext import commands
import newgame as newGameModule

# Initialize bot with intents
intents = discord.Intents.default()
intents.message_content = True
gameChannels = [1521635571645026434]

MY_GUILD = discord.Object(id=1521335295809687744)

class MyBot(commands.Bot):
    async def setup_hook(self):
        self.tree.copy_global_to(guild=MY_GUILD)
        await self.tree.sync(guild=MY_GUILD)

bot = MyBot(command_prefix="!", intents=intents)



# Trigger synchronization during bot startup
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    try:
        # Syncs commands globally across all guilds
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

@bot.event
async def on_command_error(ctx, error):
    await ctx.send(f"An error occurred: {str(error)}")
    raise error

@bot.event
async def on_message(message):
    # Ignore messages sent by the bot itself
    if message.author == bot.user:
        return

    # Example of responding to a specific message
    if message.channel.id in gameChannels:
        if message.content.startswith("/"):
            await message.channel.send("Try again using a slash command.")
            return
        await message.delete()
        await message.channel.send(f"{message.author.display_name} says: {message.content}")

@bot.tree.command(name="ping", description="Test the bot's connection")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Bot is online!", ephemeral=True)

@bot.tree.command(name="say", description="Repeats your message")
@app_commands.describe(text="The message to repeat")
async def say(interaction: discord.Interaction, text: str):
    
    # send the message to all users
    await interaction.response.send_message(f"You said: {text}")

# Create a new game
@bot.tree.command(name="newgame", description="Creates a new game")
async def newGame(interaction: discord.Interaction):
    await newGameModule.doWizard(interaction)

bot.run(os.getenv("TOKEN"))
