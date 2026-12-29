# 工程与动作

Blender 4.5.18 LTS。打开 Harvest.blend，空格播放，小键盘 0 进入相机视图。布局默认隐藏叠加层，可直接点击视图右上角的叠加层按钮打开骨架显示。工程按风格化比例制作，METRIC，Unit Scale 1.0。渲染器为 Cycles，28 采样，OpenImageDenoise 去噪，AgX 中高对比。输出为 RGB16 PNG，目录按镜头拆分由 tools/render.py 完成。

## 先在副本里试改

1. 到第 202 帧，在 CH_Flour 里选白鹅骨架 Flour，启用骨架的 In Front，进入姿态模式。左侧对应角色自身的 +Y。平移 Cuff1 可变动翅腕，Wing1 调翅面。二者为独立控制，改大动作时需联调。Foot1、Foot-1 负责蹼掌，Leg1、Leg-1 负责腿部。灰鹅在 CH_Ash 的 Ash 骨架下。
2. 两套骨架各有 21 个控制骨。颈部为六点 NURBS，依次由 N0 至 N5 的 Hook 控制。N0 接胸，N5 入头。试移 N3 观察反弓。本版用 profile 分别控制颈根、中段、近头段的弯曲和侧偏，再求出这时头颈能伸到的位置。六个控制点逐帧烘焙，靠近胸部的动作先行。手调单个控制点会改变弧长。若要改低头或抬头幅度并保持颈长，可在 rebuild.py 的 performance 中调整俯仰角键值，重建后运行 tools/neck.py 检查。Head 带动眼、上喙 Top 和下喙 Jaw。转动 Jaw 的局部 Y 轴可改开口，Blink 控制眼睑效果，Fan 调尾羽。
3. 面包中心为 PR_Bakery 中的 Long wheat roll。喙部和面包的配合已按时间烘成独立曲线。亲子切换效果用世界坐标求解。修改控制骨不会自动重算另一只鹅和面包。修改一段表演应同步编辑相关通道，并检查前后一帧。角色为骨骼分件绑定和样条变形，未使用连续全身蒙皮。
4. CAM_Harvest 集合放七台相机。保留镜头首帧标记。渲染路径、合成方式见 05_edit。SET_September 内可改风车、围栏、藤篮及灯光。复用的网格先设为单用户再改形状。

## 批量操作

在 Harvest 根目录运行，blender 代表本机 4.5.18 可执行文件。使用新的输出目录，已有帧会跳过。重建脚本从空场景开始，请单独启动后台进程。它不能还原后来手工做的修改。

```text
blender -b --factory-startup --disable-autoexec 01_project/Harvest.blend --python-exit-code 1 -P tools/rig_check.py -- ../edit-test
blender -b --factory-startup --disable-autoexec 01_project/Harvest.blend --python-exit-code 1 -P tools/check.py -- ../geometry-test
blender -b --factory-startup --disable-autoexec 01_project/Harvest.blend --python-exit-code 1 -P tools/neck.py -- ../neck-test
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/render.py -- 01_project/Harvest.blend ../frames 1-5 205
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P 01_project/rebuild.py -- ../NewTake.blend
```

[重建脚本](rebuild.py) 中 torso 和 step 定重心与落脚，grainpath 和 headpose 定交接，fit 为根据本版麦卷轮廓和喙部网格标定的开合角查表。修改几何形状要重新校准。wingpoint 和 act 负责顶翅和其余角色动作，view 负责运镜。
