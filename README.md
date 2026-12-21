# 万物入画 · 即梦客户端适配器

感谢 [andyhuo520](https://github.com/andyhuo520) 创作 [Ink in Motion / 万物入画](https://github.com/andyhuo520/ink-in-motion)。本仓库独立维护生成客户端和本地构建工具。上游未见明确的再分发许可，构建时请使用自己的原版检出。不要提交构建目录、原版素材和账号数据。

## 构建与检查

需要 Python 3.10+、Git 和已安装的 dreamina-canvas。本地验证使用 Windows CLI 1.4.1。原版后期依赖另行沿用，包括 FFmpeg、ffprobe。

~~~powershell
git clone https://github.com/andyhuo520/ink-in-motion.git ../ink-in-motion
git -C ../ink-in-motion checkout 062ac4af3706a64ad34748feb392d62b3543b416
py -3 -X utf8 build.py ../ink-in-motion
py -3 -X utf8 verify.py ../ink-in-motion
~~~

生成目录为 build/ink-in-motion-jimeng，可作为本地 Skill 加载。构建不会修改上游，已有输出目录时会停止。verify.py 用上游白鹤样例的五张关键帧提示词和四段镜头分别检查图片、HappyWan 与 Seedance 视频命令，不上传、不生成。其余创作参考和后期脚本按字节比对。

## 适配范围

仅替换 scripts/task.py 和两处生成入口说明，调整 Skill 标识避免同名冲突。继续由原版决定故事、材质、镜头时长、题字与后期。默认 45 秒、24 fps、HappyWan 720p。指定 Seedance 2.6 时使用 seedance，单段 4 至 30 秒。原版 assemble.py 固定 45 秒，非标准时长可直接在即梦创建时间轴。详见 [客户端说明](client.md)。

预演不能证明远端权限、模型效果和扣费恢复流程。图片参考的风格控制、不可用的 MAGI-2 和旧任务恢复存在差异，请为新客户端使用独立工作目录。原版保留的品牌署名规则在公开交付前需核实。

experiments/moon 仅归档早期十秒试拍原型，不参与构建。
