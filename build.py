"""Build a local installation from a separate upstream checkout."""
from pathlib import Path
import shutil
import sys

base = Path(__file__).resolve().parent
src = Path(sys.argv[1]).resolve() / "skills/ink-in-motion"
dst = base / "build/ink-in-motion-jimeng"


def replace_section(text, start, end, body):
    a = text.index(start)
    b = text.index(end, a)
    return text[:a] + body.strip() + "\n\n" + text[b:]


skill = (src / "SKILL.md").read_text(encoding="utf8")
skill = replace_section(skill, "## 生成入口", "## 按每支片", """
## 生成入口

通过即梦全能画布 CLI 执行生成。沿用用户指定的模型、时长、比例和预算，未指定时沿用原版 HappyWan 720p。新片先建独立画布。读 references/production.md 和 dreamina-canvas-cli 的授权与积分规则。纯本地工作跳过远端检查。缺少能力时使用原版手动包。
""").replace("name: ink-in-motion\n", "name: ink-in-motion-jimeng\n", 1).replace("Renoise MCP", "即梦全能画布 CLI")
prod = (src / "references/production.md").read_text(encoding="utf8")
prod = replace_section(prod, "## 默认使用 Renoise", "## 相邻镜头", """
## 即梦全能画布

使用 dreamina-canvas auth account 核对账号，canvas create 为每部片新建画布，保存 projectId。设环境变量 JIMENG_PROJECT_ID 或每次传 --project。用 model ls 核对模型规格。保持原始分镜、节拍和提示词，模型不可用时先说明，不自动换模型。
""")
prod = replace_section(prod, "## 仅明确要求使用本机 CLI", "## 拼接",
                       (base / "client.md").read_text(encoding="utf8"))
if dst.exists():
    raise SystemExit("目标已存在，请先保留本地改动并移开旧构建")
shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "task.py"))
(dst / "SKILL.md").write_text(skill, encoding="utf8")
(dst / "references/production.md").write_text(prod, encoding="utf8")
shutil.copyfile(base / "task.py", dst / "scripts/task.py")
ui = dst / "agents/openai.yaml"
ui.write_text(ui.read_text(encoding="utf8").replace("$ink-in-motion ", "$ink-in-motion-jimeng ").replace("万物入画 · Ink in Motion", "万物入画 · 即梦"), encoding="utf8")
print(dst)
