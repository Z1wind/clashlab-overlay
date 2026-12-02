<div align="center">

# ClashLab · 部落衝突戰術視覺化（COC 戰術視覺化）

繁體中文 · 简体中文（部落冲突战术可视化） · English（Clash of Clans tactical visualization） · HUD 覆蓋層 · 陣型辨識 · 防守評分

**進程外 · 零注入 · 只看畫面** —— 偵察截圖 → 標定 → 識別 → 防守評分 → 戰術圖 → 即時 HUD。

[![License: MIT](https://img.shields.io/badge/license-MIT-3da639.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-3776ab.svg)](requirements.txt)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078d4.svg)]()

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md)

</div>

> **非官方工具**：與 Supercell 無關聯，可能違反遊戲 ToS，請自行評估風險，勿用於競技賽事。
> 無遙測、無伺服器、無帳號、不讀遊戲記憶體、不注入進程。MIT 授權。

![PANEL 面板](docs/screenshots/panel.png)

## 它做什麼

| 能力 | 說明 |
|---|---|
| 🖥 **即時 HUD 覆蓋層** | 在遊戲視窗上疊加走位線、巨箭區域、目標標記；滑鼠穿透，不擋操作 |
| 🎯 **地圖標定** | 44×44 DLT 單應，視窗變化自動重標定 |
| 📊 **佈局防守評分** | 7 項指標加權 → 0–100 + S/A/B/C/D/F，弱點帶方位 |
| 🧠 **弱點 → 戰術** | 大本營偏心 / 對空 / 對地覆蓋 → 自動生成進攻簡報 |
| 🏹 **女王穿雲箭區域候選** | 撒兵環 + 箭線 + 被穿防空聚類成 2–4 個候選區域 |
| 🧭 **英雄走位推薦** | 巨箭後走位 + 承傷估算 + 技能時機 |
| 🗺 **2D 推演** | 候選落點與預估摧毀率 |
| ⚡ **擷取通道** | Win32 PrintWindow / scrcpy / ADB 自動選擇 |

## 下載（v0.3.9）

| 檔案 | 大小 | 說明 |
|---|---|---|
| [ClashLabOverlay_v1.2.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2.exe) | 109,353,578 B | **戰術視覺化覆蓋層（主體）** |
| [ClashLabOverlay_v1.2_config.zip](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2_config.zip) | 18,041 B | 覆蓋層設定包 |
| [ClashLabAnnotator_v6.3.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabAnnotator_v6.3.exe) | 217,640,646 B | 配套標註器（為識別打標，可選） |

## 快速開始

    git clone https://github.com/Z1wind/clashlab-overlay.git
    cd clashlab-overlay
    python -m pip install -r requirements.txt

    # 覆蓋層（8 秒自退，方便先驗證繪製鏈路）
    python run_overlay.py --show --mode HUD --always-on-top --run-seconds 8

    # 單元測試
    python -m unittest discover -s tests

**標定流程**：用配套標註器在偵察圖上點四角 → 點「匯出 HUD 標定」→ 覆蓋層啟動時自動採用。
詳見 [docs/CALIB_FLOW.md](docs/CALIB_FLOW.md)。

## 配套：陣型標註器

給識別模型打標用的工具（200 圖庫 · 四角標定 · 自動預標註 · 快捷鍵 · 匯出 JSON）。
用法、快捷鍵、模型指標見 [annotator/README.md](annotator/README.md)。

## 識別模型（服務於戰術分析）

42 個基地（TH15×10 + TH16×32，共 3,828 個建築實例）/ 40 類；類型準確率約 99%，精確落格 68.2%，建築覆蓋 87.5%（訓練集內口徑）。
重訓方法見 [docs/RETRAIN.md](docs/RETRAIN.md)。

## 儲存庫結構

    clashlab/          戰術分析、覆蓋層、識別核心
    tools/             工具腳本
    annotator/         配套：陣型標註器（桌面 EXE / 訓練 / 圖庫建置）
    models/            識別模型（hybrid_*）+ 歷史快照
    dataset/labels/    人工標註資料
    docs/              標定流程、重訓
    tests/             單元測試

## 資料來源與致謝

- 陣型佈局參考：[coclayout.com](https://coclayout.com/zh-CN)
- 評分指標移植自 [clash-blueprint-engine](https://github.com/koniz-dev/clash-blueprint-engine)（MIT）
- 佈局校驗參考 [clash-of-clans-base-validator](https://github.com/Peter537/clash-of-clans-base-validator)（MIT）
- 建築素材 / 官方中文文本：[ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets)

## 已知限制

- 牆線自動擷取未做，隔間/牆體兩項評分暫 N/A；
- 英雄走位、公爵戰術為啟發式推薦，不保證勝率；
- 僅 Windows 實測（雷電 1280×720）；scrcpy / ADB 為備援通道；
- 識別精度受標註量限制，新等級（TH13/14/17/18）暫無對應模型。

## 免責聲明

僅供學習與研究。請遵守 Supercell 服務條款與當地法律；使用後果自負。歷史進度見 [CHANGELOG.md](CHANGELOG.md)。
