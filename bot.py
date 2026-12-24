import os
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

WELCOME_CHANNEL_ID = int(os.environ["WELCOME_CHANNEL_ID"])
ROLE_NAME = "Живчик"


class KochView(discord.ui.View):
    def __init__(self, target_user_id: int):
        super().__init__(timeout=None)
        self.target_user_id = target_user_id
        self.no_replaced = False

    async def grant_role_and_finish(self, interaction: discord.Interaction):
        guild = interaction.guild
        if guild is None:
            return

        member = guild.get_member(self.target_user_id) or interaction.user
        role = discord.utils.get(guild.roles, name=ROLE_NAME)

        if role is None:
            await interaction.response.send_message(
                f"Роль «{ROLE_NAME}» не найдена на сервере.",
                ephemeral=True,
            )
            return

        try:
            await member.add_roles(role, reason="Подтвердил коч при входе")
        except discord.Forbidden:
            await interaction.response.send_message(
                "Не хватает прав выдать роль. Поднимите роль бота выше роли «Живчик».",
                ephemeral=True,
            )
            return

        for child in self.children:
            if isinstance(child, discord.ui.Button):
                child.disabled = True

        await interaction.response.edit_message(
            content=f"Коч принят! {member.mention} получил роль **{ROLE_NAME}**.",
            view=self,
        )

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.target_user_id:
            await interaction.response.send_message(
                "Это приветствие не для вас.",
                ephemeral=True,
            )
            return False
        return True

    @discord.ui.button(label="Да", style=discord.ButtonStyle.success)
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.grant_role_and_finish(interaction)

    @discord.ui.button(label="Нет", style=discord.ButtonStyle.danger)
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.no_replaced:
            await self.grant_role_and_finish(interaction)
            return

        self.no_replaced = True
        button.label = "Да"
        button.style = discord.ButtonStyle.success
        await interaction.response.edit_message(view=self)


@bot.event
async def on_ready():
    print(f"Запущен как {bot.user}")


@bot.event
async def on_member_join(member: discord.Member):
    if member.guild.name != "Рубико4":
        return

    channel = member.guild.get_channel(WELCOME_CHANNEL_ID)
    if channel is None:
        return

    view = KochView(target_user_id=member.id)
    await channel.send(
        f"Коч коч на сервер **Рубико4**, {member.mention}! Коч?",
        view=view,
    )


@bot.command()
async def ping(ctx):
    await ctx.send("Понг!")


bot.run(os.environ["DISCORD_TOKEN"])
