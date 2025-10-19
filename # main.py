# main.py
import discord
from discord.ext import tasks
import os

# ---------------- CONFIG ----------------
TOKEN = os.environ.get("DISCORD_TOKEN")  # Add your bot token as Railway Environment Variable
CHANNEL_ID = 1409318123374510090

# Tier roles
RANKS = {
    1405250441935192244: "Tier 1",
    1405250342815535218: "Tier 2",
    1405250210963263538: "Tier 3"
}

# Optional: Clan stats (can customize or remove)
CLAN_LEVEL = 1
MEMBER_CAP_LEVEL = 2
ESSENCE_XP_LEVEL = 1

# Message persistence file
MESSAGE_ID_FILE = "message_id.txt"
# ----------------------------------------

intents = discord.Intents.default()
intents.members = True
client = discord.Client(intents=intents)

def read_message_id():
    if os.path.isfile(MESSAGE_ID_FILE):
        try:
            with open(MESSAGE_ID_FILE, "r") as f:
                return int(f.read().strip())
        except:
            return None
    return None

def write_message_id(m_id):
    with open(MESSAGE_ID_FILE, "w") as f:
        f.write(str(m_id))

async def update_embed():
    try:
        guild = client.guilds[0]  # assumes single server
        channel = guild.get_channel(CHANNEL_ID)
        if channel is None:
            print("Channel not found.")
            return

        embed = discord.Embed(
            title="<a:darkbluecrown:1412329717213958235> Skrim's Clan Members <a:darkbluecrown:1412329717213958235>",
            description="<:40197blueneonstar:1412331761215471667> Updated automatically by the clan bot.\n‎",
            color=129
        )

        total_members = 0

        # Add Tiers
        for role_id, tier_name in RANKS.items():
            role = guild.get_role(role_id)
            if role:
                members = [m.mention for m in role.members]
                total_members += len(members)
                member_list = ", ".join(members) if members else "*None yet*"
                embed.add_field(
                    name=f"<a:80808arrow:1412318209280970815> {tier_name}",
                    value=f"{member_list}\n‎",
                    inline=False
                )
            else:
                embed.add_field(
                    name=f"<a:80808arrow:1412318209280970815> {tier_name}",
                    value="Role not found on server.\n‎",
                    inline=False
                )

        # Clan stats
        embed.add_field(
            name="<a:80808arrow:1412318209280970815> Clan Statistics",
            value=(
                f"<:40197blueneonstar:1412331761215471667> **Clan Lvl:** {CLAN_LEVEL}\n"
                f"<:40197blueneonstar:1412331761215471667> **Member Cap Lvl:** {MEMBER_CAP_LEVEL}\n"
                f"<:40197blueneonstar:1412331761215471667> **Essence XP Lvl:** {ESSENCE_XP_LEVEL}\n"
                f"<:40197blueneonstar:1412331761215471667> **Members:** {total_members}\n‎"
            ),
            inline=False
        )

        # Booga roster example (can make dynamic later)
        embed.add_field(
            name="<a:80808arrow:1412318209280970815> Booga Roster",
            value="<:40197blueneonstar:1412331761215471667> <@1201092880010326087>, <@466421987384885248>\n‎",
            inline=False
        )

        embed.set_footer(text="Auto-updating clan roster • Skrim’s System")
        embed.timestamp = discord.utils.utcnow()

        message_id = read_message_id()
        if message_id:
            try:
                msg = await channel.fetch_message(message_id)
                await msg.edit(embed=embed)
                return
            except discord.NotFound:
                pass  # message deleted, send new
            except discord.Forbidden:
                print("Missing permissions to edit message.")
                return

        new_msg = await channel.send(embed=embed)
        write_message_id(new_msg.id)
        print("Posted new roster embed.")
    except Exception as e:
        print("Error updating embed:", e)

@client.event
async def on_ready():
    print(f"Logged in as {client.user}")
    # first-time update
    await update_embed()
    # start periodic updates every 5 minutes
    update_embed_loop.start()

@tasks.loop(minutes=5)
async def update_embed_loop():
    await update_embed()

# Update on role/member changes
@client.event
async def on_member_update(before, after):
    if before.roles != after.roles:
        await update_embed()

@client.event
async def on_member_join(member):
    await update_embed()

@client.event
async def on_member_remove(member):
    await update_embed()

client.run(TOKEN)
