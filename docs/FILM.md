# 场景短片《灰潮镇》 / Ash Parish

**成片：** [Ash-Parish-灰潮镇.mp4](https://github.com/ZHU388-idl/ash-parish/releases/download/v0.9.0/Ash-Parish.mp4) · 76.25 秒 · 1920×1080 · H.264 High / BT.709 · 24 fps · AAC 48 kHz 立体声。无需工程即可观看。

| 片内章节 | 画面和声音 |
|---|---|
| 00:00 | 从长苔的树桩抬升，越过荒草望见村口。卡车旁只剩轮胎和油桶。 |
| 00:17 | 从邮局外的裸砖破口切入分拣室，沿地板上的光带向前，看向隔街的公寓。 |
| 00:28.25 | 粮仓坍塌的屋面斜靠砖堆，料斗后面露出另一侧的门。 |
| 00:35 | 石门、圣堂南墙、中殿、祭台、回望。风声在门内压低，滴水与远钟逐渐显现。 |
| 00:57 | 从滩地积水移向木坡道，沿铁轨推进，镜头俯向断口。 |
| 01:09.25 | 从桥头反向升高，带出河湾、桥、村屋和钟楼的空间关系。 |

18 条相机轨迹由 `world/film/track.json` 定义。用同一个 `Main.tscn` 加载地形、碰撞、扫描素材和实时光照，不加载玩家界面，也不捕获鼠标。相机和目标各按三点曲线移动；腐木、卡车与烛火采用独立焦距。末镜是摄影机升起，不代表玩家可以飞行或已经开通对岸。镜头间为剪辑，不是一次无剪切的实走。

**声音与导览。** 以工程已有的风、铁皮、缆绳、滴水、钟声和岸边水声为底，单独编写合成弦音与弱音键击。非配音版本；可启用 17 条中文软字幕。片中保留中英文地点标题，播放器如支持 MP4 章节可直接跳转。最终音轨综合响度约 −18 LUFS，真峰值约 −3.6 dBFS。

## 重新拍摄

在原项目根目录用 PowerShell 顺序执行。试拍、正式拍摄和编码使用不同输出；主片重拍会更新成片，先另存需要保留的版本。

```powershell
./studio/shoot.ps1 -Board
./py.ps1 ./studio/storyboard.py
./studio/shoot.ps1
./py.ps1 ./studio/check_rushes.py
./py.ps1 ./studio/film_sound.py
./py.ps1 ./studio/film_finish.py --proof
./py.ps1 ./studio/film_finish.py
./py.ps1 ./studio/verify_release.py
```

- `-Board` 每条轨迹取 5 个 960×540 观察点。`-Take 'truck,votive'` 可选择重拍，只有其他镜头长度和顺序不变时才能沿用其他帧。
- 正式出片按每秒 48 个时间样本拍 3,660 张原始图，相邻两张合成一次曝光，输出 1,830 帧；镜头切点始终在完整曝光的边界。画面做了冷暖与明暗微调、标题和片首片尾淡变。没有拿固定截图推拉代替空间运动。
- `studio/verify_release.py` 专门核对 v08：路线、两种窗口、固定机位、MP4 整片解码、音频、字幕回读、章节时间和 18 个镜头各一帧的回读比对。为使比较可重复，先保留同期原始图和 `cache/orchard-before`。重剪时同时维护声音时间线、字幕和验证基线。
- 首部短片的完整检查日志保留在本地 v08 快照。[成片选页](../gallery/Ash-Parish-ContactSheet.jpg)。


## 《灰潮镇 · 北岸》 / North Bank

[观看续篇](https://github.com/ZHU388-idl/ash-parish/releases/download/v0.9.0/Ash-Parish-North.mp4)　·　[九个镜头](../gallery/Ash-Parish-North.jpg)　·　[实机走查选页](../checks/north-09.jpg)

38 秒，1920×1080，24 fps。镜头从坍入河水的铁桥开始，沿检修道抵达阀台，切到泵房外墙破口。进门后靠近压力表与配电柜，最后从系船台回望圣堂。前段有河水和缆绳声，进入机厅后换成滴水声，片尾传来钟声。

9 段三维运镜，1,824 次时间采样合成 912 帧。H.264 BT.709 画面、48 kHz AAC 立体声、9 条可关闭的中文导览字幕，分为断桥、泵房和回望三章。完整解码并对九个镜头回读抽帧，最大平均像素差为 1.06 / 255。混音响度为 −17.3 LUFS，真峰值 −4.2 dBFS。

```powershell
.\studio\shoot.ps1 -North -Board
.\studio\shoot.ps1 -North
.\py.ps1 .\studio\north_film.py
```

轨迹保存在 `world/film/north.json`，图片在 `cache/north-film-frames`，成片在 `gallery/Ash-Parish-North.mp4`。两个版本分开输出。在 v09 场景重拍首部轨迹会看到新建的北岸，原始 v08 成片保留在发布页。
