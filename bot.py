import os
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

WELCOME_CHANNEL_ID = int(os.environ["WELCOME_CHANNEL_ID"])
RETRYWIN_ID = 1142510768340877433


@bot.event
async def on_ready():
    print(f"Запущен как {bot.user}")

    for guild in bot.guilds:
        if guild.name != "Рубико4":
            continue

        channel = guild.get_channel(WELCOME_CHANNEL_ID)
        if channel is None:
            continue

        await channel.send(f"<@{RETRYWIN_ID}> сама такая")


@bot.event
async def on_member_join(member: discord.Member):
    if member.guild.name != "Рубико4":
        return

    channel = member.guild.get_channel(WELCOME_CHANNEL_ID)
    if channel is None:
        return

    await channel.send(f"Добро пожаловать на сервер **Рубико4**, {member.mention}!")


@bot.command()
async def ping(ctx):
    await ctx.send("Понг!")


bot.run(os.environ["DISCORD_TOKEN"])
