# Phrase Police

[English](README.md) | [繁體中文](README.zh-TW.md)

![Banner](assets/banner.png)

一個監控訊息中禁用詞彙並向伺服器發出警示的 Discord 機器人。
設定為**每個伺服器獨立**——每個伺服器都有自己的清單與設定。

---

## 安裝設定

### 1. 安裝相依套件

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 設定機器人 Token

將 `config.example.json` 複製為 `config.json` 並填入你的 Token：

```json
{
  "token": "YOUR_DISCORD_BOT_TOKEN_HERE"
}
```

或者，也可以設定 `DISCORD_TOKEN` 環境變數。

### 3. 啟用特殊權限

前往 [discord.com/developers/applications](https://discord.com/developers/applications)，選擇你的應用程式 → **Bot**，並啟用 **Message Content Intent**。

### 4. 執行

```bash
python3 bot.py
```

---

## 指令說明

### 詞彙清單

| 指令 | 說明 |
| ---- | ---- |
| `/add <phrases>` | 新增一或多個詞彙至清單（以逗號分隔） |
| `/remove <phrases>` | 從清單中移除一或多個詞彙（以逗號分隔） |
| `/clear` | 清除清單中的所有詞彙（需確認） |
| `/list` | 顯示清單中的所有詞彙 |

支援多字詞彙，使用逗號分隔各項目：

```text
/add hello world, bad phrase, foo
```

### 警示設定

| 指令 | 說明 |
| ---- | ---- |
| `/enable_alert` | 偵測到禁用詞彙時啟用警示訊息 |
| `/disable_alert` | 停用警示訊息 |
| `/set_alert_message <message>` | 設定自訂警示訊息 |
| `/reset_alert_message` | 將警示訊息重設為預設內容 |

**警示訊息佔位符：**

| 佔位符 | 替換內容 |
| ------ | -------- |
| `{word}` | 符合的詞彙（多個時以逗號分隔） |
| `{user}` | 觸發警示的使用者 mention |
| `{channel}` | 訊息所在頻道的 mention |
| `{message_link}` | 違規訊息的直接連結 |

範例：`Flagged in {channel}: {word} by {user} — {message_link}`

當單一訊息符合多個詞彙時，所有符合項目會彙整於同一則警示中。

### 頻道監控

| 指令 | 說明 |
| ---- | ---- |
| `/monitor` | 將目前頻道加入監控清單 |
| `/no_monitor` | 將目前頻道從監控清單中移除 |
| `/monitor_all` | 監控伺服器中的所有頻道 |
| `/no_monitor_all` | 停止監控所有頻道（切換回指定頻道模式） |
| `/set_log_channel` | 將所有警示重新導向至此頻道 |
| `/reset_log_channel` | 移除 log 頻道（警示回到監控頻道中發送） |
| `/status` | 顯示監控模式、警示狀態、log 頻道及清單數量 |

### 其他設定

| 指令 | 說明 |
| ---- | ---- |
| `/set_language <lang>` | 切換機器人回應語言——`ENG` 或 `CHT`（指令名稱固定為英文） |

---

## 監控運作方式

- 預設情況下，不監控任何頻道（機器人保持靜默）。
- 在欲監控的頻道中使用 `/monitor`，或使用 `/monitor_all` 監控全部頻道。
- 使用 `/no_monitor` 將特定頻道從監控中移除。
- `/status` 會顯示目前模式、log 頻道、清單數量、啟用中的警示訊息，並標示你執行指令的頻道。

### Log 頻道

在私人管理員頻道中使用 `/set_log_channel`，可將所有警示重新導向至該頻道，而非在偵測到詞彙的公開頻道中發送。設定 log 頻道後，每則警示會自動附上來源頻道資訊，方便管理員掌握上下文。使用 `/reset_log_channel` 可恢復為在各頻道內發送警示。

---

## 資料夾結構

```text
phrase-police/
├── assets/
│   ├── banner.png        # 橫幅圖片（由 Gemini 生成）
│   └── icon.png          # 機器人圖示（由 Gemini 生成）
├── bot.py                # 主程式
├── config.example.json   # Token 設定範本
├── config.json           # 你的 Token（已加入 .gitignore）
├── data.json             # 每伺服器的執行時期資料（已加入 .gitignore）
├── requirements.txt      # Python 相依套件
├── LICENSE
└── README.md
```

---

## 資料說明

所有設定儲存於 `data.json`，以伺服器 ID 為索引鍵。每個伺服器的資料包含：

| 欄位 | 說明 |
| ---- | ---- |
| `checklist` | 禁用詞彙清單 |
| `alert_enabled` | 是否啟用警示 |
| `alert_message` | 自訂警示範本，`null` 表示使用預設值 |
| `language` | 機器人回應語言（`ENG` 或 `CHT`） |
| `monitored_channels` | 監控中的頻道 ID 清單 |
| `monitor_all` | 是否監控所有頻道 |
| `log_channel` | 重新導向警示的頻道 ID，`null` 表示未設定 |

---

## 素材來源

`assets/` 中的圖片由 [Google Gemini](https://gemini.google.com) 生成。
本 README 由 [Claude](https://claude.ai) 生成。

---

## 授權條款

[MIT](LICENSE) © 2026 ychsieh95
