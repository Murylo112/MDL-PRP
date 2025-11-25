import discord
from discord.ext import commands
from discord import ui
import asyncio

# --- CONFIGURAÇÃO OBRIGATÓRIA ---
# 🚨 GERE UM NOVO TOKEN E COLE AQUI. O ANTIGO FOI EXPOSTO!
TOKEN = 'MTQ0MjIyOTUwMjA2MjIzNTg5OQ.GMtOrv.aTzeXB3VEJ035-qGePQstb-6RJ3YqObq3NfkAI'

# ⚠️ SEU ID (Para receber a DM de solicitação)
ID_DO_ADM = 1405354210547073035

# ⚠️ ID DO CARGO (Para o registro)
ID_DO_CARGO = 1442246380822200350

# ⚠️ NOVO: ID DO CANAL ONDE OS TÓPICOS VÃO APARECER
ID_CANAL_TOPICOS = 1442962131782729818

TAG_FIXA = "MDL"

# Permissões
intents = discord.Intents.default()
intents.message_content = True # ISSO PRECISA ESTAR LIGADO NO SITE DO DISCORD
intents.members = True 

bot = commands.Bot(command_prefix='!', intents=intents)

# ==============================================================================
#                     CLASSES (BOTÕES E MODAIS)
# ==============================================================================

# --- REGISTRO ---
class FormularioRegistro(ui.Modal, title=f"REGISTRO {TAG_FIXA}"):
    nick_jogo = ui.TextInput(label="QUAL O SEU NICK?", placeholder="Ex: Th", style=discord.TextStyle.short, required=True, max_length=12)
    id_jogo = ui.TextInput(label="QUAL É O SEU ID?", placeholder="Ex: 2015", style=discord.TextStyle.short, required=True, max_length=6)

    async def on_submit(self, interaction: discord.Interaction):
        nick = self.nick_jogo.value
        id_game = self.id_jogo.value
        novo_nome = f"[ {TAG_FIXA} ] {nick} [ {id_game} ]"
        user = interaction.user
        try:
            await user.edit(nick=novo_nome)
            role = interaction.guild.get_role(ID_DO_CARGO)
            if role and role not in user.roles:
                await user.add_roles(role)
            await interaction.response.send_message(f"✅ | Bem-vindo à **{TAG_FIXA}**.\n👤 Nome: **{novo_nome}**", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"❌ | Erro: {e}", ephemeral=True)

class BotaoRegistro(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @ui.button(label="REGISTRAR-SE", style=discord.ButtonStyle.blurple, custom_id="botao_registrar_mdl")
    async def registrar(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(FormularioRegistro())

# --- SOLICITAR TAG (MODIFICADO PARA CANAL ESPECÍFICO) ---
class FormularioPedirTag(ui.Modal, title="SOLICITAÇÃO DE TAG"):
    nome_jogo = ui.TextInput(label="NICK", placeholder="Ex: Jogador123", style=discord.TextStyle.short)
    id_jogo = ui.TextInput(label="ID", placeholder="Ex: 1534", style=discord.TextStyle.short)
    data_hoje = ui.TextInput(label="DATA", placeholder="Ex: 25/11/2025", style=discord.TextStyle.short)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            # --- MODIFICAÇÃO AQUI: Pega o canal específico ---
            canal_destino = interaction.guild.get_channel(ID_CANAL_TOPICOS)

            if not canal_destino:
                await interaction.followup.send("❌ | Erro: ID_CANAL_TOPICOS não encontrado ou inválido.", ephemeral=True)
                return

            # Envia a Embed no CANAL DE DESTINO (não onde a pessoa clicou)
            embed = discord.Embed(title=f"📝 PEDIDO DE: {self.nome_jogo.value}", description=f"**ID:** {self.id_jogo.value}\n**Data:** {self.data_hoje.value}\n**Por:** {interaction.user.mention}", color=0xffff00)
            msg = await canal_destino.send(embed=embed)
            
            # Cria Tópico nessa mensagem nova
            topico = await msg.create_thread(name=f"Tag - {self.nome_jogo.value}", auto_archive_duration=1440)
            await topico.send(f"{interaction.user.mention}, aguarde aqui.")

            # Manda DM
            admin = await bot.fetch_user(ID_DO_ADM)
            if admin:
                view = ui.View()
                view.add_item(ui.Button(label="VER TÓPICO", url=topico.jump_url, style=discord.ButtonStyle.link))
                await admin.send(f"🚨 **NOVA TAG PEDIDA!**\nNick: {self.nome_jogo.value}", view=view)

            # Avisa a pessoa onde o tópico foi criado
            await interaction.followup.send(f"✅ | Enviado! Acompanhe em: {topico.mention}", ephemeral=True)

        except Exception as e:
            await interaction.followup.send(f"Erro: {e}", ephemeral=True)

class BotaoSolicitar(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @ui.button(label="SOLICITAR TAG", style=discord.ButtonStyle.green, custom_id="botao_pedir_tag", emoji="🏷️")
    async def pedir(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(FormularioPedirTag())

# ==============================================================================
#                     COMANDOS
# ==============================================================================

@bot.event
async def on_ready():
    bot.add_view(BotaoRegistro()) 
    bot.add_view(BotaoSolicitar())
    print(f'Bot online: {bot.user} - PRONTO PARA USO')
    print('-------------------------------------------')

# Setup Registro
@bot.command()
@commands.has_permissions(administrator=True)
async def setup_re(ctx):
    print(f"Comando setup_registro usado por {ctx.author}")
    try:
        await ctx.message.delete()
    except:
        pass 
        
    embed = discord.Embed(
        title=f"REGISTRO | ({TAG_FIXA})",
        description=(
            f"Salve, tropa. Bem-vindo à **{TAG_FIXA}**, família.\n\n"
            "Aqui é o primeiro passo pra quem vai fazer parte do corre junto com a gente. "
            "Pra entrar de vez na organização e garantir teu lugar na tropa, precisa fazer o registro.\n\n"
            f"**Clica no botão 'REGISTRAR-SE' e já cola com a {TAG_FIXA}.**"
        ),
    )
    embed.set_image(url="https://cdn.discordapp.com/attachments/1442231696333344878/1442931861558005940/ddefa658-e813-4b78-ba7c-d10f031cafc0.png?ex=69273a84&is=6925e904&hm=15cdf531d8cb1c18ceff3119fa406554dd5276108a11398fa71ff706254d54fa")
    await ctx.send(embed=embed, view=BotaoRegistro())

# Setup Solicitar
@bot.command()
@commands.has_permissions(administrator=True)
async def setup_so(ctx):
    print(f"Comando setup_solicitar usado por {ctx.author}") 
    try:
        await ctx.message.delete()
    except:
        pass 
        
    embed = discord.Embed(
        title="SOLICITAR TAG IN-GAME",
        description="Clique no botão abaixo para pedir sua tag.",
        color=0x00ff00
    )
    await ctx.send(embed=embed, view=BotaoSolicitar())

# Limpar
@bot.command(name='limpar', aliases=['clear'])
@commands.has_permissions(manage_messages=True)
async def limpar(ctx, quantidade: int = 100):
    await ctx.channel.purge(limit=quantidade + 1)

bot.run(TOKEN)