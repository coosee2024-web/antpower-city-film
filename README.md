# 蚂蚁力量 · 城市宣传片

**免费学习、免费使用。** 用一条线索串起一座城。每组练习有30个镜头，20秒，30帧/秒。基础工作流离线运行，免注册、免会员、免 API 密钥。

[直接下载完整工具包](https://codeload.github.com/coosee2024-web/antpower-city-film/zip/refs/heads/main) · [南通分镜示范](lesson.md) · [播放南通动态分镜](https://raw.githubusercontent.com/coosee2024-web/antpower-city-film/main/demo.mp4)

![南通动态分镜选帧](demo.jpg)

## 第一课　把江潮剪成蓝印花布

先读 [南通方案](examples/nantong.json)。想象江潮的白边贴在画面中线。下一镜，棉絮的白边停在相同高度。两幅画面之间直接切换，观众就能从江边走进纱厂。最后让风把蓝印花布吹起来，重新露出长江。

试着把第一个主体换成家乡最常见的物件。找一个形状相似、尺度不同的第二个主体。先对齐轮廓，关掉声音观看，再打开音乐比较节奏。

## 用 Agent 开始

下载并解压。将含 SKILL.md 的目录命名为 antpower-city-film，放入支持 Agent Skills 的工具的技能目录，或让助手直接读该文件。复制下面这段话即可开始。

> 使用 antpower-city-film，为启东拍一支20秒宣传片。从清晨渔网里的水珠开始，以江海交汇的水纹结束。核实沿途地点，编写30镜方案，先给我分镜表和本地动态预演。

示例覆盖上海、北京、广州、香港、深圳、南通、重庆、大连、西安、郑州。新增城市时复制 JSON 并修改全部城市信息，尤其是 shots 内的30个主体。新城市由创作者或 Agent 设计内容，程序负责排镜与合成。

## 在电脑上练习

推荐 Python 3.10 及以上版本。解压后在本目录打开终端。Windows 可将 python 换成 py，macOS 可换成 python3。分镜步骤仅使用 Python 标准库。

~~~sh
python scripts/city.py examples/nantong.json --out lesson
~~~

打开 lesson/board.md 阅读分镜。shots.json 给出每镜的帧区间、提示词和接点。重复运行会更新该目录中的同名输出，保存不同版本时更换 --out。

### 先看节奏

安装可在命令行运行的 FFmpeg，需包含 libx264 和 AAC 编码器。渲染还需要 Pillow 和中文字体。系统未找到字体时，将环境变量 CITY_FONT 设为中文字体文件完整路径。

~~~sh
python -m pip install "Pillow>=10"
python scripts/city.py examples/nantong.json --out lesson --render
~~~

生成 animatic.mp4。程序绘制示意轮廓并合成节拍音，适合学习剪辑速度。首页演示为压缩预览。图形只表达构图，地标和动作以分镜稿为准。

### 换成自己的影片

把有使用权的横屏素材放进 media 文件夹。按顺序命名 01.jpg、02.mp4，一直排到30。支持 JPG、PNG、WebP、MP4、MOV、MKV，每个编号保留一个文件。视频从开头取用，过短会停在尾帧。照片居中裁切并轻微横移。请事先调好弧顶高度，保证关键主体在安全区域。

~~~sh
python scripts/city.py examples/nantong.json --media media --music music.wav --language both --out cut --render
~~~

输出 cut/film.mp4。使用至少20秒的音乐，程序在每个计划切点前后4帧内寻找响度上升沿。原素材声音会被替换，省略 --music 时使用示意音。片尾可选 zh 中文标语、en 英文城名、both 双语或 none 无字。默认1920×1080，加 --uhd 输出3840×2160，细节受输入素材限制。Apple 芯片电脑可加 --encoder h264_videotoolbox。

### 选修　使用自己的本地绘图模型

仅适用于已运行且支持中文提示词的本机 Stable Diffusion WebUI 兼容服务，地址为 127.0.0.1:7860。先核对本机模型许可与算力。此步骤需要自行准备模型，实际耗时和效果取决于设备。未配置服务时直接使用上面的自备素材流程。

~~~sh
python scripts/city.py examples/nantong.json --out generated --generate-local
~~~

程序按编号请求静帧，已有编号会跳过。检查 generated/media 内的30张图，替换错景后再传 --media generated/media --render 合成。此接口只生成图片。需要真实动态镜头时放入拍摄或另行制作的视频。

## 使用范围

蚂蚁力量独立编写。个人和学校可免费使用、学习、修改本项目并用于教学，欢迎分享本页链接。项目不含第三方付费技能、原始样片、模型权重或账号配置。自备素材由使用者确认用途与授权。
