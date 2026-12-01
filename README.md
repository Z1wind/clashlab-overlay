<div align="center">

# ClashLab · 部落冲突阵型标注与识别

**进程外 · 零注入 · 只看画面** —— 截图 → 四角标定 → 自动标注 → 阵型评估 → 战术建议。

[![License: MIT](https://img.shields.io/badge/license-MIT-3da639.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-3776ab.svg)](requirements.txt)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078d4.svg)]()

</div>

> **非官方工具**：与 Supercell 无关联，可能违反游戏 ToS，请自行评估风险，勿用于竞技赛事。
> 无遥测、无服务器、无账号、不读游戏内存、不注入进程。MIT 许可。

![PANEL 面板](docs/screenshots/panel.png)

## 下载（v0.3.9）

| 文件 | 大小 | 说明 |
|---|---|---|
| [ClashLabAnnotator_v6.2.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabAnnotator_v6.2.exe) | 217,640,104 B | 阵型标注器（免安装，双击即用） |
| [ClashLabOverlay_v1.2.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2.exe) | 109,353,578 B | 实时覆盖层（HUD / 面板 / 战术图） |
| [ClashLabOverlay_v1.2_config.zip](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2_config.zip) | 18,041 B | 覆盖层配置包 |

## 标注器：三步出标注

1. **点四个角**：依次点上（菱形顶点）→ 右 → 下 → 左；顺序随意，第 4 点落下自动重排。黄点可拖动微调。
2. **自动预标注**：模型按 44×44 网格识别建筑，一次铺满整张图（含最外圈金矿/采集器）。
3. **核对**：右键删误报、点空白补漏标；青色虚线圈是「疑似漏标」候选，点圈即可加入。

**快捷键**

| 键 | 作用 | 键 | 作用 |
|---|---|---|---|
| 空格 | 自动预标注 | 1~9 | 选当前分类第 1~9 个建筑 |
| J | 补充预标注 | Tab | 展开/收起建筑面板 |
| N / P | 下一张 / 上一张 | [ ] | 上一/下一分类 |
| Shift+1~4 | 直接切分类 | F | 建筑名称开关 |
| H | 类型高亮面板 | G | 导出 HUD 标定 |
| E / Shift+E | 导出本张 / 全部 | C | 清空（两次确认） |
| Ctrl+Z / Ctrl+Y | 撤销 / 重做 | Delete | 删除悬停建筑 |
| + / - / 0 | 缩放 / 适应 | ? | 帮助 |

导出为 JSON（四角 + 建筑类型 + 格子坐标），自动写入 E:\ClashLab\exports。

## 覆盖层

    python run_overlay.py --show --mode HUD --always-on-top --run-seconds 8

- 在标注器里点「导出 HUD 标定」，覆盖层启动自动采用（见 [docs/CALIB_FLOW.md](docs/CALIB_FLOW.md)）；
- 功能：地图标定、布局防守评分（0–100 + 等级）、弱点→战术、女王穿云箭区域候选、英雄走位、实时 HUD；
- 抓帧通道：Win32 PrintWindow / scrcpy / ADB 自动选择。

## 识别模型现状

混合模型：门控（有没有建筑）+ ArcFace 最近原型（是什么建筑），96px 作物 / 44×44 网格。

| 指标 | 数值 | 说明 |
|---|---|---|
| 训练数据 | 37 个基地 / 2,876 个建筑实例 | TH15 ×10 + TH16 ×27 |
| 建筑类别 | 40 类 | 含 2026 新建筑（多人箭塔 / 反击之塔 / 烟花钱花塔…） |
| 类型准确率 | **99.0%** | 已匹配预测中，类型判定正确 |
| 精确落格 | **63.2%** | 预测标签落在人工标注那一格（v6.1 居中修正后） |
| 近差（±1 格） | 785 / 3,387 | 同比减半 |
| 建筑覆盖 | **85.1%** | 人工标注建筑被检出的比例 |

评估为「训练集内」口径，未参与训练的新图会低一些。重训方法见 [docs/RETRAIN.md](docs/RETRAIN.md)。

## 仓库结构

    clashlab/          识别、评估、战术、覆盖层核心库
    tools/             训练 / 评估 / 标注器 / 打包脚本
    models/            当前模型（hybrid_*）+ 历史快照（versions/）
    dataset/labels/    人工标注（JSON + manifest）
    docs/              设计文档、标定流程、重训说明
    tests/             单元测试（unittest）

## 开发

    git clone https://github.com/Z1wind/clashlab-overlay.git
    cd clashlab-overlay
    python -m pip install -r requirements.txt
    python -m unittest discover -s tests          # 单元测试
    python tools/desktop_app.py                   # 源码运行标注器

打包 EXE 见 [PACKAGING.md](PACKAGING.md)。

## 数据源与致谢

- 阵型布局参考：[coclayout.com](https://coclayout.com/zh-CN)
- 评分指标移植自 [clash-blueprint-engine](https://github.com/koniz-dev/clash-blueprint-engine)（MIT）
- 布局校验参考 [clash-of-clans-base-validator](https://github.com/Peter537/clash-of-clans-base-validator)（MIT）
- 建筑素材 / 官方中文文本：[ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets)（遵循 Supercell Fan Content Policy）

## 已知限制

- 落格精度 63.2%，约三成标签差 1 格，需要手动拖拽微调；
- 新图/新等级泛化有限（训练集仅 TH15/TH16）；
- 墙线自动提取未做，隔间/墙体两项评分暂 N/A；
- 仅 Windows 实测（雷电 1280×720 / 浏览器截图）；scrcpy、ADB 通道为兜底。

## 免责声明

仅供学习与研究。请遵守 Supercell 服务条款与当地法律；使用后果自负。历史进度见 [CHANGELOG.md](CHANGELOG.md)。
