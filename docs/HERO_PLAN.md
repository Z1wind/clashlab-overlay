# 英雄走位 / 巨箭区域 / 实时 HUD 使用说明

## 模块

| 模块 | 作用 |
|---|---|
| `clashlab/arrow_regions.py` | 穿云箭区域候选：候选线聚成「起点方位 + 方向扇区」，按覆盖/价值排序并去重 |
| `clashlab/hero_paths.py` | 英雄走位 v0：按「清防御价值 ÷ 承伤风险」贪心选目标，估算承伤/耗时/峰值 DPS，标记隐身瓶时机 |
| `clashlab/duke_tactics.py` | 飞龙公爵「反击卡组 + 冰冻反伤」清防御模板（参数化：反伤 30%、冰冻 4s、回血 12%） |
| `clashlab/plan_hero.py` | 串联：区域 + 走位合成计划、8 个投放边自动选起点、PNG 叠加、HUD overlay payload |
| `clashlab/overlay/hero_path_hud.py` | HUD 图层：把区域线/走位路径/目标圈画到游戏画面上 |
| `clashlab/controller.py` | 帧源抽象：Image / ADB PNG / ADB raw / Win32 PrintWindow / scrcpy H264，自动选通道 |
| `clashlab/scrcpy_source.py` | scrcpy H264 实时流（跨平台），ffmpeg 解码 |

## CLI

```powershell
# 区域候选
python tools/arrow_regions_cli.py --layout bases/th16/03/layout.json --top 3

# 走位推荐
python tools/hero_path_cli.py --layout bases/th16/05/layout.json --start 22 2

# 合成计划 + PNG + HUD overlay
python tools/plan_cli.py --layout bases/th16/01/layout.json --png out/plans/01.png --emit-overlay

# 飞龙公爵模板
python tools/duke_cli.py --layout bases/th16/03/layout.json --start 22 2 --freezes 2

# 实时循环（自动选通道：Windows→win32 / 有 adb→scrcpy）
python tools/live_cli.py --layout bases/th16/03/layout.json --frames 20 --fps 18 --out out/live/auto

# 覆盖层（HUD 会自动读 config/hero_plan_overlay.json）
python run_overlay.py --show --mode HUD --always-on-top --run-seconds 8
```

## 实测数据（2026-11-29，雷电9 + CoC，1280×720）

| 通道 | 平均耗时 | 帧率 |
|---|---|---|
| Win32 PrintWindow | 37 ms | 22.1 fps |
| scrcpy H264（640×360 解码） | 55 ms | 18.0 fps |
| ADB raw | 285 ms | 3.5 fps |
| ADB PNG | 525 ms | 1.9 fps |

覆盖层实测：468 帧，HUD fps_mean 60.39、p99 20.66ms；hud-hero 日志
`regions=3 waypoints=2 drawn=7 targets=1 dmg=0.255`。

## 已知局限

- 走位/区域是启发式推荐，不保证胜率；目标优先级/承伤参数在代码与 config 里可调
- 飞龙公爵反伤/冰冻数值为参数化近似（官方只给装备 HP）
- 叠加位置依赖四角标定；live_cli 用 `--layout` 时是占位坐标，正式使用请先标定当前阵型
- scrcpy 通道在 Windows 实测通过；Linux/macOS 逻辑跨平台但未实跑
- 自动标定未通过验收：`calib.detect_village_quad`（草地轮廓法）在 25 张标注图上与人工四角
  平均误差 83 格（中位 79、最大 174），草地边界 != 44x44 场地边界，不能直接用于实时叠加；
  需要专门的场地检测器（墙线/红区）后续再做
- 当前实时叠加依赖人工四角标定（标注器点 4 角）
- Win32Frame 仅 Windows；scrcpy 需要 adb + scrcpy-server（已放 tools/vendor/）

## 测试

`python -m unittest tests.test_arrow_regions tests.test_hero_paths tests.test_plan_hero tests.test_duke_tactics tests.test_controller_live tests.test_hero_path_hud` → 33 项
