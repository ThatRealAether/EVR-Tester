import discord
from discord import ui
from discord.ext import commands

ACHIEVEMENTS = {
    "tester": {
        "name": "Tester",
        "badge": "[🔧]",
        "description": "Be significant during the testing phase of The Zenith",
        "hidden": True,
        "obtainable": False
    },
    "first_win": {
        "name": "First Victory",
        "badge": "[🏆]",
        "description": "Win your first event.",
        "hidden": False,
        "obtainable": True
    },
    "commonfolk": {
        "name": "Commonfolk",
        "badge": "[🧑‍🦲]",
        "description": "Consistently attend events for a stretched period of time.",
        "hidden": False,
        "obtainable": True
    }
}

class AchievementsView(ui.View):
    def __init__(self, ctx, target_user: discord.User, unlocked: list[str]):
        super().__init__(timeout=180)
        self.ctx = ctx
        self.target_user = target_user
        self.page = 0

        valid_unlocked = [k for k in unlocked if k in ACHIEVEMENTS]
        public_keys = [k for k, v in ACHIEVEMENTS.items() if not v.get("hidden", False)]
        unlocked_hidden = [k for k in valid_unlocked if ACHIEVEMENTS[k].get("hidden", False)]
        locked_hidden_count = sum(
            1 for k, v in ACHIEVEMENTS.items()
            if v.get("hidden", False) and k not in valid_unlocked
        )

        self.earned_count = len(valid_unlocked)
        self.total_count = len(public_keys) + len(unlocked_hidden)
        self.percentage = round((self.earned_count / self.total_count) * 100, 1) if self.total_count > 0 else 0.0

        locked_visible = [k for k in public_keys if k not in valid_unlocked]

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
        header = (
            f"**Earned:** {self.earned_count} / {self.total_count} (**{self.percentage}%**)\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"### {section_title}\n\n"
        )
        embed = discord.Embed(
            title=f"🎖️ {self.target_user.display_name}'s Achievements",
            description=header + "\n\n".join(lines),
            color=discord.Color.dark_teal()
        )
        embed.set_footer(text=f"Page {self.page + 1}/{len(self.pages)} • Use /badges to equip unlocked badges")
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

class BadgeSelect(ui.Select):
    def __init__(self, cog, user_id: str, unlocked: list[str], current_badge: str | None):
        options = [
            discord.SelectOption(
                label="None (Unequip Badge)",
                value="none",
                description="Hide your badge on the leaderboard and stats",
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
            new_badge = None
            msg = "✅ Unequipped your active badge."
        else:
            info = ACHIEVEMENTS[choice]
            new_badge = info["badge"]
            msg = f"✅ Equipped **{info['badge']} {info['name']}**!"

        async with self.cog.pool.acquire() as conn:
            await conn.execute(
                "UPDATE stats SET active_badge = $1 WHERE user_id = $2",
                new_badge, self.user_id
            )

        await interaction.response.edit_message(content=msg, view=None)

class BadgeMenuView(ui.View):
    def __init__(self, cog, user_id: str, unlocked: list[str], current_badge: str | None):
        super().__init__(timeout=120)
        self.add_item(BadgeSelect(cog, user_id, unlocked, current_badge))

class BadgesCog(commands.Cog):
    def __init__(self, bot, pool):
        self.bot = bot
        self.pool = pool

    async def check_and_grant_auto_achievements(self, uid: str):
        """Automatically unlock stat-based achievements for a user."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT wins, unlocked_badges FROM stats WHERE user_id = $1",
                uid
            )
            if not row:
                return []

            unlocked = list(row["unlocked_badges"] or [])
            wins = row["wins"] or 0
            newly_unlocked = []

            if wins >= 1 and "first_win" not in unlocked and ACHIEVEMENTS["first_win"].get("obtainable", True):
                unlocked.append("first_win")
                newly_unlocked.append("first_win")

            if newly_unlocked:
                await conn.execute(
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

        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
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

        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT unlocked_badges, active_badge FROM stats WHERE user_id = $1",
                uid
            )

        unlocked = list(row["unlocked_badges"] or []) if row else []
        current_badge = row["active_badge"] if row else None

        if not unlocked:
            return await ctx.send("🔒 You haven't unlocked any badges yet! Check `/achievements` to see what you can earn.")

        embed = discord.Embed(
            title=f"🏷️ Equip a Badge — {ctx.author.display_name}",
            description=f"**Currently Equipped:** {current_badge or 'None'}\nSelect a badge from the dropdown below to display next to your name.",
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
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow("SELECT unlocked_badges FROM stats WHERE user_id = $1", uid)
                unlocked = list(row["unlocked_badges"] or []) if row else []
            if matched_key not in unlocked and not ctx.author.guild_permissions.administrator:
                return await ctx.send("🔒 That badge belongs to a hidden achievement!")

        status = "✅ Obtainable" if matched_info.get("obtainable", True) else "❌ Unobtainable"
        embed = discord.Embed(
            description=(
                f"**BADGE:** {matched_info['badge']} ({status})\n\n"
                f"**ACHIEVEMENT:** {matched_info['name']}\n\n"
                f"**DESCRIPTION:** {matched_info['description']}"
            ),
            color=discord.Color.dark_teal()
        )
        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def giveachievement(self, ctx, player: discord.User, achievement_id: str):
        """Manually grant an achievement (e.g., !giveachievement @User tester)"""
        key = achievement_id.lower()
        if key not in ACHIEVEMENTS:
            valid = ", ".join(f"`{k}`" for k in ACHIEVEMENTS.keys())
            return await ctx.send(f"❌ Unknown achievement `{key}`. Valid IDs: {valid}")

        uid = str(player.id)
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("SELECT unlocked_badges FROM stats WHERE user_id = $1", uid)
            unlocked = list(row["unlocked_badges"] or []) if row else []

            if key in unlocked:
                return await ctx.send(f"⚠️ **{player.display_name}** already has **{ACHIEVEMENTS[key]['name']}**.")

            unlocked.append(key)
            await conn.execute(
                """
                INSERT INTO stats (user_id, unlocked_badges)
                VALUES ($1, $2)
                ON CONFLICT (user_id) DO UPDATE
                SET unlocked_badges = EXCLUDED.unlocked_badges
                """,
                uid, unlocked
            )

        info = ACHIEVEMENTS[key]
        await ctx.send(f"✅ Granted **{info['badge']} {info['name']}** to **{player.display_name}**! They can equip it using `/badges`.")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def revokeachievement(self, ctx, player: discord.User, achievement_id: str):
        """Remove an achievement from a user and unequip its badge if active"""
        key = achievement_id.lower()
        if key not in ACHIEVEMENTS:
            valid = ", ".join(f"`{k}`" for k in ACHIEVEMENTS.keys())
            return await ctx.send(f"❌ Unknown achievement `{key}`. Valid IDs: {valid}")

        uid = str(player.id)
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT unlocked_badges, active_badge FROM stats WHERE user_id = $1",
                uid
            )
            if not row or key not in (row["unlocked_badges"] or []):
                return await ctx.send(f"⚠️ **{player.display_name}** does not have **{ACHIEVEMENTS[key]['name']}**.")

            unlocked = [k for k in row["unlocked_badges"] if k != key]
            active_badge = row["active_badge"]
            if active_badge == ACHIEVEMENTS[key]["badge"]:
                active_badge = None

            await conn.execute(
                "UPDATE stats SET unlocked_badges = $1, active_badge = $2 WHERE user_id = $3",
                unlocked, active_badge, uid
            )

        info = ACHIEVEMENTS[key]
        await ctx.send(f"✅ Revoked **{info['badge']} {info['name']}** from **{player.display_name}**.")

async def setup(bot):
    await bot.add_cog(BadgesCog(bot, bot.pool))
