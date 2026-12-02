<div align="center">

# ClashLab · 部落冲突战术可视化（COC Tactical Visualization）

简体中文 · 繁體中文（部落衝突戰術視覺化） · Clash of Clans tactical visualization / HUD overlay · 阵型识别 · 防守评分

**进程外 · 零注入 · 只看画面** —— 侦察截图 → 标定 → 识别 → 防守评分 → 战术图 → 实时 HUD。

[![License: MIT](https://img.shields.io/badge/license-MIT-3da639.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-3776ab.svg)](requirements.txt)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078d4.svg)]()

简体中文 · [繁體中文](README.zh-TW.md) · [English](README.en.md)

</div>

> **非官方工具**：与 Supercell 无关联，可能违反游戏 ToS，请自行评估风险，勿用于竞技赛事。
> 无遥测、无服务器、无账号、不读游戏内存、不注入进程。MIT 许可。

![PANEL 面板](docs/screenshots/panel.png)

## 它做什么

| 能力 | 说明 |
|---|---|
| 🖥 **实时 HUD 覆盖层** | 游戏窗口上面叠加走位线、巨箭区域、目标标记；鼠标穿透，不挡操作 |
| 🎯 **地图标定** | 44×44 DLT 单应，窗口变化自动重标定 |
| 📊 **布局防守评分** | 7 项指标加权 → 0–100 + S/A/B/C/D/F，弱点带方位 |
| 🧠 **弱点 → 战术** | 大本营偏心 / 对空 / 对地覆盖 → 自动生成进攻简报 |
| 🏹 **女王穿云箭区域候选** | 撒兵环 + 箭线 + 被穿防空聚类成 2–4 个候选区域 |
| 🧭 **英雄走位推荐** | 巨箭后走位 + 承伤估算 + 技能时机 |
| 🗺 **2D 推演** | 候选落点与预估摧毁率 |
| ⚡ **抓帧通道** | Win32 PrintWindow / scrcpy / ADB 自动选择 |

## 下载（v0.3.9）

| 文件 | 大小 | 说明 |
|---|---|---|
| [ClashLabOverlay_v1.2.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2.exe) | 109,353,578 B | **战术可视化覆盖层（主体）** |
| [ClashLabOverlay_v1.2_config.zip](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2_config.zip) | 18,041 B | 覆盖层配置包 |
| [ClashLabAnnotator_v6.3.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabAnnotator_v6.3.exe) | 217,640,646 B | 配套标注器（为识别打标，可选） |

## 快速开始

    git clone https://github.com/Z1wind/clashlab-overlay.git
    cd clashlab-overlay
    python -m pip install -r requirements.txt

    # 覆盖层（8 秒自退，便于先验证绘制链路）
    python run_overlay.py --show --mode HUD --always-on-top --run-seconds 8

    # 单元测试
    python -m unittest discover -s tests

**标定流程**：用配套标注器在侦察图上点四角 → 点「导出 HUD 标定」→ 覆盖层启动时自动采用。
详见 [docs/CALIB_FLOW.md](docs/CALIB_FLOW.md)。

## 配套：阵型标注器

给识别模型打标用的工具（200 图库 · 四角标定 · 自动预标注 · 快捷键 · 导出 JSON）。
用法、快捷键、模型指标见 [annotator/README.md](annotator/README.md)。

## 识别模型（服务于战术分析）

42 个基地（TH15×10 + TH16×32，共 3,828 个建筑实例）/ 40 类；类型准确率约 99%，精确落格 68.2%，建筑覆盖 87.5%（训练集内口径）。
重训方法见 [docs/RETRAIN.md](docs/RETRAIN.md)。

## 仓库结构

    clashlab/          战术分析、覆盖层、识别核心
    tools/             标注器 / 训练 / 评估 / 打包脚本
    models/            识别模型（hybrid_*）+ 历史快照
    dataset/labels/    人工标注数据
    annotator/         配套：阵型标注器（桌面 EXE / 训练 / 图库构建）
    docs/              标定流程、重训
    tests/             单元测试

## 数据源与致谢

- 阵型布局参考：[coclayout.com](https://coclayout.com/zh-CN)
- 评分指标移植自 [clash-blueprint-engine](https://github.com/koniz-dev/clash-blueprint-engine)（MIT）
- 布局校验参考 [clash-of-clans-base-validator](https://github.com/Peter537/clash-of-clans-base-validator)（MIT）
- 建筑素材 / 官方中文文本：[ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets)

## 已知限制

- 墙线自动提取未做，隔间/墙体两项评分暂 N/A；
- 英雄走位、公爵战术为启发式推荐，不保证胜率；
- 仅 Windows 实测（雷电 1280×720）；scrcpy / ADB 为兜底通道；
- 识别精度受标注量限制，新等级（TH13/14/17/18）暂无对应模型。

## 免责声明

仅供学习与研究。请遵守 Supercell 服务条款与当地法律；使用后果自负。历史进度见 [CHANGELOG.md](CHANGELOG.md)。
