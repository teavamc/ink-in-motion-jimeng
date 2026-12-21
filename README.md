# 万物入画 · 即梦版

用即梦全能画布 CLI 运行 [andyhuo520 的《万物入画》](https://github.com/andyhuo520/ink-in-motion)。保留原作的创作方法、分镜和后期工具，将生成任务交给即梦画布。

## 鹤舞朝阳

[**下载 90 秒长镜头版**](https://github.com/teavamc/ink-in-motion-jimeng/releases/download/films-v1/crane-90s-720p.mp4)　·　[**下载 45 秒原节奏版**](https://github.com/teavamc/ink-in-motion-jimeng/releases/download/films-v1/crane-45s-720p.mp4)　·　[全部成片](https://github.com/teavamc/ink-in-motion-jimeng/releases/tag/films-v1)

[![鹤舞朝阳，90 秒版加速节选](docs/crane-preview.gif)](https://github.com/teavamc/ink-in-motion-jimeng/releases/tag/films-v1)

*上图为加速节选。两支完整 MP4 均含原生声音与片尾行楷题字，1280 × 720，24 fps。*

一滴朱砂点醒纸上的鹤。它飞过青花瓷盘、苏绣松林和描金折扇，钻进青绿山水，衔起一颗红珠，回到宣纸上点出朝阳。

两次拍摄共用[原作者提供的五张关键帧和四段分镜](https://github.com/andyhuo520/ink-in-motion/tree/062ac4af3706a64ad34748feb392d62b3543b416/examples/crane)。90 秒版将每段动作的时间点翻倍，再用 Seedance 2.6 重新生成四段。两版都保留了第一次生成的结果。

| 版本 | 纸上起飞 | 苏绣入扇 | 金鹤入画 | 衔珠点日 | 实测积分 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 90 秒 | 24 秒 | 20 秒 | 22 秒 | 24 秒 | 2340 |
| 45 秒 | 12 秒 | 10 秒 | 11 秒 | 12 秒 | 1170 |

积分按当次账号报价记录，未包含重新生成底图的费用。可对比开场的朱砂落点，以及瓷羽转为绣线的速度。90 秒版约 50 秒处有短暂近黑场。

## 本地安装

准备 Python 3.10+、Git 和已加入 PATH 的即梦全能画布 CLI。实测环境为 Windows PowerShell、Python 3.12、dreamina-canvas 1.4.1。使用时同时加载官方 dreamina-canvas-cli Skill。

~~~powershell
git clone https://github.com/teavamc/ink-in-motion-jimeng.git
cd ink-in-motion-jimeng
git clone https://github.com/andyhuo520/ink-in-motion.git ../ink-in-motion
git -C ../ink-in-motion checkout 062ac4af3706a64ad34748feb392d62b3543b416
py -3 -X utf8 build.py ../ink-in-motion
py -3 -X utf8 verify.py ../ink-in-motion
~~~

将生成的 `build/ink-in-motion-jimeng` 目录放入 Agent 的技能目录。构建保留上游检出，遇到已有输出目录会停止。验证脚本检查白鹤示例的 13 条 CLI 命令和上游文件一致性，不上传、不生成、不扣费。

## 试拍

加载技能后可直接说：

> 用 $ink-in-motion-jimeng 拍《鹤舞朝阳》。复用上游 examples/crane 的五张图和四段提示词，新建即梦画布，使用 Seedance 2.6、720p，按 12、10、11、12 秒分段，先给我报价。

未指定模型时沿用上游 HappyWan 720p。详见[模型映射、报价与任务恢复](client.md)。即梦参考图控制与原平台有差异，MAGI-2 需走手动方案。

后期需要 FFmpeg、ffprobe、Pillow、NumPy 和可用的中文字体。原版 assemble.py 固定 45 秒、1080 帧。上面展示的 90 秒版另用了本地合片副本，改为 2160 帧，题字从 84.3 秒开始。也可以在即梦时间轴拼接。

## 致谢与许可

感谢 [andyhuo520](https://github.com/andyhuo520) 创作并分享 [Ink in Motion / 万物入画](https://github.com/andyhuo520/ink-in-motion) 和《鹤舞朝阳》示例。本项目是独立的社区适配版。

本仓库自行编写的客户端与构建代码采用 [MIT 许可](LICENSE)。上游仓库在所用版本未标明再分发许可，本仓库不打包上游 Skill、原始素材或构建产物。示例成片和预览仅作效果展示，不包含在代码许可内。
