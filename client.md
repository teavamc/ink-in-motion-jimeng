## 即梦任务

S 指向构建出的 Skill。沿用原版的任务目录、提示词文件和有序参考图。每次为一项任务使用独立目录。

~~~sh
python "$S/scripts/task.py" mj jobs/style style.txt --style texture.jpg --quote
python "$S/scripts/task.py" gpt jobs/k0 k0.txt --ref hero.jpg --quote
python "$S/scripts/task.py" happywan jobs/v0 v0.txt --first k0.jpg --last k1.jpg --seconds 12 --quote
python "$S/scripts/task.py" seedance jobs/v1 v1.txt --first k1.jpg --last k2.jpg --seconds 10 --resolution 720p --quote
~~~

--dry-run 仅本地校验。--quote 会上传本地图和保存草稿，不发起生成。可用 node:节点ID 代替本地图片，优先复用同画布节点。--run 复用同目录草稿，必须传用户已批准的 --ceiling 积分数。等待中断时用原命令恢复，禁止删除 job.json 重投。输出为 0.mp4 或从 0 起编号的图片。

mj 和 gpt 分别映射即梦图片美学模型 V8.2 和图片模型 2，--style 当作普通图像参考，风格权重与原客户端有差异。premium 和 kling 使用可灵 4.5 Preview，wan 使用 Wan 3.0，seedance 使用 Seedance 2.6。即梦目录没有 MAGI-2，点名时保留手动方案。按账号目录确认能力，避免将不同平台同类模型视作完全一致。
