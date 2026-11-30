<div align="center">

# ClashLab · 部落冲突战术辅助覆盖层

**进程外 · 零注入 · 只看画面** —— 侦察截图 → 标定 → 识别与评分 → 战术图 → 2D 推演，一条可复现的流水线。

[![License: MIT](https://img.shields.io/badge/license-MIT-3da639.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-3776ab.svg)](requirements.txt)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078d4.svg)]()
[![Tests](https://img.shields.io/badge/tests-python%20unittest-brightgreen.svg)]()

[中文](README.md) · [English](README.en.md)

</div>

> **非官方工具**：与 Supercell 无关联。覆盖层类工具可能违反游戏 ToS，模拟器使用亦属灰色地带——请自行评估风险，勿用于竞技赛事。
>
> **100% 开源**：代码、数据、文档全部在本仓库，MIT 许可，无遥测、无服务器、无账号、无游戏注入。

![PANEL 面板](docs/screenshots/panel.png)

## 当前状态（2026-11-29）

| 交付物 | 状态 |
|---|---|
| 桌面标注器 **v6.1** | 225 张图库 · 25 张标注 · 38 类模型 · 类型高亮检查 · 本等级选择（TH15/16） |
| 识别模型 | `models/versions/v50_32labels`（32 基训练 / 40 类；gate 1,262,664 B / emb 1,360,463 B） |
| 训练数据 | `dataset/labels` 32 份（TH15 ×10 + TH16 ×22，约 2,900 个建筑实例） |
| 标注导出 | 桌面版自动写入 `E:\ClashLab\exports`（不再占 C 盘） |
| EXE | **v0.3.9 已发布**：标注器 v6.1（225,608,600 B，居中修正：精确命中 28.5%→63.2%；37 基地模型；快捷键）+ 覆盖层 v1.2（109,353,578 B） |
| 下载 | [Releases v0.3.9](https://github.com/Z1wind/clashlab-overlay/releases/tag/v0.3.9) |

## 🆕 今日更新（2026-11-29）

- **标注器 v4.9**：顶栏新增「本15 / 本16」选择器，预标注按所选等级的**建筑数量上限**过滤
- **数量上限约束**：同类建筑只保留置信度最高的前 N 个 → 6 图对比精度 **0.707 → 0.764**，多余预测 165 → 115
- **25 张标注重训**：TH16 召回 **0.684 → 0.718**；新收录 TH15 5 张，TH15 召回 0.302 → 0.430
- **官方中文类型名**：对齐 ClashKing 简体文本（小博木屋 / 烟花炮手塔 / 守卫神殿 / 反击之塔 / 酸腐圣水坩埚 / 精制台 …）
- **按类型高亮**：选一个类型 → 地图上该类建筑亮绿圈、其余变暗，逐类核对标注
- **存储整理**：标注库 / 模型快照 / 导出目录全部在 E 盘；C 盘项目残留清零
- **英雄走位 + 巨箭区域候选**：clashlab/hero_paths.py / arrow_regions.py / plan_hero.py，CLI 一键出计划与 PNG
- **实时 HUD 叠加**：hero_path_hud 把走位/区域画进覆盖层（实测 60.39fps，hud-hero 绘制 7 个元素）
- **跨平台抓帧**：Win32 PrintWindow 22fps、scrcpy H264 18fps、ADB raw 3.5fps，自动选通道
- **标定傻瓜化**：标注器点四角 →「导出 HUD 标定」→ 覆盖层启动自动采用，见 [docs/CALIB_FLOW.md](docs/CALIB_FLOW.md)
- **v5.3 修复**：v5.2 的四角按「点击顺序」当上/右/下/左，点错顺序会把预标注整体旋转 90°（实测偏移 337.6px）；v5.3 第 4 点落下后几何重排，任意顺序结果一致（偏移 0.00px）
- **v5.4 预标注调参**：双相位扫描 + gate .60/emb .75；TH16 R 0.657→0.754 F1 0.730→0.777、TH15 R 0.609→0.764（8×TH16+4×TH15 实测），「多标」模式可到 ~0.76 召回
- **v5.5 漏标候选**：预标注后自动跑一遍低阈值（gate .45/emb .60）补漏，青色虚线圈显示；实测 b130 合并召回 0.737→0.768、b82 0.772→0.783；可点圈单独补或「加入候选」一键全加
- **v5.6 锚点修正**：模型在「格子中心」触发，此前 app 落盘减 size/2 导致整体偏左上 1-2 格（精确命中仅 8.4%）；改成 floor(center) 后精确命中 40.5%、平均偏移 1.93→0.95 格
- **v5.7 漏标候选增强**：候选层改 .50/.65 + caps×1.25，漏标补回率 11.5%→19.2%（候选数 22→51，均为可选青色圈）；主检测保持 .60/.75 干净输出
- **v5.8 边缘扫描修复**：扫描范围 range(2,42) 漏掉第 0/1 与 42/43 格（贴边金矿/采集器聚集区）→ 改为 0..44，边缘覆盖率 50.5%→88.3%、总覆盖 77.5%→86.2%，b03 recall 0.656→0.778
- **v6.1 居中修正（核心）**：门控原先没学过「必须居中」（相邻格概率 0.95-0.99≈正中），导致 1 格偏移。改为硬负例训练（偏心 0.5-1.5 格当负例）+ 推理时 ±1 格找峰精化 → 全 37 基：精确命中 28.5%→63.2%，近差 1706→785，误标 816→461，覆盖 80.3%→85.1%
- **v5.9 键盘快捷键**：空格=自动预标注、J=补充预标注、N/P=下一/上一张、Tab=建筑面板、[ ]=切分类、Shift+1~4=直接切分类、1~9=当前分类前 9 个建筑、F=名称开关、H=高亮、G=HUD 标定、E/Shift+E=导出本张/全部、C=清空、?=帮助；冒烟实测按 F 名称翻转、按 ] 分类 0→1
- **v50 模型（32 基/40 类）**：TH16 P 0.710→0.793、T 0.980→0.992；TH15 P 0.659→0.792、R 0.394→0.620；新增 firespitter / multi-gear-tower 类，caps 按数据重算

## 🧠 识别模型现状

38 类，混合模型（门控 + ArcFace 最近原型），96px 作物 / 44×44 网格。**leaky 口径**（评估图在训练集内，真实新图会低一些）：

| 口径 | 精度 | 召回 | 类型 |
|---|---|---|---|
| TH16（6 图） | 0.768 | 0.718 | 0.988 |
| TH15（5 图） | 0.698 | 0.430 | 0.988 |

上限表：`models/hybrid_caps.json`（TH15 ×35 类 / TH16 ×38 类），由标注鲁棒推导（至少 2 张图出现过的最大值）。

## 🧩 功能一览

| 能力 | 说明 |
|---|---|
| 🖥 HUD / PANEL | HUD 画面标注（鼠标穿透）；PANEL 右侧面板 |
| 🎯 地图标定 | 44×44 DLT 单应，窗口变化自动重标定 |
| 📊 布局防守评分 | 7 指标加权 → 0–100 + S/A/B/C/D/F，弱点带方位 |
| 🧠 弱点 → 战术 | 大本营偏心 / 对空 / 对地覆盖自动进简报 |
| 🏹 女王穿云箭战术图 | 撒兵环 + 箭线 + 被穿防空编号，输出 PNG |
| 🗺 2D 推演 | 候选落点与预估摧毁率 |
| 🧾 赛前简报 | 规则引擎生成，可选大模型复核 |
| 🏷 阵型标注器 | 225 图库 · 四角标定 · 自动预标注 · 类型高亮 · 导出 JSON |
| 🧭 英雄走位推荐 | 巨箭后走位 + 承伤估算 + 技能时机；飞龙公爵「反击卡组+冰冻反伤」模板 |
| 🎯 穿云箭区域候选 | 候选线聚类成区域（方位+扇区+覆盖），排序去重给 2–4 个候选 |
| ⚡ 实时 HUD 叠加 | Win32 22fps / scrcpy 18fps / ADB 兜底；HUD 直接画走位与区域 |


## 📦 下载

| 文件 | 大小 | 说明 |
|---|---|---|
| [ClashLabAnnotator_v6.1.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabAnnotator_v6.1.exe) | 225,608,600 B | 标注器（居中修正：精确命中 63.2%；37 基地模型；快捷键；全图扫描） |
| [ClashLabOverlay_v1.2.exe](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2.exe) | 109,353,578 B | 实时覆盖层（巨箭区域 + 英雄走位 + 启动自动采用标定） |
| [ClashLabOverlay_v1.2_config.zip](https://github.com/Z1wind/clashlab-overlay/releases/download/v0.3.9/ClashLabOverlay_v1.2_config.zip) | 18,041 B | 覆盖层配置包 |

## 🚀 快速开始

```powershell
git clone https://github.com/Z1wind/clashlab-overlay.git
cd clashlab-overlay
python -m pip install -r requirements.txt

# 覆盖层（8 秒自退，便于验证）
python run_overlay.py --show --mode HUD --always-on-top --run-seconds 8

# 单元测试
python -m unittest discover -s tests
```

桌面标注器：双击 EXE 即可（免安装）；源码运行 `python tools/desktop_app.py`。
详细步骤见 [docs/教程.md](docs/教程.md)。

## 📊 评分指标（权重合计 13）

| 指标 | 权重 | 可信度 |
|---|---|---|
| 大本营保护 | 3 | ✅ |
| 资源仓保护 | 2 | ✅（纯防御标注时为 N/A） |
| 对空覆盖 | 2 | ✅ |
| 对地覆盖 | 2 | ✅ |
| 隔间质量 | 2 | ⚠️ 墙数据未补全，暂 N/A |
| 墙体效率 | 1 | ⚠️ 同上 |
| 入口防守 | 1 | ✅ |

## 🗺 路线图（未完成）

- [ ] 连续墙线提取（模板匹配方案）
- [ ] 屏幕自动检测（瓶颈：需要检测器，不是分类器）
- [ ] 「进攻中」视图 HUD 避让实测
- [ ] 标注器支持 TH13/14/17/18 上限表（需对应等级标注）
- [ ] 诚实泛化评估（留出完全不参与训练的图）

## ⚠️ 已知限制

- 识别：评估为 **leaky 口径**（训练图内），TH15 召回仅 0.430，需补该类标注；
- 墙线：自动提取方案未通过，隔间/墙体两项评分暂 N/A；
- 视觉大模型：可做 OCR，但建筑分类不可靠，不用于识别；
- 英雄走位 / 公爵战术为启发式推荐，不保证胜率；反伤/冰冻数值是参数化近似，可调；
- 平台：Windows + 雷电 1280×720 实测；scrcpy 通道逻辑跨平台，Linux/macOS 未实跑。

## 🔒 隐私与安全

- 不注入、不读游戏内存、不连游戏服务器；
- 仓库不含任何密钥；大模型通道从本机配置或环境变量读取；
- `out/`、`dist/`、`dataset/` 为运行时/训练产物（标注数据单独归档）。

## 📄 许可证与第三方

- 本项目：**MIT**（见 [LICENSE](LICENSE)）；
- 评分指标移植自 [clash-blueprint-engine](https://github.com/koniz-dev/clash-blueprint-engine)（MIT）；
- 布局交叉校验参考 [clash-of-clans-base-validator](https://github.com/Peter537/clash-of-clans-base-validator)（MIT）；
- 建筑素材/官方中文文本：[ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets)（遵循 Supercell Fan Content Policy）；
- 历史进度：[docs/WORKLOG.md](docs/WORKLOG.md) · [CHANGELOG.md](CHANGELOG.md)。
- 功能文档：[docs/HERO_PLAN.md](docs/HERO_PLAN.md) · [docs/CALIB_FLOW.md](docs/CALIB_FLOW.md) · [docs/CAPS_TUNING_v48.md](docs/CAPS_TUNING_v48.md)。

## ⚖️ 免责声明

仅供学习与研究。请遵守 Supercell 服务条款与当地法律；使用后果自负。
