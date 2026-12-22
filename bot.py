import os
import asyncio
import discord
from discord.ext import commands
from discord import app_commands

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

bot.remove_command("help")


# ─────────────────────────── 이벤트 ───────────────────────────

@bot.event
async def on_ready():
    print(f"✅ 로그인: {bot.user}")
    print("등록된 명령어:", [c.name for c in bot.commands])
    try:
        synced = await bot.tree.sync()
        print(f"✅ 슬래시 동기화: {[c.name for c in synced]}")
    except Exception as e:
        print(f"❌ 슬래시 동기화 실패: {e}")


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("인자가 부족해요. `!help me` 로 사용법을 확인하세요.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send(f"인자 형식이 잘못됐어요: {error}")
    else:
        await ctx.send(f"오류: {type(error).__name__}: {error}")
        raise error


# ─────────────────────────── 슬래시: /ax 버튼 ───────────────────────────

class SendOnceView(discord.ui.View):
    def __init__(self, message: str):
        super().__init__(timeout=None)
        self.message = message

    @discord.ui.button(label="대엑셀국", style=discord.ButtonStyle.primary)
    async def send_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        try:
            await interaction.channel.send(self.message)
            button.disabled = True
            await interaction.edit_original_response(view=self)
            await asyncio.sleep(0.3)
            await interaction.followup.send("메시지 1회 보냈다.", ephemeral=True)
        except discord.Forbidden:
            await interaction.followup.send(
                "채널에 메시지를 보낼 권한이 없습니다.", ephemeral=True
            )
        except Exception as e:
            await interaction.followup.send(f"오류가 발생했습니다: {e}", ephemeral=True)


@bot.tree.command(name="ax", description="버튼을 누르면 메시지를 1회 보냅니다.")
async def ax_command(interaction: discord.Interaction, 메시지: str):
    view = SendOnceView(메시지)
    await interaction.response.send_message(
        "밑에 버튼 누르면 됨.", view=view, ephemeral=True
    )


# ─────────────────────────── 슬래시: 음성 채널 ───────────────────────────

@bot.tree.command(name="입장", description="음성 채널에 잠수 상태로 입장합니다.")
@app_commands.describe(channel="입장할 음성 채널")
async def join(interaction: discord.Interaction, channel: discord.VoiceChannel):
    await interaction.response.defer(ephemeral=True)
    if interaction.guild.voice_client:
        await interaction.followup.send("이미 음성 채널에 접속해 있습니다.", ephemeral=True)
        return
    try:
        voice = await channel.connect()
        await voice.guild.change_voice_state(channel=channel, self_mute=True, self_deaf=True)
        await interaction.followup.send(
            f"✅ {channel.mention} 채널에 입장했습니다.\n마이크 및 스피커 음소거 상태로 대기합니다.",
            ephemeral=True,
        )
    except discord.Forbidden:
        await interaction.followup.send("음성 채널 접속 권한이 없습니다.", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"입장 실패: {e}", ephemeral=True)


@bot.tree.command(name="퇴장", description="음성 채널에서 퇴장합니다.")
async def leave(interaction: discord.Interaction):
    voice = interaction.guild.voice_client
    if voice is None:
        await interaction.response.send_message(
            "현재 접속 중인 음성 채널이 없습니다.", ephemeral=True
        )
        return
    await voice.disconnect()
    await interaction.response.send_message("✅ 음성 채널에서 퇴장했습니다.")


@bot.tree.command(name="상태", description="봇의 음성 채널 접속 상태를 확인합니다.")
async def status(interaction: discord.Interaction):
    voice = interaction.guild.voice_client
    if voice is None:
        message = "현재 음성 채널에 접속해 있지 않습니다."
    else:
        message = f"접속 채널: {voice.channel.mention}\n상태: 음성 연결 대기"
    await interaction.response.send_message(message, ephemeral=True)


# ─────────────────────────── 접두사: 도움말 ───────────────────────────

@bot.command(name="help")
async def help_cmd(ctx, arg: str = None):
    if arg != "me":
        await ctx.send("`!help me` 라고 입력해주세요.")
        return

    embed = discord.Embed(title="📖 봇 사용법", color=0x5865F2)
    embed.add_field(
        name="`/ax <메시지>`",
        value="버튼을 누르면 메시지를 1회 전송",
        inline=False,
    )
    embed.add_field(
        name="`/입장 <채널>` `/퇴장` `/상태`",
        value="음성 채널 입장 / 퇴장 / 상태 확인",
        inline=False,
    )
    embed.add_field(
        name="`!help me`",
        value="이 도움말을 다시 표시합니다.",
        inline=False,
    )
    await ctx.send(embed=embed)


bot.run(os.environ["DISCORD_TOKEN"])
