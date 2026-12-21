"""Dreamina Canvas replacement for the upstream task.py command."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from uuid import uuid4

MODELS = dict(happywan="dreamina_happywan", premium="dreamina_kling_45_preview",
              kling="dreamina_kling_45_preview", wan="wan_3.0", seedance="seedance_2.6",
              mj="jm_image_model_yc_mj82", gpt="jm_image_model_oa_it")


def api(*args):
    p = subprocess.run(["dreamina-canvas", *map(str, args), "--format", "json",
                        "--non-interactive"], capture_output=True, encoding="utf8")
    try:
        r = json.loads(p.stdout)
    except ValueError:
        raise SystemExit("CLI 无有效回执，请核对原任务")
    if not r.get("ok"):
        raise SystemExit(r.get("error", {}).get("message", "CLI 失败"))
    return r["data"]


def extension(path, hint):
    # Some operation receipts omit the media format.
    with path.open("rb") as stream:
        header = stream.read(16)
    if header[4:8] == b"ftyp":
        return "mov" if header[8:12] == b"qt  " else "mp4"
    if header.startswith(bytes.fromhex("ffd8ff")):
        return "jpg"
    if header.startswith(bytes.fromhex("89504e470d0a1a0a")):
        return "png"
    if header[8:12] == b"WEBP":
        return "webp"
    return hint.lower() if hint and hint.isalnum() else "original"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=MODELS, nargs="?", default="happywan")
    p.add_argument("directory", type=Path)
    p.add_argument("prompt", type=Path)
    for name in ("ref", "style"):
        p.add_argument("--" + name, action="append", default=[])
    for name in ("first", "last", "resolution"):
        p.add_argument("--" + name)
    p.add_argument("--seconds", type=int)
    p.add_argument("--ratio", default="16:9")
    p.add_argument("--project", default=os.getenv("JIMENG_PROJECT_ID"))
    p.add_argument("--ceiling", type=int)
    mode = p.add_mutually_exclusive_group(required=True)
    for flag in ("quote", "run", "dry-run"):
        mode.add_argument("--" + flag, action="store_true")
    a = p.parse_args()
    if not a.dry_run and not a.project:
        p.error("请指定 --project")
    if a.run and (a.ceiling is None or a.ceiling < 0):
        p.error("请指定已批准的 --ceiling")
    video = a.kind not in ("mj", "gpt")
    frames = [v for v in (a.first, a.last) if v]
    if a.last and not a.first or frames and (not video or a.ref) or video and a.style:
        p.error("检查首尾帧和参考图参数")
    if video and (not a.seconds or a.seconds < 1) or not video and a.seconds is not None:
        p.error("视频需要正整数秒数，图片无需时长")
    if a.kind == "seedance" and not 4 <= a.seconds <= 30:
        p.error("Seedance 2.6 单段支持 4–30 秒")
    refs = frames or a.ref + a.style
    mode = ("first_last_frame" if frames else "m2v" if refs else "t2v") if video else ("i2i" if refs else "t2i")
    res = a.resolution or ("1080p" if a.kind in ("premium", "kling") else "720p" if video else "2K")
    if a.kind in ("premium", "kling") and res.lower() != "1080p":
        p.error("可灵 4.5 Preview 需要 1080p")
    if video and a.kind != "seedance":
        res = res.upper()
    args = ["node", "create", "video" if video else "image", "--mode", mode,
            "--title", a.directory.name, "--model", MODELS[a.kind], "--ratio", a.ratio,
            "--resolution", res, "--prompt", a.prompt.read_text(encoding="utf-8-sig").strip()]
    if video:
        args += ["--duration", str(a.seconds)]
    if a.kind == "mj":
        args += ["--count", "4"]
    digests = [v if v.startswith(("node:", "res:")) else
               hashlib.sha256(Path(v).read_bytes()).hexdigest() for v in refs]
    if a.dry_run:
        for i in range(len(refs)):
            args += ["--ref", f"node:node_preview{i}"]
        plan = api(*args, "--dry-run")["plan"]
        print(a.directory.name, plan["generation"]["mode"], len(refs), "OK")
        return

    target = a.directory
    target.mkdir(parents=True, exist_ok=True)
    path = target / "job.json"
    signature = hashlib.sha256(json.dumps([a.project, args, digests]).encode()).hexdigest()
    def save(**fields):
        job.update(fields)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(job, indent=2), encoding="utf8")
        tmp.replace(path)
    if path.exists():
        job = json.loads(path.read_text(encoding="utf8"))
        if job.get("signature") != signature:
            p.error("输入变更，请新建任务目录")
    else:
        job = {}
        save(signature=signature, project=a.project, update=str(uuid4()),
             node="node_" + uuid4().hex[:10], uploads={}, submit=str(uuid4()), state="new")
    if job["state"] == "saved":
        print(job["files"])
        return
    project = ["--project-id", a.project]
    node = [*project, "--node-id", job["node"]]
    if job["state"] == "new":
        for ref, digest in zip(refs, digests):
            if not ref.startswith(("node:", "res:")):
                rid = job["uploads"].setdefault(digest, str(uuid4()))
                save()
                api("resource", "upload", "--file", ref, "--resource-id", rid, *project)
                ref = "res:" + rid
            args += ["--ref", ref]
        data = api(*args, *node, "--update-id", job["update"])
        if data["node"]["nodeId"] != job["node"]:
            raise SystemExit("草稿节点不符，请检查画布")
        save(state="draft")
    if job["state"] == "draft":
        q = api("node", "quote", *node)
        print(job["node"], q["totalMaxCredits"], "credits")
        if a.quote:
            return
        if q["totalMaxCredits"] > a.ceiling:
            raise SystemExit("超出已批准额度")
        token = api("node", "confirm", *node, "--credit-ceiling", a.ceiling)["creditConfirmationToken"]
        save(state="submitting")
        item = api("node", "run", *node, "--submit-id", job["submit"],
                   "--credit-token", token)["items"][0]
        if item.get("submitId") != job["submit"]:
            raise SystemExit("提交结果待核对")
        save(state="waiting")
    if a.quote:
        print(job["state"])
        return
    if job["state"] in ("submitting", "waiting"):
        data = api("operation", "wait", job["submit"], *project, "--timeout", "10m")
        if data["state"] != "succeeded" or not data.get("resources"):
            raise SystemExit("核对原提交，禁止重复生成 " + job["submit"])
        save(state="download", resources=[(v["resourceId"], v.get("format", "original"))
                                          for v in data["resources"]])
    files = []
    for i, (rid, fmt) in enumerate(job["resources"]):
        temp = target / f".{i}.part"
        api("resource", "download", rid, *project, "--output", temp)
        if not temp.stat().st_size:
            raise SystemExit("下载为空")
        dest = target / f"{i}.{extension(temp, fmt)}"
        temp.replace(dest)
        files.append(dest.name)
        print(dest)
    save(state="saved", files=files)


if __name__ == "__main__":
    main()
