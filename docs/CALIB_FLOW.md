# 标定傻瓜化流程（标注器 → 覆盖层）

## 目标
用户只需在标注器里点一次四角，覆盖层就能直接用，不用再手工改 JSON。

## 方式 A：EXE 内一键导出（推荐）
1. 打开 `ClashLabAnnotator_v5.0.exe`，选一张与实战视角相同的截图，点四个角（或沿用已有标注）
2. 点底栏 **「导出 HUD 标定」**
3. 提示 `HUD 标定已写入：...\config\view_quads.json`
4. 把该 `config\view_quads.json` 覆盖到 `ClashLabOverlay_v1.1\config\` 下
5. 启动覆盖层：`ClashLabOverlay_v1.1.exe --show --mode HUD --always-on-top`
   - 启动日志应出现：`startup: adopted config/view_quads.json (from annotator)`

## 方式 B：命令行转换（有源码时）
```powershell
python tools/calib_to_overlay.py --label dataset/labels/b03.json
python tools/calib_to_overlay.py --label out/tmp/annot_b30.json --out config/view_quads.json
```

## 生成的文件结构
```json
{
  "quad": {"T": [x, y], "R": [x, y], "B": [x, y], "L": [x, y], "inside": true},
  "canvas": [image_w, image_h],
  "status": "PASS",
  "HW_check": {"PASS": true},
  "source": "annot:...",
  "updated_at": "2026-11-29T22:00:00"
}
```
覆盖层验收条件（runtime._load_view_quads_norm）：`quad.inside == true`、`status != FAIL`、`HW_check.PASS != false`。

## 验证
- `python -m unittest tests.test_calib_to_overlay` → 4 项
- 覆盖层日志含 `startup: adopted config/view_quads.json` 即生效
- 标注器冒烟：`cal.ok == true` 且 `th` 值可读

## 注意
- 标定用的是**同一视角**（同一模拟器分辨率/窗口布局）；换分辨率或改窗口后需重标
- 自动标定（草地轮廓法）实测误差 20–174 格，不可用于此流程，必须人工点四角