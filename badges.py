import re
import discord
from discord import ui
from discord.ext import commands
import asyncpg
import io
from PIL import Image

ACHIEVEMENTS = {
    "tester": {
        "name": "Tester",
        "badge": "[🔧]",
        "description": "Be a significant part of The Zenith during it's testing phase.",
        "hidden": True,
        "obtainable": True,
        "color": 0x6C8694,
        "status": "Limited"
    },
    "firstvictory": {
        "name": "First Victory",
        "badge": "[🥉]",
        "description": "Win your first event.",
        "hidden": False,
        "obtainable": True,
        "color": 0xB86C3E,
        "status": "Obtainable"
    },
    "honorablevictory": {
        "name": "Honorable Victory",
        "badge": "[🥈]",
        "description": "Win 15 total events",
        "hidden": False,
        "obtainable": True,
        "color": 0x9C9C9C,
        "status": "Obtainable"
    },
    "winstantvictory": {
        "name": "Winstant Victory",
        "badge": "[🥇]",
        "description": "Win 30 total events",
        "hidden": False,
        "obtainable": True,
        "color": 0xD4C40D,
        "status": "Obtainable"
    },
    "commonfolk": {
        "name": "Commonfolk",
        "badge": "[🧑‍🦲]",
        "description": "Consistently attend events for a stretched period of time.",
        "hidden": False,
        "obtainable": True,
        "color": 0x57C25E,
        "status": "Obtainable"
    },
    "flyaway": {
        "name": "Fly Away, Fly Away",
        "badge": "[🪽﻿]",
        "description": "Bug out in any of the kart games and get sent flying off the track. (Detatching off of the track counts)",
        "hidden": False,
        "obtainable": True,
        "color": 0x94D2FF,
        "status": "Obtainable"
    },
    "mastermind": {
        "name": "Mastermind",
        "badge": "[🤔]",
        "description": "In Questionnaire, manage to guess the prompt in 10 questions or less.",
        "hidden": False,
        "obtainable": True,
        "color": 0xFFC200,
        "status": "Obtainable"
    },
    "masterofhumanity": {
        "name": "Master of Humanity",
        "badge": "[🧠]",
        "description": "In Questionnaire, manage to guess the prompt in 7 questions or less.",
        "hidden": False,
        "obtainable": True,
        "color": 0xFC9292,
        "status": "Obtainable"
    },
    "ontarget": {
        "name": "On Target",
        "badge": "[🎯]",
        "description": "In Property Listing, gain 70 or more points from a property",
        "hidden": False,
        "obtainable": True,
        "color": 0xF04646,
        "status": "Obtainable"
    },
    "captainniche": {
        "name": "Captain Niche",
        "badge": "[🕵️]",
        "description": "In Property Listing, gain 100 points from a property",
        "hidden": False,
        "obtainable": True,
        "color": 0x8A0C84,
        "status": "Obtainable"
    },
    "comininhot": {
        "name": "COMIN' IN HOT",
        "badge": "[🥔]",
        "description": "In Hot Potato, manage to kill someone right after transferring the potato to them.",
        "hidden": False,
        "obtainable": True,
        "color": 0x694529,
        "status": "Obtainable"
    },
    "conductor": {
        "name": "Conductor",
        "badge": "[⚡]",
        "description": "In Hot Potato, manage to kill multiple people right after transferring the potato to them.",
        "hidden": False,
        "obtainable": True,
        "color": 0xF5EA2A,
        "status": "Obtainable"
    },
    "michelanstar": {
        "name": "Michelan Star",
        "badge": "[🧑‍🍳]",
        "description": "In cooking (Co-op or Comp), manage to only get a net-positive record with no deductions to your score for two or more rounds.",
        "hidden": False,
        "obtainable": True,
        "color": 0xD9CE45,
        "status": "Obtainable"
    },
    "hellskitchen": {
        "name": "Hells Kitchen",
        "badge": "[👹]",
        "description": "Get all four monsters in Cooking (Co-op or Comp) to max level, and survive.",
        "hidden": False,
        "obtainable": True,
        "color": 0xC21929,
        "status": "Obtainable"
    },
    "chefskiss": {
        "name": "Chef's Kiss",
        "badge": "[💋]",
        "description": "In Cooking (Co-op or Comp), pass health inspection with the Health Inspector on max difficulty",
        "hidden": False,
        "obtainable": True,
        "color": 0xC21929,
        "status": "Obtainable"
    },
    "paranoia": {
        "name": "Paranoia",
        "badge": "[😵‍💫]",
        "description": "In Ghost Hunting, only capture footage of ghost activity, but nothing of the ghost itself.",
        "hidden": False,
        "obtainable": True,
        "color": 0x035B9C,
        "status": "Obtainable"
    },
    "zakbagans": {
        "name": "Zak Bagans",
        "badge": "[👻]",
        "description": "In Ghost Hunting, ONLY capture footage of the ghost and get out alive.",
        "hidden": False,
        "obtainable": True,
        "color": 0xC21929,
        "status": "Obtainable"
    },
    "acedetective": {
        "name": "Ace Detective",
        "badge": "[🔍]",
        "description": "In Locate The Spy (any gamemode), vote or kill the spy(s) on or within the second round of voting.",
        "hidden": False,
        "obtainable": True,
        "color": 0x4881B5,
        "status": "Obtainable"
    },
    "ladiesandgentleman": {
        "name": "Ladies & Gentleman, we got em'",
        "badge": "[😶]",
        "description": "In Locate The Spy (any gamemode), vote or kill the spy(s) on or within the fourth round of voting.",
        "hidden": False,
        "obtainable": True,
        "color": 0x630982,
        "status": "Obtainable"
    },
    "extravagantevasion": {
        "name": "Extravagant Evasion",
        "badge": "[⛸️]",
        "description": "In Frosty Fiasco, do not get tagged for any of the three rounds.",
        "hidden": False,
        "obtainable": True,
        "color": 0x8DEEF0,
        "status": "Obtainable"
    },
    "icequeen": {
        "name": "Ice Queen",
        "badge": "[❄️]",
        "description": "In Frosty Fiasco, manage to tag everyone within 3 minutes",
        "hidden": False,
        "obtainable": True,
        "color": 0x8CD9FF,
        "status": "Obtainable"
    },
    "proprofiler": {
        "name": "Pro Profiler",
        "badge": "[🪠]",
        "description": "In Find Luigi, be ahead of 2nd place by 20 or more points by the finish.",
        "hidden": False,
        "obtainable": True,
        "color": 0x00B038,
        "status": "Obtainable"
    },
    "professionalprofilerplotline": {
        "name": "Professional Profiler Plotline",
        "badge": "[🚽]",
        "description": "Beat the host in a 1v1 in Find Luigi.",
        "hidden": True,
        "obtainable": True,
        "color": 0x4F0FA3,
        "status": "Hidden"
    },
    "rockclimber": {
        "name": "Rock Climber",
        "badge": "[🪨]",
        "description": "In Cuptain Climbers, reach the top in a minute.",
        "hidden": False,
        "obtainable": True,
        "color": 0xCCCCCC,
        "status": "Obtainable"
    },
    "top3cupler": {
        "name": "Top 3 Cuplers",
        "badge": "[🏆]",
        "description": "In Cuptain Climbers, make the top 3 on any course.",
        "hidden": False,
        "obtainable": True,
        "color": 0xF5C231,
        "status": "Obtainable"
    },
    "cupcakehunter": {
        "name": "Cupcake Hunter",
        "badge": "[🧁]",
        "description": "In Cupcake Chase, be the one to find, and then capture the cupcake.",
        "hidden": False,
        "obtainable": True,
        "color": 0xFF5CB5,
        "status": "Obtainable"
    },
    "cupcakepredator": {
        "name": "Cupcake Predator",
        "badge": "[🍰]",
        "description": "In Cupcake Chase, catch the Cupcake right as its head start is over.",
        "hidden": False,
        "obtainable": True,
        "color": 0xFF5CB5,
        "status": "Obtainable"
    },
    "obsession": {
        "name": "Obsession",
        "badge": "[🪢]",
        "description": "In Hide Away, get chased and survive 3 times.",
        "hidden": False,
        "obtainable": True,
        "color": 0x387AE8,
        "status": "Obtainable"
    },
    "eyespy": {
        "name": "Eye Spy",
        "badge": "[👁️]",
        "description": "In Zoombox, guess correctly within 30 seconds or within the display expanding.",
        "hidden": False,
        "obtainable": True,
        "color": 0xF51673,
        "status": "Obtainable"
    },
    "lawfulneutral": {
        "name": "Lawful Neutral",
        "badge": "[🖌️]",
        "description": "In Art Contest, stick as closely to the prompt as possible and land top 5.",
        "hidden": False,
        "obtainable": True,
        "color": 0x9E1132,
        "status": "Obtainable"
    },
    "chaoticneutral": {
        "name": "Chaotic Neutral",
        "badge": "[🎨]",
        "description": "In Art Contest, stray away from the prompt as far as possible and land top 3.",
        "hidden": False,
        "obtainable": True,
        "color": 0x9518ED,
        "status": "Obtainable"
    },
    "lightscameraaction": {
        "name": "LIGHTS, CAMERA, ACTION!",
        "badge": "[🎭]",
        "description": "In Acting, manage to impress the host, (modifiers aren't included).",
        "hidden": False,
        "obtainable": True,
        "color": 0xC068FC,
        "status": "Obtainable"
    },
    "freeadvertising": {
        "name": "Free Advertising",
        "badge": "[👋]",
        "description": "In Gathering, convince 5 people to join the Zenith",
        "hidden": False,
        "obtainable": True,
        "color": 0x60C414,
        "status": "Obtainable"
    },
    "janepopuli": {
        "name": "Jane Populi",
        "badge": "[🎫]",
        "description": "In Gathering, convince 8 people to join the Zenith",
        "hidden": False,
        "obtainable": True,
        "color": 0xA8D41C,
        "status": "Obtainable"
    },
    "chiefdiplomat": {
        "name": "Chief Diplomat",
        "badge": "[✉️]",
        "description": "In Gathering, convince 10 people to join the Zenith",
        "hidden": False,
        "obtainable": True,
        "color": 0x2BE3D5,
        "status": "Obtainable"
    },
    "iamsteve": {
        "name": "I AM STEVE",
        "badge": "[⚒️]",
        "description": "In Build Battle, have your build land first place for its aesthetic and its lack of heavy damage.",
        "hidden": False,
        "obtainable": True,
        "color": 0x5065DE,
        "status": "Obtainable"
    },
    "iamafuckingarchitect": {
        "name": "I AM A FUCKING ARCHITECT",
        "badge": "[🌕]",
        "description": "In Build Battle, while competing against 5 others or more, land at least 3rd place without ever repairing your build.",
        "hidden": False,
        "obtainable": True,
        "color": 0xBFB354,
        "status": "Obtainable"
    },
    "bankteller": {
        "name": "Bank Teller",
        "badge": "[🪙]",
        "description": "In Overseer, hold 15 or more tokens.",
        "hidden": False,
        "obtainable": True,
        "color": 0xFFC20A,
        "status": "Obtainable"
    },
    "monsterhunter": {
        "name": "Monster Hunter",
        "badge": "[😈]",
        "description": "In Overseer, get pointed out by the Monster for 10 seconds and not be shot.",
        "hidden": False,
        "obtainable": True,
        "color": 0xBE56CC,
        "status": "Obtainable"
    },
    "ramram": {
        "name": "Ram Ram",
        "badge": "[💿]",
        "description": "In XCross, get a kill streak of 6 or more.",
        "hidden": False,
        "obtainable": True,
        "color": 0xE84205,
        "status": "Obtainable"
    },
    "headofsecurity": {
        "name": "Head of Security",
        "badge": "[🍕]",
        "description": "Survive Pizzeria Survival Hard Mode",
        "hidden": False,
        "obtainable": True,
        "color": 0x642487,
        "status": "Obtainable"
    },
    "chickendinner": {
        "name": "CHICKEN DINNER",
        "badge": "[🏅🥉]",
        "description": "Hold WINNER WINNER for 5 or more events",
        "hidden": False,
        "obtainable": True,
        "color": 0x8F6C46,
        "status": "Obtainable"
    },
    "respect": {
        "name": "Respect +2100",
        "badge": "[👼]",
        "description": "Remain in good standing within The Zenith",
        "hidden": True,
        "obtainable": True,
        "color": 0xB0FFB1,
        "status": "Variable"
    },
    "howdidwegethere": {
        "name": "How Did We Get Here",
        "badge": "[🪣]",
        "description": "Unlock every obtainable and non-hidden achievement",
        "hidden": False,
        "obtainable": True,
        "color": 0xFFA145,
        "status": "Variable"
    },
    "howdidwegetheretwo": {
        "name": "How Did We Get Here Two",
        "badge": "[🪣2️⃣]",
        "description": "Unlock every obtainable, seasonal, and hidden achievement",
        "hidden": True,
        "obtainable": True,
        "color": 0xC46D18,
        "status": "Variable"
    },
    "grilla": {
        "name": "Grilla",
        "badge": "[🦍]",
        "description": "Beat Pizzeria Survival hard mode test",
        "hidden": True,
        "obtainable": True,
        "color": 0x3B3B3B,
        "status": "Variable"
    },
    "winnerwinner": {
        "name": "WINNER WINNER",
        "badge": "[🏅]",
        "description": "Currently hold a winstreak",
        "hidden": True,
        "obtainable": True,
        "color": 0xEBE891,
        "status": "Variable"
    },
    "turkeydinner": {
        "name": "TURKEY DINNER",
        "badge": "[🏅🥈]",
        "description": "Hold WINNER WINNER for 10 or more events",
        "hidden": True,
        "obtainable": True,
        "color": 0x855B2A,
        "status": "Hidden"
    },
    "superdinner": {
        "name": "SUPER DINNER",
        "badge": "[🏅🥇]",
        "description": "Hold WINNER WINNER for 25 or more events",
        "hidden": True,
        "obtainable": True,
        "color": 0x914A00,
        "status": "Hidden"
    },
    "deathanypercent": {
        "name": "Death Any%",
        "badge": "[💀]",
        "description": "Die within 20 seconds of a game starting",
        "hidden": True,
        "obtainable": True,
        "color": 0x2A0059,
        "status": "Hidden"
    },
    "somuchfuninthishouse": {
        "name": "So Much Fun In This House",
        "badge": "[🛝﻿]",
        "description": "Survive the Funhouse",
        "hidden": True,
        "obtainable": True,
        "color": 0xD94A4A,
        "status": "Hidden"
    },
    "appraisal": {
        "name": "Appraisal",
        "badge": "[🌟]",
        "description": "Have the Hostess' approval.",
        "hidden": True,
        "obtainable": True,
        "color": 0xF213CC,
        "status": "Hidden"
    },
    "clockingout": {
        "name": "Clocking Out",
        "badge": "[🎟️﻿]",
        "description": "Survive Pizzeria Survival Hard Mode",
        "hidden": True,
        "obtainable": True,
        "color": 0xFF0000,
        "status": "Hidden"
    },
    "itstimegoob": {
        "name": "It's time to have some fun",
        "badge": "[🧢]",
        "description": "Encounter, the pony",
        "hidden": True,
        "obtainable": False,
        "color": 0xF5948E,
        "status": "Hidden"
    },
    "keepawaythenightmares": {
        "name": "Keep Away The Nightmares",
        "badge": "[⏰]",
        "description": "Play and survive Nightwatch",
        "hidden": True,
        "obtainable": True,
        "color": 0x000469,
        "status": "Hidden"
    }
}

async def db_fetchrow(pool, query, *args):
    for attempt in range(2):
        try:
            async with pool.acquire() as conn:
                return await conn.fetchrow(query, *args)
        except (asyncpg.ConnectionDoesNotExistError, asyncpg.InterfaceError):
            if attempt == 1:
                raise

async def db_execute(pool, query, *args):
    for attempt in range(2):
        try:
            async with pool.acquire() as conn:
                return await conn.execute(query, *args)
        except (asyncpg.ConnectionDoesNotExistError, asyncpg.InterfaceError):
            if attempt == 1:
                raise

ALL_BADGE_PREFIXES = [info["badge"] for info in ACHIEVEMENTS.values()]
ALL_BADGE_ROLE_NAMES = {f"Badge: {info['name']}" for info in ACHIEVEMENTS.values()}

class DebugAchievementsView(ui.View):
    def __init__(self, ctx):
        super().__init__(timeout=180)
        self.ctx = ctx
        self.page = 0
        self.items = list(ACHIEVEMENTS.items())
        self.per_page = 3
        self.max_page = max(1, (len(self.items) - 1) // self.per_page + 1)
        self.update_buttons()

    def update_buttons(self):
        self.prev_button.disabled = (self.page == 0)
        self.next_button.disabled = (self.page >= self.max_page - 1)

    def build_embed(self) -> discord.Embed:
        start = self.page * self.per_page
        end = start + self.per_page
        chunk = self.items[start:end]

        lines = []
        for ach_id, info in chunk:
            hex_color = f"#{info.get('color', 0x1ABC9C):06X}"
            lines.append(
                f"**ID:** `{ach_id}`\n"
                f"**Name:** {info['badge']} {info['name']}\n"
                f"**Desc:** {info['description']}\n"
                f"**Hidden:** `{info.get('hidden', False)}`\n"
                f"**Obtainable:** `{info.get('obtainable', True)}`\n"
                f"**Color:** `{hex_color}`\n"
                f"**Status:** `{info.get('status', 'N/A')}`"
            )

        embed = discord.Embed(
            title=f"Debug: All Achievements (Page {self.page + 1}/{self.max_page})",
            description="\n━━━━━━━━━━━━━━━━━━━━\n".join(lines) if lines else "No achievements found.",
            color=discord.Color.dark_teal()
        )
        embed.set_footer(text=f"Total Achievements: {len(self.items)} • Showing {self.per_page} per page")
        return embed

    @ui.button(label="Previous", style=discord.ButtonStyle.blurple)
    async def prev_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("This isn't your session!", ephemeral=True)
        if self.page > 0:
            self.page -= 1
            self.update_buttons()
            await interaction.response.edit_message(embed=self.build_embed(), view=self)

    @ui.button(label="Next", style=discord.ButtonStyle.blurple)
    async def next_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("This isn't your session!", ephemeral=True)
        if self.page < self.max_page - 1:
            self.page += 1
            self.update_buttons()
            await interaction.response.edit_message(embed=self.build_embed(), view=self)

async def apply_badge_role_and_nick(member: discord.Member, chosen_key: str | None) -> str:
    """Assign colored badge role and prepend badge to member's server nickname."""
    guild = member.guild
    notes = []

    roles_to_remove = [r for r in member.roles if r.name in ALL_BADGE_ROLE_NAMES]
    if roles_to_remove:
        try:
            await member.remove_roles(*roles_to_remove, reason="Badge updated")
        except discord.Forbidden:
            notes.append("⚠️ Missing permission to remove old badge roles.")

    if chosen_key and chosen_key in ACHIEVEMENTS:
        info = ACHIEVEMENTS[chosen_key]
        role_name = f"Badge: {info['name']}"
        role_color = discord.Color(info.get("color", 0x1ABC9C))
        role = discord.utils.get(guild.roles, name=role_name)

        try:
            if role is None:
                role = await guild.create_role(
                    name=role_name,
                    color=role_color,
                    reason="Created achievement badge role"
                )
            elif role.color != role_color:
                await role.edit(color=role_color)

            await member.add_roles(role, reason="Equipped achievement badge")
        except discord.Forbidden:
            notes.append("⚠️ Move the bot's role higher in **Server Settings → Roles** to assign badge roles.")

    base_name = member.display_name
    for prefix in ALL_BADGE_PREFIXES:
        if base_name.startswith(prefix):
            base_name = base_name[len(prefix):].lstrip()
            break

    if chosen_key and chosen_key in ACHIEVEMENTS:
        badge_str = ACHIEVEMENTS[chosen_key]["badge"]
        new_nick = f"{badge_str} {base_name}"[:32]
    else:
        new_nick = base_name[:32] if base_name != member.name else None

    try:
        if member.display_name != (new_nick or member.name):
            await member.edit(nick=new_nick, reason="Badge updated")
    except discord.Forbidden:
        notes.append("*(Nickname unchanged — Discord blocks bots from editing the Server Owner's nickname.)*")

    return ("\n" + "\n".join(notes)) if notes else ""

class AchievementsView(ui.View):
    def __init__(self, ctx, target_user: discord.User, unlocked: list[str]):
        super().__init__(timeout=180)
        self.ctx = ctx
        self.target_user = target_user
        self.page = 0

        excluded_statuses = {"Hidden", "Limited"}

        valid_unlocked = [k for k in unlocked if k in ACHIEVEMENTS]
        progression_keys = [
            k for k, v in ACHIEVEMENTS.items()
            if v.get("status") not in excluded_statuses and not v.get("hidden", False)
        ]

        progression_earned = [k for k in valid_unlocked if k in progression_keys]
        self.earned_count = len(progression_earned)
        self.total_count = len(progression_keys)
        self.percentage = round((self.earned_count / self.total_count) * 100, 1) if self.total_count > 0 else 0.0

        self.bonus_earned = len(valid_unlocked) - self.earned_count

        locked_visible = [k for k in progression_keys if k not in valid_unlocked]

        locked_hidden_count = sum(
            1 for k, v in ACHIEVEMENTS.items()
            if (v.get("hidden", False) or v.get("status") == "Hidden") and k not in valid_unlocked
        )

        per_page = 6
        self.pages = []

        if not valid_unlocked:
            self.pages.append(("Unlocked Achievements", ["*No achievements unlocked yet.*"]))
        else:
            for i in range(0, len(valid_unlocked), per_page):
                chunk = valid_unlocked[i:i + per_page]
                lines = []
                for key in chunk:
                    info = ACHIEVEMENTS[key]
                    lines.append(f"✅ **{info['badge']} {info['name']}**\n*{info['description']}*")
                self.pages.append(("Unlocked Achievements", lines))

        if locked_visible:
            for i in range(0, len(locked_visible), per_page):
                chunk = locked_visible[i:i + per_page]
                lines = []
                for key in chunk:
                    info = ACHIEVEMENTS[key]
                    status_tag = "" if info.get("obtainable", True) else " *(Unobtainable)*"
                    lines.append(f"🔒 **{info['badge']} {info['name']}**{status_tag}\n*{info['description']}*")
                self.pages.append(("Locked Achievements", lines))
        elif locked_hidden_count > 0:
            self.pages.append(("Locked Achievements", []))

        if locked_hidden_count > 0:
            label = "hidden achievement" if locked_hidden_count == 1 else "hidden achievements"
            self.pages[-1][1].append(f"*+ {locked_hidden_count} {label}*")

        self.update_buttons()

    def update_buttons(self):
        self.prev_button.disabled = (self.page == 0)
        self.next_button.disabled = (self.page >= len(self.pages) - 1)

    def build_embed(self) -> discord.Embed:
        section_title, lines = self.pages[self.page]
        bonus_text = f" (+{self.bonus_earned} Bonus)" if self.bonus_earned > 0 else ""
        header = (
            f"**Earned:** {self.earned_count} / {self.total_count} (**{self.percentage}%**){bonus_text}\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"### {section_title}\n\n"
        )
        embed = discord.Embed(
            title=f"🎖️ {self.target_user.display_name}'s Achievements",
            description=header + "\n\n".join(lines),
            color=discord.Color.dark_teal()
        )
        embed.set_footer(text=f"Page {self.page + 1}/{len(self.pages)} • Use /badges or !badges to equip unlocked badges")
        return embed

    @ui.button(label="Previous", style=discord.ButtonStyle.blurple)
    async def prev_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("This isn't your session!", ephemeral=True)
        if self.page > 0:
            self.page -= 1
            self.update_buttons()
            await interaction.response.edit_message(embed=self.build_embed(), view=self)

    @ui.button(label="Next", style=discord.ButtonStyle.blurple)
    async def next_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("This isn't your session!", ephemeral=True)
        if self.page < len(self.pages) - 1:
            self.page += 1
            self.update_buttons()
            await interaction.response.edit_message(embed=self.build_embed(), view=self)
    @ui.button(label="Previous", style=discord.ButtonStyle.blurple)
    async def prev_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("This isn't your session!", ephemeral=True)
        if self.page > 0:
            self.page -= 1
            self.update_buttons()
            await interaction.response.edit_message(embed=self.build_embed(), view=self)

    @ui.button(label="Next", style=discord.ButtonStyle.blurple)
    async def next_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("This isn't your session!", ephemeral=True)
        if self.page < len(self.pages) - 1:
            self.page += 1
            self.update_buttons()
            await interaction.response.edit_message(embed=self.build_embed(), view=self)

class BadgeSelect(ui.Select):
    def __init__(self, cog, user_id: str, unlocked: list[str], current_badge: str | None):
        options = [
            discord.SelectOption(
                label="None (Unequip Badge)",
                value="none",
                description="Hide your badge on the leaderboard, role, and nickname",
                default=(current_badge is None)
            )
        ]

        for ach_key in unlocked:
            info = ACHIEVEMENTS.get(ach_key)
            if info:
                options.append(
                    discord.SelectOption(
                        label=f"{info['badge']} {info['name']}",
                        value=ach_key,
                        description=info["description"][:100],
                        default=(current_badge == info["badge"])
                    )
                )

        super().__init__(
            placeholder="Choose a badge to equip...",
            min_values=1,
            max_values=1,
            options=options
        )
        self.cog = cog
        self.user_id = user_id

    async def callback(self, interaction: discord.Interaction):
        if str(interaction.user.id) != self.user_id:
            return await interaction.response.send_message("This isn't your badge menu!", ephemeral=True)

        choice = self.values[0]
        if choice == "none":
            chosen_key = None
            new_badge = None
            msg = "✅ Unequipped your active badge."
        else:
            chosen_key = choice
            info = ACHIEVEMENTS[choice]
            new_badge = info["badge"]
            msg = f"✅ Equipped **{info['badge']} {info['name']}**!"

        await db_execute(
            self.cog.pool,
            "UPDATE stats SET active_badge = $1 WHERE user_id = $2",
            new_badge, self.user_id
        )
        
        extra_notes = ""
        if isinstance(interaction.user, discord.Member):
            extra_notes = await apply_badge_role_and_nick(interaction.user, chosen_key)

        await interaction.response.edit_message(content=msg + extra_notes, embed=None, view=None)

class BadgeMenuView(ui.View):
    def __init__(self, cog, user_id: str, unlocked: list[str], current_badge: str | None):
        super().__init__(timeout=120)
        self.add_item(BadgeSelect(cog, user_id, unlocked, current_badge))

class BadgesCog(commands.Cog):
    def __init__(self, bot, pool):
        self.bot = bot
        self.pool = pool

    async def check_and_grant_auto_achievements(self, uid: str):
            row = await db_fetchrow(
            self.pool,
            "SELECT wins, unlocked_badges FROM stats WHERE user_id = $1",
            uid
            )
            if not row:
                return []

            unlocked = list(row["unlocked_badges"] or [])
            wins = row["wins"] or 0
            newly_unlocked = []

            if wins >= 1 and "firstvictory" not in unlocked and ACHIEVEMENTS["firstvictory"].get("obtainable", True):
                unlocked.append("firstvictory")
                newly_unlocked.append("firstvictory")

            if newly_unlocked:
                await db_execute(
                    self.pool,
                    "UPDATE stats SET unlocked_badges = $1 WHERE user_id = $2",
                    unlocked, uid
                )
            return newly_unlocked

    @commands.hybrid_command(description="View unlocked and locked achievements with completion percentage")
    async def achievements(self, ctx, player: discord.Member = None):
        await ctx.defer()
        target = player or ctx.author
        uid = str(target.id)

        await self.check_and_grant_auto_achievements(uid)

        row = await db_fetchrow(
            self.pool,
            "SELECT unlocked_badges FROM stats WHERE user_id = $1",
            uid
        )


        unlocked = list(row["unlocked_badges"] or []) if row else []
        view = AchievementsView(ctx, target, unlocked)
        await ctx.send(embed=view.build_embed(), view=view)

    @commands.hybrid_command(description="Equip or unequip an unlocked badge")
    async def badges(self, ctx):
        await ctx.defer()
        uid = str(ctx.author.id)

        await self.check_and_grant_auto_achievements(uid)

        row = await db_fetchrow(
            self.pool,
            "SELECT unlocked_badges, active_badge FROM stats WHERE user_id = $1",
            uid
        )

        unlocked = list(row["unlocked_badges"] or []) if row else []
        current_badge = row["active_badge"] if row else None

        if not unlocked:
            return await ctx.send("🔒 You haven't unlocked any badges yet! Check `/achievements` to see what you can earn.")

        embed = discord.Embed(
            title=f"🏷️ Equip a Badge — {ctx.author.display_name}",
            description=f"**Currently Equipped:** {current_badge or 'None'}\nSelect a badge from the dropdown below to update your stats, role color, and nickname.",
            color=discord.Color.dark_teal()
        )
        view = BadgeMenuView(self, uid, unlocked, current_badge)
        await ctx.send(embed=embed, view=view)

    @commands.hybrid_command(description="View details about a specific badge")
    async def infobadge(self, ctx, *, query: str):
        cleaned = query.strip().lower()
        stripped_brackets = cleaned.strip("[]")

        matched_key = None
        matched_info = None

        for key, info in ACHIEVEMENTS.items():
            badge_raw = info["badge"].lower()
            badge_inner = badge_raw.strip("[]")
            if (
                cleaned == key
                or cleaned == info["name"].lower()
                or cleaned == badge_raw
                or stripped_brackets == badge_inner
            ):
                matched_key = key
                matched_info = info
                break

        if not matched_info:
            return await ctx.send(f"❌ Could not find a badge matching `{query}`.")

        if matched_info.get("hidden", False):
            uid = str(ctx.author.id)
            row = await db_fetchrow(self.pool, "SELECT unlocked_badges FROM stats WHERE user_id = $1", uid)
            unlocked = list(row["unlocked_badges"] or []) if row else []
            if matched_key not in unlocked and not ctx.author.guild_permissions.administrator:
                return await ctx.send("🔒 That badge belongs to a hidden achievement!")

        hex_int = matched_info.get("color", 0x1ABC9C)
        rgb = ((hex_int >> 16) & 255, (hex_int >> 8) & 255, hex_int & 255)

        img = Image.new("RGB", (200, 200), rgb)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        color_file = discord.File(buffer, filename="badge_color.png")

        status = "✅ Obtainable" if matched_info.get("obtainable", True) else "❌ Unobtainable"
        embed = discord.Embed(
            description=(
                f"**BADGE:** {matched_info['badge']} ({status})\n\n"
                f"**ACHIEVEMENT:** {matched_info['name']}\n\n"
                f"**COLOR:** `#{hex_int:06X}`\n\n"
                f"**DESCRIPTION:** {matched_info['description']}"
            ),
            color=discord.Color(hex_int)
        )
        embed.set_thumbnail(url="attachment://badge_color.png")
        await ctx.send(embed=embed, file=color_file)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def achievementstats(self, ctx):
        """Admin command showing the number of achievements per status category and the overall total."""
        category_counts = {}
        for info in ACHIEVEMENTS.values():
            category = info.get("status", "Uncategorized")
            category_counts[category] = category_counts.get(category, 0) + 1

        total = len(ACHIEVEMENTS)
        lines = [f"**{cat}:** {count}" for cat, count in category_counts.items()]
        lines.append("━━━━━━━━━━━━━━━━━━━━")
        lines.append(f"**Total Amount:** {total}")

        embed = discord.Embed(
            title="Admin: Achievement Breakdown",
            description="\n".join(lines),
            color=discord.Color.dark_teal()
        )
        await ctx.send(embed=embed)
    
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def clearbadges(self, ctx, player: discord.User):
        """Clear all unlocked achievements, equipped badge, badge role, and nickname prefix for a user."""
        uid = str(player.id)
        row = await db_fetchrow(
            self.pool,
            "SELECT unlocked_badges, active_badge FROM stats WHERE user_id = $1",
            uid
        )
        if not row or (not row["unlocked_badges"] and not row["active_badge"]):
            return await ctx.send(f"⚠️ **{player.display_name}** has no badges or achievements to clear.")

        await db_execute(
            self.pool,
            "UPDATE stats SET unlocked_badges = '{}', active_badge = NULL WHERE user_id = $1",
            uid
        )

        extra_notes = ""
        member = ctx.guild.get_member(player.id) if ctx.guild else None
        if member:
            extra_notes = await apply_badge_role_and_nick(member, None)

        await ctx.send(f"✅ Cleared all badges and achievements for **{player.display_name}**.{extra_notes}")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def giveachievement(self, ctx, player: discord.User, achievement_id: str):
        key = achievement_id.lower()
        if key not in ACHIEVEMENTS:
            valid = ", ".join(f"`{k}`" for k in ACHIEVEMENTS.keys())
            return await ctx.send(f"❌ Unknown achievement `{key}`. Valid IDs: {valid}")

        uid = str(player.id)
        row = await db_fetchrow(self.pool, "SELECT unlocked_badges FROM stats WHERE user_id = $1", uid)
        unlocked = list(row["unlocked_badges"] or []) if row else []

        if key in unlocked:
            return await ctx.send(f"⚠️ **{player.display_name}** already has **{ACHIEVEMENTS[key]['name']}**.")

        unlocked.append(key)
        await db_execute(
            self.pool,
            """
            INSERT INTO stats (user_id, unlocked_badges)
            VALUES ($1, $2)
            ON CONFLICT (user_id) DO UPDATE
            SET unlocked_badges = EXCLUDED.unlocked_badges
            """,
            uid, unlocked
        )

        info = ACHIEVEMENTS[key]
        await ctx.send(f"✅ Granted **{info['badge']} {info['name']}** to **{player.display_name}**! They can equip it using `!badges or /badges`.")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def removeachievement(self, ctx, player: discord.User, achievement_id: str):
        key = achievement_id.lower()
        if key not in ACHIEVEMENTS:
            valid = ", ".join(f"`{k}`" for k in ACHIEVEMENTS.keys())
            return await ctx.send(f"❌ Unknown achievement `{key}`. Valid IDs: {valid}")

        uid = str(player.id)
        row = await db_fetchrow(
            self.pool,
            "SELECT unlocked_badges, active_badge FROM stats WHERE user_id = $1",
            uid
        )
        if not row or key not in (row["unlocked_badges"] or []):
            return await ctx.send(f"⚠️ **{player.display_name}** does not have **{ACHIEVEMENTS[key]['name']}**.")

        unlocked = [k for k in row["unlocked_badges"] if k != key]
        active_badge = row["active_badge"]
        was_equipped = (active_badge == ACHIEVEMENTS[key]["badge"])
        if was_equipped:
            active_badge = None

        await db_execute(
            self.pool,
            "UPDATE stats SET unlocked_badges = $1, active_badge = $2 WHERE user_id = $3",
            unlocked, active_badge, uid
        )

        member = ctx.guild.get_member(player.id) if ctx.guild else None
        if was_equipped and member:
            await apply_badge_role_and_nick(member, None)

        info = ACHIEVEMENTS[key]
        await ctx.send(f"✅ Revoked **{info['badge']} {info['name']}** from **{player.display_name}**.")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def debugachievements(self, ctx):
        """Admin debug view listing all achievements and their raw metadata (3 per page)."""
        view = DebugAchievementsView(ctx)
        await ctx.send(embed=view.build_embed(), view=view)

async def setup(bot):
    await bot.add_cog(BadgesCog(bot, bot.pool))
