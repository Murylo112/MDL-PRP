import discord
from discord.ext import commands
from discord import ui
import asyncio # Necessário para o delay da mensagem de limpar

# --- CONFIGURAÇÃO ---
TOKEN = 'MTQ0MjIyOTUwMjA2MjIzNTg5OQ.G6zcwh.PwneoiBaIsVO3JRSC_ThSlW935bnpvADulzFvM'

# ⚠️ COLE O ID DO CARGO ABAIXO
ID_DO_CARGO = 1442246380822200350 

intents = discord.Intents.default()
intents.message_content = True
intents.members = True 

bot = commands.Bot(command_prefix='!', intents=intents)

# --- 1. O FORMULÁRIO (MODAL) ---
class FormularioRegistro(ui.Modal, title="FORMULÁRIO DE REGISTRO"):
    tag_org = ui.TextInput(label="QUAL SUA SIGLA/TAG?", placeholder="Ex: MDL", style=discord.TextStyle.short, required=True, max_length=4)
    nick_jogo = ui.TextInput(label="QUAL O SEU NICK?", placeholder="Ex: Th", style=discord.TextStyle.short, required=True, max_length=12)
    id_jogo = ui.TextInput(label="QUAL É O SEU ID?", placeholder="Ex: 2015", style=discord.TextStyle.short, required=True, max_length=6)

    async def on_submit(self, interaction: discord.Interaction):
        tag = self.tag_org.value.upper()
        nick = self.nick_jogo.value
        id_game = self.id_jogo.value
        novo_nome = f"[ {tag} ] {nick} [ {id_game} ]"
        
        user = interaction.user
        guild = interaction.guild

        try:
            await user.edit(nick=novo_nome)
            role = guild.get_role(ID_DO_CARGO)
            if role and role not in user.roles:
                await user.add_roles(role)
            
            await interaction.response.send_message(f"✅ | Registro concluído! Bem-vindo à **MDL**.\n👤 Nome: **{novo_nome}**", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"❌ | Erro: {e}", ephemeral=True)

# --- 2. O BOTÃO ---
class BotaoRegistro(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="REGISTRAR-SE", style=discord.ButtonStyle.blurple, custom_id="botao_registrar_mdl")
    async def registrar(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(FormularioRegistro())

# --- EVENTOS ---
@bot.event
async def on_ready():
    bot.add_view(BotaoRegistro()) 
    print(f'Bot online: {bot.user}')

@bot.command()
@commands.has_permissions(administrator=True)
async def setup_registro(ctx):
    await ctx.message.delete()
    
    embed = discord.Embed(
        title="REGISTRO | (MDL)",
        description=(
            "Salve, tropa. Bem-vindo à **MDL**, família.\n\n"
            "Aqui é o primeiro passo pra quem vai fazer parte do corre junto com a gente. "
            "Pra entrar de vez na organização e garantir teu lugar na tropa, precisa fazer o registro.\n\n"
            "**Clica no botão 'REGISTRAR-SE' e já cola com a MDL.**"
        ),
        color=0x2b2d31
    )
    
    # 👇👇👇 COLE O LINK DA SUA IMAGEM AQUI DENTRO DAS ASPAS 👇👇👇
    embed.set_image(url="https://cdn.discordapp.com/attachments/1442231696333344878/1442931861558005940/ddefa658-e813-4b78-ba7c-d10f031cafc0.png?ex=69273a84&is=6925e904&hm=15cdf531d8cb1c18ceff3119fa406554dd5276108a11398fa71ff706254d54fa")
    
    await ctx.send(embed=embed, view=BotaoRegistro())

# --- NOVO COMANDO: LIMPAR ---
@bot.command(name='limpar', aliases=['clear'])
@commands.has_permissions(manage_messages=True)
async def limpar(ctx, quantidade: int = 100):
    try:
        deletadas = await ctx.channel.purge(limit=quantidade + 1)
        msg = await ctx.send(f"🧹 | Limpei **{len(deletadas)-1}** mensagens!")
        await asyncio.sleep(5)
        await msg.delete()
    except Exception as e:
        await ctx.send(f"Erro ao limpar: {e}", delete_after=5)

@limpar.error
async def limpar_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ | Você não tem permissão.", delete_after=5)

bot.run(TOKEN)