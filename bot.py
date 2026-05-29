import os
import json
import copy
import asyncio
import discord
from discord import app_commands
from discord.ext import commands
from typing import Literal

DATA_FILE = "data.json"

DEFAULT_DATA = {
    "checklist": [],
    "alert_enabled": True,
    "alert_message": None,
    "language": "ENG",
    "monitored_channels": [],
    "monitor_all": False,
    "log_channel": None,
}

STRINGS = {
    "ENG": {
        "add_added":              "Added: {words}",
        "add_skipped":            "Already in checklist (skipped): {words}",
        "remove_removed":         "Removed: {words}",
        "remove_not_found":       "Not in checklist (skipped): {words}",
        "input_empty":            "No valid phrases provided.",
        "clear_confirm":          "Are you sure you want to clear the entire checklist? This cannot be undone.",
        "clear_done":             "Checklist cleared.",
        "clear_cancelled":        "Clear cancelled.",
        "list_empty":             "The checklist is empty.",
        "list_header":            "**Checklist phrases:**",
        "alert_enabled":          "Alerts are now **enabled**.",
        "alert_disabled":         "Alerts are now **disabled**.",
        "alert_message_updated":  "Alert message updated to:\n> {message}",
        "alert_message_reset":    "Alert message reset to default.",
        "language_set":           "Language set to **{lang}**.",
        "default_alert":          "⚠️ Caught {user} saying the banned phrase: {word} — {message_link}",
        "monitor_added":          "✅ This channel is now being monitored.",
        "monitor_already":        "This channel is already being monitored.",
        "no_monitor_removed":     "🚫 This channel is no longer being monitored.",
        "no_monitor_not_found":   "This channel is not in the monitoring list.",
        "monitor_all_enabled":    "✅ Now monitoring all channels.",
        "monitor_all_disabled":   "✅ Switched back to specific channel monitoring.",
        "log_channel_set":        "✅ Log channel set to this channel.",
        "log_channel_reset":      "✅ Log channel removed. Alerts will appear in the monitored channel.",
        "status_title":           "**Bot Status**",
        "status_alerts":          "🔔 Alerts: **{state}**",
        "status_alerts_on":       "Enabled",
        "status_alerts_off":      "Disabled",
        "status_mode":            "📡 Mode: **{mode}**",
        "status_mode_all":        "All channels",
        "status_mode_specific":   "Specific channels",
        "status_log_channel":     "📋 Log channel: <#{channel}>",
        "status_log_channel_none": "📋 Log channel: _(none)_",
        "status_channels_header": "**Monitored channels:**",
        "status_channels_none":   "_(none)_",
        "status_here":            "← here",
        "status_checklist":       "📝 Checklist: **{count}** phrase(s)",
        "status_alert_custom":    "💬 Alert message: _{message}_",
        "status_alert_default":   "💬 Alert message: _(default)_",
        "confirm_label":          "Confirm",
        "cancel_label":           "Cancel",
    },
    "CHT": {
        "add_added":              "已新增：{words}",
        "add_skipped":            "已在清單中（略過）：{words}",
        "remove_removed":         "已移除：{words}",
        "remove_not_found":       "不在清單中（略過）：{words}",
        "input_empty":            "未提供有效詞彙。",
        "clear_confirm":          "確定要清除所有詞彙嗎？此操作無法復原。",
        "clear_done":             "已清除所有詞彙。",
        "clear_cancelled":        "已取消清除。",
        "list_empty":             "檢查清單為空。",
        "list_header":            "**清單詞彙：**",
        "alert_enabled":          "警告訊息已**啟用**。",
        "alert_disabled":         "警告訊息已**停用**。",
        "alert_message_updated":  "警告訊息已更新為：\n> {message}",
        "alert_message_reset":    "警告訊息已重設為預設值。",
        "language_set":           "語言已設定為 **{lang}**。",
        "default_alert":          "⚠️ 抓到 {user} 說了禁語：{word} — {message_link}",
        "monitor_added":          "✅ 此頻道已加入監控。",
        "monitor_already":        "此頻道已在監控清單中。",
        "no_monitor_removed":     "🚫 此頻道已從監控中移除。",
        "no_monitor_not_found":   "此頻道不在監控清單中。",
        "monitor_all_enabled":    "✅ 現在監控所有頻道。",
        "monitor_all_disabled":   "✅ 已切換回指定頻道監控模式。",
        "log_channel_set":        "✅ 記錄頻道已設為此頻道。",
        "log_channel_reset":      "✅ 已移除記錄頻道，警告將顯示於監控頻道中。",
        "status_title":           "**機器人狀態**",
        "status_alerts":          "🔔 警告：**{state}**",
        "status_alerts_on":       "已啟用",
        "status_alerts_off":      "已停用",
        "status_mode":            "📡 模式：**{mode}**",
        "status_mode_all":        "所有頻道",
        "status_mode_specific":   "指定頻道",
        "status_log_channel":     "📋 記錄頻道：<#{channel}>",
        "status_log_channel_none": "📋 記錄頻道：_(無)_",
        "status_channels_header": "**監控頻道：**",
        "status_channels_none":   "_(無)_",
        "status_here":            "← 這裡",
        "status_checklist":       "📝 清單：**{count}** 個詞彙",
        "status_alert_custom":    "💬 警告訊息：_{message}_",
        "status_alert_default":   "💬 警告訊息：_(預設)_",
        "confirm_label":          "確認",
        "cancel_label":           "取消",
    },
}

all_data: dict[str, dict] = {}
_save_lock = asyncio.Lock()


def load_all_data() -> dict[str, dict]:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            print(f"Warning: could not load {DATA_FILE}: {e}. Starting with empty data.")
    return {}


async def save_all_data():
    async with _save_lock:
        def _write():
            tmp = DATA_FILE + ".tmp"
            with open(tmp, "w") as f:
                json.dump(all_data, f, indent=2)
            os.replace(tmp, DATA_FILE)
        await asyncio.to_thread(_write)


def get_guild_data(guild_id: int) -> dict:
    key = str(guild_id)
    if key not in all_data:
        all_data[key] = copy.deepcopy(DEFAULT_DATA)
    else:
        for k, v in DEFAULT_DATA.items():
            if k not in all_data[key]:
                all_data[key][k] = copy.deepcopy(v)
    return all_data[key]


def t(key: str, guild_id: int) -> str:
    gdata = get_guild_data(guild_id)
    lang = gdata.get("language", "ENG")
    if lang not in STRINGS:
        lang = "ENG"
    return STRINGS[lang][key]


intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)
all_data = load_all_data()


@bot.event
async def on_ready():
    try:
        await bot.tree.sync()
    except Exception as e:
        print(f"Failed to sync commands: {e}")
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_guild_remove(guild: discord.Guild):
    key = str(guild.id)
    if key in all_data:
        del all_data[key]
        await save_all_data()


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or message.guild is None:
        return

    gdata = get_guild_data(message.guild.id)

    if not gdata["alert_enabled"]:
        return

    if not gdata.get("monitor_all", False):
        if message.channel.id not in gdata.get("monitored_channels", []):
            return

    content_lower = message.content.lower()
    matched = [word for word in gdata["checklist"] if word.lower() in content_lower]

    if matched:
        template = gdata["alert_message"] or t("default_alert", message.guild.id)
        words_str = ", ".join(f"**{w}**" for w in matched)
        alert = (template
                 .replace("{word}", words_str)
                 .replace("{user}", message.author.mention)
                 .replace("{channel}", message.channel.mention)
                 .replace("{message_link}", message.jump_url))

        MAX_MSG = 2000
        log_channel_id = gdata.get("log_channel")
        if log_channel_id:
            log_ch = message.guild.get_channel(log_channel_id)
            if log_ch is None:
                print(f"Warning: log channel {log_channel_id} not found in guild {message.guild.id}; falling back to source channel.")
            target = log_ch or message.channel
            suffix = f" ({message.channel.mention})" if log_ch and "{channel}" not in template else ""
            text = f"{alert}{suffix}"
            if len(text) > MAX_MSG:
                text = text[:MAX_MSG - 3] + "..."
            try:
                await target.send(text, allowed_mentions=discord.AllowedMentions.none())
            except discord.HTTPException as e:
                print(f"Failed to send alert in guild {message.guild.id}: {e}")
        else:
            text = alert if len(alert) <= MAX_MSG else alert[:MAX_MSG - 3] + "..."
            try:
                await message.channel.send(text, allowed_mentions=discord.AllowedMentions.none())
            except discord.HTTPException as e:
                print(f"Failed to send alert in guild {message.guild.id}: {e}")


class ConfirmClearView(discord.ui.View):
    def __init__(self, gid: int, interaction: discord.Interaction):
        super().__init__(timeout=30)
        self.gid = gid
        self.source_interaction = interaction
        confirm_label = t("confirm_label", gid)
        cancel_label = t("cancel_label", gid)

        confirm_btn = discord.ui.Button(label=confirm_label, style=discord.ButtonStyle.danger)
        cancel_btn = discord.ui.Button(label=cancel_label, style=discord.ButtonStyle.secondary)
        confirm_btn.callback = self._confirm
        cancel_btn.callback = self._cancel
        self.add_item(confirm_btn)
        self.add_item(cancel_btn)

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True
        try:
            await self.source_interaction.edit_original_response(view=self)
        except discord.NotFound:
            pass

    async def _confirm(self, interaction: discord.Interaction):
        self.stop()
        gdata = get_guild_data(self.gid)
        gdata["checklist"] = []
        await save_all_data()
        await interaction.response.edit_message(content=t("clear_done", self.gid), view=None)

    async def _cancel(self, interaction: discord.Interaction):
        self.stop()
        await interaction.response.edit_message(content=t("clear_cancelled", self.gid), view=None)


@bot.tree.command(name="add", description="Add one or more phrases to the checklist (comma-separated)")
@app_commands.describe(words="Phrases to add, e.g. foo, bar baz, qux")
@app_commands.default_permissions(administrator=True)
async def add_word(interaction: discord.Interaction, words: str):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    inputs = [w.strip() for w in words.split(",") if w.strip()]
    if not inputs:
        await interaction.response.send_message(t("input_empty", gid), ephemeral=True)
        return
    checklist_lower = [c.lower() for c in gdata["checklist"]]
    existing = [w for w in inputs if w.lower() in checklist_lower]
    new = [w for w in inputs if w.lower() not in checklist_lower]

    gdata["checklist"].extend(new)
    if new:
        await save_all_data()

    lines = []
    if new:
        lines.append(t("add_added", gid).format(words=", ".join(f"`{w}`" for w in new)))
    if existing:
        lines.append(t("add_skipped", gid).format(words=", ".join(f"`{w}`" for w in existing)))
    await interaction.response.send_message("\n".join(lines), ephemeral=True)


@bot.tree.command(name="remove", description="Remove one or more phrases from the checklist (comma-separated)")
@app_commands.describe(words="Phrases to remove, e.g. foo, bar baz, qux")
@app_commands.default_permissions(administrator=True)
async def delete_word(interaction: discord.Interaction, words: str):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    inputs = [w.strip() for w in words.split(",") if w.strip()]
    if not inputs:
        await interaction.response.send_message(t("input_empty", gid), ephemeral=True)
        return
    removed, not_found = [], []

    for word in inputs:
        match = next((w for w in gdata["checklist"] if w.lower() == word.lower()), None)
        if match:
            gdata["checklist"].remove(match)
            removed.append(match)
        else:
            not_found.append(word)

    if removed:
        await save_all_data()

    lines = []
    if removed:
        lines.append(t("remove_removed", gid).format(words=", ".join(f"`{w}`" for w in removed)))
    if not_found:
        lines.append(t("remove_not_found", gid).format(words=", ".join(f"`{w}`" for w in not_found)))
    await interaction.response.send_message("\n".join(lines), ephemeral=True)


@bot.tree.command(name="clear", description="Clear all phrases from the checklist")
@app_commands.default_permissions(administrator=True)
async def clear_words(interaction: discord.Interaction):
    gid = interaction.guild_id
    view = ConfirmClearView(gid, interaction)
    await interaction.response.send_message(t("clear_confirm", gid), view=view, ephemeral=True)


@bot.tree.command(name="list", description="Show all phrases in the checklist")
@app_commands.default_permissions(administrator=True)
async def list_words(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    if not gdata["checklist"]:
        await interaction.response.send_message(t("list_empty", gid), ephemeral=True)
        return
    header = t("list_header", gid)
    lines = [f"• {w}" for w in gdata["checklist"]]
    chunks = []
    current = [header]
    current_len = len(header)
    for line in lines:
        if current_len + 1 + len(line) > 2000:
            chunks.append("\n".join(current))
            current = [line]
            current_len = len(line)
        else:
            current.append(line)
            current_len += 1 + len(line)
    chunks.append("\n".join(current))
    await interaction.response.send_message(chunks[0], ephemeral=True)
    for chunk in chunks[1:]:
        await interaction.followup.send(chunk, ephemeral=True)


@bot.tree.command(name="enable_alert", description="Enable alert messages for flagged phrases")
@app_commands.default_permissions(administrator=True)
async def enable_alert(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    gdata["alert_enabled"] = True
    await save_all_data()
    await interaction.response.send_message(t("alert_enabled", gid), ephemeral=True)


@bot.tree.command(name="disable_alert", description="Disable alert messages")
@app_commands.default_permissions(administrator=True)
async def disable_alert(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    gdata["alert_enabled"] = False
    await save_all_data()
    await interaction.response.send_message(t("alert_disabled", gid), ephemeral=True)


@bot.tree.command(name="set_alert_message", description="Set the alert message (placeholders: {word}, {user}, {channel}, {message_link})")
@app_commands.describe(message="Alert message template, e.g. 'Flagged in {channel}: {word} by {user} — {message_link}'")
@app_commands.default_permissions(administrator=True)
async def set_alert_message(interaction: discord.Interaction, message: str):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    gdata["alert_message"] = message
    await save_all_data()
    await interaction.response.send_message(
        t("alert_message_updated", gid).format(message=message), ephemeral=True
    )


@bot.tree.command(name="reset_alert_message", description="Reset alert message back to default")
@app_commands.default_permissions(administrator=True)
async def reset_alert_message(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    gdata["alert_message"] = None
    await save_all_data()
    await interaction.response.send_message(t("alert_message_reset", gid), ephemeral=True)


@bot.tree.command(name="set_language", description="Change the bot language (affects bot responses only)")
@app_commands.describe(lang="Language to switch to")
@app_commands.default_permissions(administrator=True)
async def set_language(interaction: discord.Interaction, lang: Literal["ENG", "CHT"]):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    gdata["language"] = lang
    await save_all_data()
    await interaction.response.send_message(t("language_set", gid).format(lang=lang), ephemeral=True)


@bot.tree.command(name="monitor", description="Add current channel to the monitoring list")
@app_commands.default_permissions(administrator=True)
async def monitor_channel(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    channel_id = interaction.channel_id
    if channel_id in gdata["monitored_channels"]:
        await interaction.response.send_message(t("monitor_already", gid), ephemeral=True)
    else:
        gdata["monitored_channels"].append(channel_id)
        await save_all_data()
        await interaction.response.send_message(t("monitor_added", gid), ephemeral=True)


@bot.tree.command(name="no_monitor", description="Remove current channel from the monitoring list")
@app_commands.default_permissions(administrator=True)
async def no_monitor_channel(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    channel_id = interaction.channel_id
    if channel_id in gdata["monitored_channels"]:
        gdata["monitored_channels"].remove(channel_id)
        await save_all_data()
        await interaction.response.send_message(t("no_monitor_removed", gid), ephemeral=True)
    else:
        await interaction.response.send_message(t("no_monitor_not_found", gid), ephemeral=True)


@bot.tree.command(name="monitor_all", description="Monitor all channels")
@app_commands.default_permissions(administrator=True)
async def monitor_all_channels(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    gdata["monitor_all"] = True
    await save_all_data()
    await interaction.response.send_message(t("monitor_all_enabled", gid), ephemeral=True)


@bot.tree.command(name="no_monitor_all", description="Stop monitoring all channels (switch back to specific channels)")
@app_commands.default_permissions(administrator=True)
async def no_monitor_all_channels(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    gdata["monitor_all"] = False
    await save_all_data()
    await interaction.response.send_message(t("monitor_all_disabled", gid), ephemeral=True)


@bot.tree.command(name="set_log_channel", description="Set this channel as the log channel for alerts")
@app_commands.default_permissions(administrator=True)
async def set_log_channel(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    gdata["log_channel"] = interaction.channel_id
    await save_all_data()
    await interaction.response.send_message(t("log_channel_set", gid), ephemeral=True)


@bot.tree.command(name="reset_log_channel", description="Remove the log channel (alerts go back to the monitored channel)")
@app_commands.default_permissions(administrator=True)
async def reset_log_channel(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    gdata["log_channel"] = None
    await save_all_data()
    await interaction.response.send_message(t("log_channel_reset", gid), ephemeral=True)


@bot.tree.command(name="status", description="Show monitoring status")
@app_commands.default_permissions(administrator=True)
async def status(interaction: discord.Interaction):
    gid = interaction.guild_id
    gdata = get_guild_data(gid)
    channel_id = interaction.channel_id
    alert_state = t("status_alerts_on", gid) if gdata["alert_enabled"] else t("status_alerts_off", gid)
    mode = t("status_mode_all", gid) if gdata.get("monitor_all", False) else t("status_mode_specific", gid)
    monitored = gdata.get("monitored_channels", [])
    log_channel_id = gdata.get("log_channel")

    lines = [
        t("status_title", gid),
        t("status_alerts", gid).format(state=alert_state),
        t("status_mode", gid).format(mode=mode),
    ]

    if log_channel_id:
        lines.append(t("status_log_channel", gid).format(channel=log_channel_id))
    else:
        lines.append(t("status_log_channel_none", gid))

    lines.append(t("status_checklist", gid).format(count=len(gdata["checklist"])))

    if gdata["alert_message"]:
        preview = gdata["alert_message"]
        if len(preview) > 60:
            preview = preview[:57] + "..."
        lines.append(t("status_alert_custom", gid).format(message=preview))
    else:
        lines.append(t("status_alert_default", gid))

    lines += ["", t("status_channels_header", gid)]

    if monitored:
        for cid in monitored:
            marker = f"  {t('status_here', gid)}" if cid == channel_id else ""
            lines.append(f"• <#{cid}>{marker}")
    else:
        lines.append(t("status_channels_none", gid))

    chunks = []
    current = [lines[0]]
    current_len = len(lines[0])
    for line in lines[1:]:
        if current_len + 1 + len(line) > 2000:
            chunks.append("\n".join(current))
            current = [line]
            current_len = len(line)
        else:
            current.append(line)
            current_len += 1 + len(line)
    chunks.append("\n".join(current))
    await interaction.response.send_message(chunks[0], ephemeral=True)
    for chunk in chunks[1:]:
        await interaction.followup.send(chunk, ephemeral=True)


CONFIG_FILE = "config.json"


def load_token() -> str:
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                cfg = json.load(f)
            if isinstance(cfg, dict):
                token = cfg.get("token", "").strip()
                if token:
                    return token
        except (json.JSONDecodeError, OSError) as e:
            print(f"Warning: could not read {CONFIG_FILE}: {e}")
    token = os.environ.get("DISCORD_TOKEN", "").strip()
    if token:
        return token
    raise RuntimeError("Bot token not set. Add it to config.json or set DISCORD_TOKEN env var.")


if __name__ == "__main__":
    bot.run(load_token())
