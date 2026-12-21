# 借月 · Ink in Motion for Jimeng

一滴墨从枯苇上落下来，游成一尾鱼。它穿过水里的月亮，尾尖勾走一线月光。

这是一个面向即梦全能画布的水墨短片 Skill 原型。感谢 [andyhuo520](https://github.com/andyhuo520) 的 [万物入画 · Ink in Motion](https://github.com/andyhuo520/ink-in-motion) 带来的创作启发。参考版本为 062ac4a。本项目由独立编写的 Skill、命令生成脚本和原创样例组成，未收录上游源码、提示词或素材，与原作者及即梦官方无隶属关系。

## 本地预演

需要 Python 3.10+ 和可从 PATH 调用的 dreamina-canvas。开发时使用 Windows CLI 1.4.1。可把 skills/ink-jimeng 目录放进 Agent 的技能目录，配合官方 dreamina-canvas-cli 使用。也可以在仓库根目录直接运行。

~~~powershell
py -3 -m unittest discover -s tests
$tool = "skills/ink-jimeng/scripts/ink.py"
$plan = "skills/ink-jimeng/examples/moon.json"
py -3 $tool $plan
~~~

《借月》由三张 2K 静帧和两段 5 秒 720p 视频组成。K0 文生图，K1、K2 依次图生图。V0 从 K0 到 K1，V1 从 K1 到 K2。预演用模拟引用调用 CLI 的 --dry-run，不联网生成、不写画布。通过只代表参数结构有效。实际模型、账号权限和积分以服务端为准。

## 保存单个草稿

确认目标画布后，将下面的变量替换成真实项目 UUID。每次执行会新增节点。脚本没有运行生成或支付积分的开关。

~~~powershell
$project = "替换为项目UUID"
py -3 $tool $plan --draft K0 --project $project
~~~

在即梦运行并验收 K0 后，将其节点 ID 写入 refs.local.json，例如 {"K0":"node_example"}。依次添加通过的关键帧，保留原有条目。用对应编号创建后续节点。

~~~powershell
py -3 $tool $plan --draft K1 --project $project --refs refs.local.json
# K1 生成并登记后即可保存第一段视频草稿
py -3 $tool $plan --draft V0 --project $project --refs refs.local.json
~~~

生成、审片、下载与剪接由 Agent 按 [Skill](skills/ink-jimeng/SKILL.md) 分阶段完成。脚本仅处理线性分镜，样例视频时长限制为每段 4 至 15 秒。暂未验证真实生成效果。
