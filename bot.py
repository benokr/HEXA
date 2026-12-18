import asyncio
import discord
from discord.ext import commands

TOKEN = "MTU4MzQxNTUxNTg0MDI1ODE1MQ.GPLgRo.V1eJKmh1JYJTO2BrtVSGyjdCZnZK4ojcNJKa8U"

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.dm_messages = True

bot = commands.Bot(command_prefix="!", intents=intents)


class SendOnceView(discord.ui.View):
    def __init__(self, message: str):
        super().__init__(timeout=None)
        self.message = message

    @discord.ui.button(label="대엑셀국", style=discord.ButtonStyle.primary)
    async def send_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):
        await interaction.response.defer(ephemeral=True)
        try:
            await interaction.channel.send(self.message)
            button.disabled = True
            await interaction.edit_original_response(view=self)
            await asyncio.sleep(0.3)
            await interaction.followup.send("메시지 1회 보냈다.", ephemeral=True)
        except discord.Forbidden:
            await interaction.followup.send(
                "채널에 메시지를 보낼 권한이 없습니다.",
                ephemeral=True,
            )
        except Exception as e:
            await interaction.followup.send(f"오류가 발생했습니다: {e}", ephemeral=True)


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"로그인 성공: {bot.user}")


@bot.tree.command(name="ax", description="버튼을 누르면 메시지를 1회 보냅니다.")
async def ax_command(interaction: discord.Interaction, 메시지: str):
    view = SendOnceView(메시지)
    await interaction.response.send_message(
        "밑에 버튼 누르면 됨.",
        view=view,
        ephemeral=True,
    )


bot.run(TOKEN)
