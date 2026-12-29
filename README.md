# 田埂长麦卷 · Harvest

白鹅好不容易抢到整根面包，却没料到灰鹅会松嘴。胜负要看面包第二次落地时，谁先回过神来。

[观看正片](07_output/Harvest.mp4) · [打开 Blender 工程](01_project/Harvest.blend) · [试改控制骨](01_project/README.md) · [分镜表](shotlist.csv) · [核验说明](08_preview/README.md)

18 秒，24 fps，1280 × 720，共 432 帧。无声。七个机位在同一条时间轴上。角色、场景与动作均在 Blender 内搭建，采用 AI 辅助程序化制作。无需插件、联网或运行脚本即可观看相机视图。

| 镜头 | 时间段（秒） | 帧号 | 表演 | 核对 |
|---|---|---|---|---|
| [S01 滚出一顿早饭](08_preview/previews/S01.mp4) | 0–2 | 1–48 | 长麦卷从倒下的藤篮口滚到田埂。灰鹅抢步，白鹅伸颈。 | [首中尾](08_preview/contacts/S01.png) · [重渲](08_preview/proof/S01.png) |
| [S02 各不相让](08_preview/previews/S02.mp4) | 2–4.5 | 49–108 | 白鹅先夹住近端，灰鹅咬上另一端，双双抬头。 | [首中尾](08_preview/contacts/S02.png) · [重渲](08_preview/proof/S02.png) |
| [S03 拔河](08_preview/previews/S03.mp4) | 4.5–7 | 109–168 | 低角度跟随麦卷左右拉锯，脚蹼换步，颈部反弓。 | [首中尾](08_preview/contacts/S03.png) · [重渲](08_preview/proof/S03.png) |
| [S04 白翅先手](08_preview/previews/S04.mp4) | 7–10 | 169–240 | 白鹅往前挤，用左翅腕抵住灰鹅胸侧，灰鹅仍咬着面包。 | [首中尾](08_preview/contacts/S04.png) · [重渲](08_preview/proof/S04.png) |
| [S05 突然松口](08_preview/previews/S05.mp4) | 10–13 | 241–312 | 灰鹅顶回来，两胸相抵，拍翅间突然松喙，白鹅向后坐倒。 | [首中尾](08_preview/contacts/S05.png) · [重渲](08_preview/proof/S05.png) |
| [S06 横叼得手](08_preview/previews/S06.mp4) | 13–16 | 313–384 | 麦卷落地反弹，灰鹅绕到后侧横叼中段，转身跑开。 | [首中尾](08_preview/contacts/S06.png) · [重渲](08_preview/proof/S06.png) |
| [S07 只剩空篮](08_preview/previews/S07.mp4) | 16–18 | 385–432 | 灰鹅叼着面包跑出画面。白鹅追两步，扭头看空篮。 | [首中尾](08_preview/contacts/S07.png) · [重渲](08_preview/proof/S07.png) |

## 动作复核

两只鹅低头时颈部前弯，咬紧后逐渐伸直，松口后回弯。颈部保持同一段弧长，迈步时颈根与头部略有时间差。[颈长测量](08_preview/reports/neck.json) · [逐帧记录](08_preview/reports/neck.csv)

## 查看接触动作

- [第 201 帧](08_preview/stills/cue-201.png) 白鹅左翅向前顶住灰鹅的胸侧。看脚步和喙部如何随身体向前移动。
- [第 260 帧](08_preview/stills/cue-260.png) 双方胸前相抵，翅扇起绒羽。第 284 帧灰鹅开始松喙，第 291 帧起白鹅也脱口。
- [第 349 帧](08_preview/stills/cue-349.png) 灰鹅已经横叼麦卷中段，转身前能看见完整的麦卷。三个检查机位均在正片之外。

## 完整版与分卷下载

[完整源码与 432 张原图](https://github.com/Yunkai-Xiao/harvest-6133/tree/v1.0.0) · [完整 ZIP](https://github.com/Yunkai-Xiao/harvest-6133/archive/refs/tags/v1.0.0.zip) · [按镜头下载及校验值](https://github.com/Yunkai-Xiao/harvest-6133/releases/tag/v1.0.0) · [直接下载 MP4](https://github.com/Yunkai-Xiao/harvest-6133/releases/download/v1.0.0/Harvest.mp4)

标签 v1.0.0 和 full 分支含全部八个目录。默认 main 供快速审片，清单列出的是完整版。

轻量包保留场景、正片、剪辑说明、小样和核验记录，省略 432 张原图。用完整版，或将 00-Project-and-film.zip 及 S01.zip 到 S07.zip 解压到同一父目录合并 Harvest。完整目录中运行 `python -B tools/verify.py` 检查连续性和摘要。解压整包和分包任选其一。

[清单](manifest.json) · [剪辑](05_edit/README.md) · [创作及授权](rights/ORIGIN.md) · [来源](rights/BOM.md) · [附件](rights/ATTACHMENT.md)
