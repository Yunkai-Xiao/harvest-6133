# 画面合成与复验

七镜直接按 shotlist.csv 顺序硬切。无调速、插帧、外接字体或调色 LUT。每镜对应 04_render/Sxx/B_全局四位帧号.png。所有原图来自同一工程的最终渲染。时间码从第 1 帧 00:00:00:00 起算，表中出点含末帧。

在完整包根目录运行。需要 Python 3.12、PyAV 18 和 Pillow 10.4。下面第一行重建成片、小样、首中尾联系表到空目录。第二行只检查原交付版本。使用 PyAV 调用 FFmpeg 库及 libx264，BT.709，H.264 yuv420p，24 fps。脚本拒绝覆盖已有视频。

```text
python -B 05_edit/assemble.py ../NewEdit
python -B 05_edit/assemble.py . --verify-only
```
