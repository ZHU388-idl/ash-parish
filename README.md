# 灰潮镇 · Ash Parish

**v0.9.0　北岸二号泵房**　｜　Windows x64　｜　Godot 4.5.1

铁路在水面上折断了。最后一个完整桥跨的左侧，有条沿水管向下的窄道。循着它走过河心阀台，就能进入北岸泵房。穿过停转的机组，从西门出去，越过荒草和倒木，能在系船台上看见对岸的钟楼。

[下载可玩版](https://github.com/ZHU388-idl/ash-parish/releases/download/v0.9.0/Ash-Parish-v09-Windows-x64.zip)　·　[原篇《灰潮镇》](https://github.com/ZHU388-idl/ash-parish/releases/download/v0.9.0/Ash-Parish.mp4)　·　[续篇《灰潮镇 · 北岸》](https://github.com/ZHU388-idl/ash-parish/releases/download/v0.9.0/Ash-Parish-North.mp4)　·　[发布页](https://github.com/ZHU388-idl/ash-parish/releases/tag/v0.9.0)

![北岸实机短片镜头选页](gallery/Ash-Parish-North.jpg)

## 开始探索

在 [Releases](https://github.com/ZHU388-idl/ash-parish/releases/tag/v0.9.0) 下载 **Ash-Parish-v09-Windows-x64.zip**，完整解压到可写文件夹，双击 **启动灰潮镇.bat**。首次启动会自动准备素材。等待进度条结束，点击场景即可环顾。

**macOS** 用户请按[源码运行说明](#macos)准备原生引擎和场景数据，无需运行 Windows 程序。

| 操作 | 按键 |
|---|---|
| 行走、环顾 | WASD、鼠标，方向键也能转头 |
| 奔跑、蹲伏、跳跃 | Shift、Ctrl、空格 |
| 手电、静音 | F、M |
| 查看地图、释放或重新捕获鼠标 | Tab、Esc |

从旧省道沿地图橙线穿过旧石门，绕圣堂东墙到达南岸旧站。沿木坡登上铁路桥，走到红色信号灯前的检修口，转向地图青色线路。在阀台先左转再右转。深水会把玩家送回最近站稳的干燥地面。地图显示实时位置和朝向。

[勘测地图](checks/plan.png)　·　[原篇镜头选页](gallery/Ash-Parish-ContactSheet.jpg)　·　[北岸实走选页](checks/north-09.jpg)　·　[影片与重拍说明](docs/FILM.md)

## 空间与细节

- **南侧旧路**　卡车旁的荒果园保留树桩、裸根、倒木、冲沟与断续的石埂。[果园改造对照](checks/orchard-before-after-v08.jpg) 和 [树干分叉对照](checks/winterwood-before-after.jpg) 记录了前期修整。全图 30 棵重点近景树采用连续主干表皮。
- **村里**　可以穿过旧邮局、河堤公寓、粮仓和圣堂。从祭台回望，屋顶的破口、落梁和地面的砖石处在同一条坍塌带上。
- **过河**　断口保留折沉的桁架、弯轨和没入河中的枕木。管线检修道以独立桩架落在河床里，通过阀台错开两段栈道。水声、缆线声和室内漏水声随位置变化。
- **北岸**　二号泵房的东墙破口延伸到屋面，残余屋面向碎石坡下折。室内有两套机组、压力表、起吊行车、老配电柜和一盏灯。西门通往系船台。

## 走查记录

五条路线各自从出生点出发，使用玩家碰撞体连续移动。共 **164 个检查点**，含共用路段。每个点均核对落地状态、位置、高程，并保留实机画面。跨河路线的平面折线总长约 383 米，包含从村口到断桥的路段和返程。

| 路线 | 通过 | 实机截图 |
|---|---:|---|
| 断桥、检修道、泵房、西院、系船台、返回南岸 | 62 / 62 | [跨河往返](checks/route-crossing-v09.jpg) |
| 旧省道、圣堂、旧站、断桥折返 | 30 / 30 | [主线](checks/route-main-v09.jpg) |
| 东村、粮仓西门、仓内、东坡道 | 23 / 23 | [粮仓](checks/route-granary-v09.jpg) |
| 邮局、后院、公寓、旧石门 | 28 / 28 | [街区](checks/route-block-v09.jpg) |
| 被弃卡车、石埂、坡顶、村道 | 21 / 21 | [荒果园](checks/route-orchard-v09.jpg) |

960×540 和 1600×900 两种窗口各通过 34 项模拟操作检查。另核对 51 个场景观察点和 23 个植被机位。Windows 包在干净目录解压并首次导入后，独立通过了 62 个跨河检查点。[核验摘要](checks/release-09.log)　·　[素材清单](checks/assets-09.json)

## 继续制作

仓库保存可编辑的 Godot 工程、生成器、模型、贴图、音频、拍摄轨迹和检查工具。发行包包含已烘焙的 346.7 MB 几何和 Windows 引擎。两个 MP4 单独挂在发布页。GitHub 自动生成的 Source code 压缩包用于开发。

**快速恢复开发环境**　克隆仓库后，将发行包里 `Ash-Parish/tools/` 与 `Ash-Parish/world/geometry/parish.bin` 复制到仓库的对应位置，即可直接运行。也可使用 Windows 上的 Python 3.12 重新生成几何。引擎程序使用 `tools/Godot_v4.5.1-stable_win64.exe` 及配套的控制台程序。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\py.ps1 .\studio\build_world.py
.\studio\accept09.ps1
.\py.ps1 .\studio\verify09.py
```

`--fast` 跳过遮蔽烘焙，仅用于预览。正式构建生成 872 个批次、4,452,669 个顶点、4,311,405 个可见三角形和 275,609 个碰撞三角形。工程采用以米为单位的东、北、高坐标。北岸编辑入口为 [waterworks.py](studio/waterworks.py)，路线见 [routes.json](world/routes.json)。[场景规则](docs/SCENE_BIBLE.md)　·　[历次修整](docs/ITERATION_LOG.md)

### macOS

在 Apple M3 上使用 Godot 4.5.1（Metal）验证。克隆本仓库后，在仓库根目录完成以下步骤。只玩游戏不需要 Python。

1. 解压 [Godot 4.5.1 macOS Universal](https://github.com/godotengine/godot/releases/download/4.5.1-stable/Godot_v4.5.1-stable_macos.universal.zip)，将 `Godot.app` 放到 `tools/Godot.app`（如无 `tools` 目录请新建）。
2. 从 [v0.9.0 发行包](https://github.com/ZHU388-idl/ash-parish/releases/download/v0.9.0/Ash-Parish-v09-Windows-x64.zip) 中仅取出 `Ash-Parish/world/geometry/parish.bin`，放到 `world/geometry/parish.bin`。
3. 双击 **启动灰潮镇.command**，或在终端运行 `./启动灰潮镇.command`。首次启动会导入素材，日志位于 `cache/import-macos.log`。如需打开编辑器，运行 `./启动灰潮镇.command --editor`。

**可选：开发工具。** `py.zsh` 在 `cache/macos/` 中将脚本使用的 Windows 字体路径映射到系统字体，不修改系统设置。以下命令校验已有的场景数据：

```zsh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./py.zsh studio/validate_binary.py
./py.zsh studio/verify_wood.py
```

## 素材与范围

场景布局、建筑、路线和叙事原创。《Metro Exodus》伏尔加河区域用作氛围与探索节奏参考。16 套 Poly Haven 扫描模型共摆放 177 次，[模型清单](world/models/polyhaven/manifest.json) 记录作者和 CC0 来源。14 套有逐文件校验值，另两套检查 glTF 引用、总大小与图像解码。表面与天空的元数据见 [assets.json](assets.json)。圣堂画板使用工程内的西奈圣像照片衍生纹理。引擎许可随包附在 [GODOT-LICENSE.txt](docs/GODOT-LICENSE.txt)。

北岸开放至泵房、西院和系船台。后方厂区和部分林带保留为远景。尚未进行全地形逐点碰撞检查、动态天气和正式帧率基准。原始参考机位未能标定，南侧起点仍可调整。
