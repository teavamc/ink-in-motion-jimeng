"""Compile a short ink film into Dreamina Canvas nodes. Default to local validation."""
import argparse
import json
import re
import subprocess
from pathlib import Path
from uuid import UUID


def compile_plan(plan):
    frames, shots = plan["frames"], plan["shots"]
    if not shots or len(frames) != len(shots) + 1:
        raise ValueError("每段需要一对首尾帧，相邻两段共享一帧")
    result = {}
    for prefix, items in [("K", frames), ("V", shots)]:
        for i, item in enumerate(items):
            video = prefix == "V"
            key = prefix + str(i)
            kind = "video" if video else "image"
            deps = [f"K{i}", f"K{i+1}"] if video else ([f"K{i-1}"] if i else [])
            mode = "first_last_frame" if video else ("i2i" if deps else "t2i")
            prompt = item["motion"] if video else item
            if not prompt.strip():
                raise ValueError(f"{key} 提示词为空")
            args = ["node", "create", kind, "--title", plan["title"] + " " + key,
                    "--mode", mode, "--model", plan[kind + "_model"],
                    "--ratio", plan["ratio"], "--prompt", plan["look"] + prompt,
                    "--x", str(560*i + 280*video), "--y", "480" if video else "0"]
            if not video:
                args += ["--resolution", plan["image_resolution"]]
            if video:
                if not 4 <= item["seconds"] <= 15:
                    raise ValueError("样例模型每段支持 4 至 15 秒")
                args += ["--duration", str(item["seconds"]), "--resolution", plan["resolution"]]
            result[key] = args, deps
    return result


def command(spec, refs, project=None):
    args, deps = spec
    cmd = ["dreamina-canvas", *args, "--format", "json", "--non-interactive"]
    ids = [refs[k] for k in deps]
    if len(set(ids)) != len(ids) or any(not re.fullmatch(r"[\w-]+", x) for x in ids):
        raise ValueError("请提供不同的有效节点 ID")
    for value in ids:
        cmd += ["--ref", "node:" + value]
    return cmd + (["--project-id", str(UUID(project))] if project else ["--dry-run"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--draft", metavar="KEY", help="保存一个节点，不运行")
    parser.add_argument("--project")
    parser.add_argument("--refs", type=Path, help="已验收的关键帧 ID 映射 JSON")
    opts = parser.parse_args()
    if bool(opts.draft) != bool(opts.project) or (opts.refs and not opts.draft):
        parser.error("--draft 和 --project 必须同时使用，--refs 仅用于草稿")
    def read(path):
        return json.loads(path.read_text(encoding="utf-8-sig"))
    nodes = compile_plan(read(opts.plan))
    refs = (read(opts.refs) if opts.refs else {}) if opts.draft else {
        key: "node_preview_" + key for key in nodes}
    for key in ([opts.draft] if opts.draft else nodes):
        cmd = command(nodes[key], refs, opts.project)
        proc = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        if proc.returncode:
            raise SystemExit(proc.stdout or proc.stderr)
        reply = json.loads(proc.stdout)
        if not reply.get("ok"):
            raise SystemExit(proc.stdout)
        if opts.draft:
            print(proc.stdout)
        else:
            data = reply["data"]
            if not data.get("dryRun") or data.get("sideEffects"):
                raise SystemExit("CLI 未确认本地预演，停止")
            print(key, data["plan"]["generation"]["mode"], *nodes[key][1], "OK")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, TypeError) as exc:
        raise SystemExit(f"请检查计划、节点映射和 CLI 环境 {exc}")
