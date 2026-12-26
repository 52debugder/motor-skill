"""将公开技能安装到用户的 Codex 目录。个人经验独立保留。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "motor"
MARK = ".motor-install.json"
BEGIN = "<!-- motor-skill:start -->"
END = "<!-- motor-skill:end -->"
# 只分发明确列出的文件，个人笔记和临时文件不能混入。
FILES = (
    "SKILL.md", "agents/openai.yaml", "assets/experiment.md", "assets/project.md",
    "references/cases.md", "references/continuity.md", "references/control.md",
    "references/development.md", "references/experiments.md", "references/gates.md",
    "references/memory.md", "scripts/find_case.py", "scripts/notes.py",
    "scripts/storage.py", "scripts/vofa.py",
)


def regular(path):
    """拒绝目标链接或 Windows 重解析点，以免改动其他目录。"""
    if path.is_symlink():
        raise ValueError(f"请先检查符号链接 {path}")
    if path.exists() and getattr(path.lstat(), "st_file_attributes", 0) & 0x400:
        raise ValueError(f"请先检查重解析点 {path}")
    return path


def inventory(root, names):
    """生成或校验受管文件的内容摘要。"""
    result = {}
    for name in names:
        path = regular(root / name)
        if path.resolve() != root / name or not path.is_file():
            raise ValueError(f"安装文件路径异常 {name}")
        result[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def check_target(dest, expected):
    """仅升级本安装器管理且未经手工修改的目录。"""
    if not regular(dest).exists():
        return True
    marker = regular(dest / MARK)
    if not marker.is_file():
        raise ValueError(f"已有同名技能，保留原样 {dest}")
    previous = json.loads(marker.read_text(encoding="utf-8"))
    actual = set()
    for item in dest.rglob("*"):
        regular(item)
        if item.is_file() and item != marker and "__pycache__" not in item.parts:
            actual.add(item.relative_to(dest).as_posix())
    if not isinstance(previous, dict) or actual != set(previous):
        raise ValueError(f"技能文件清单已修改，保留原样 {dest}")
    if inventory(dest, actual) != previous:
        raise ValueError(f"检测到本地修改，保留原样 {dest}")
    return previous != expected


def route(folder, project=False):
    """AGENTS.md 原字节不变，追加一次有界的中文路由。"""
    path = regular(folder / "AGENTS.md")
    old = path.read_bytes() if path.exists() else None
    text = (old or b"").decode("utf-8-sig")
    if BEGIN in text or END in text:
        if text.count(BEGIN) != 1 or text.count(END) != 1 or text.index(BEGIN) > text.index(END):
            raise ValueError(f"请检查已有标记 {path}")
        return None
    if project:
        rules = """### 本工程的电机开发
在本工程中接手、调试、复盘、收工或恢复时，优先使用已安装的 $motor 电机助手。
以当前仓库根目录隔离交接。先核实 Git、有效编译配置和硬件身份，保留已有改动。
资料与例程不能替代实机验证。经验卡和交接卡必须先展示再由用户确认，仅保存在本机。"""
    else:
        rules = """### 电机助手
仅在用户点名“电机助手”、明确讨论电机控制，或已识别为电机工程的接手、开发与复盘任务中，优先使用 $motor。
电机上下文中的“记一下”“这个坑记住”“复盘一下”“更新经验”“以前遇到过吗”“今天收工”“继续开发”及紧邻的卡片回复也按该技能处理。
先展示卡片，用户明确确认后才保存到本机。原有项目约束仍有效。其他工作中的通用口令不触发。"""
    block = BEGIN + "\n" + rules + "\n" + END + "\n\n"
    if old:
        normalized = text.replace("\r\n", "\n")
        trailing = len(normalized) - len(normalized.rstrip("\n"))
        block = "\n" * max(0, 2 - trailing) + block
    if "\r\n" in text:
        block = block.replace("\n", "\r\n")
    return path, old, (old or b"") + block.encode("utf-8")


def set_file(path, expected, data):
    """同目录临时文件替换，写前重查旧内容以保护并行修改。"""
    if (regular(path).read_bytes() if path.exists() else None) != expected:
        raise ValueError(f"文件在安装中发生变化 {path}")
    if data is None:
        path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        tmp = Path(temp.name)
        temp.write(data)
    try:
        if expected is not None:
            tmp.chmod(stat.S_IMODE(path.stat().st_mode))
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def install(home, project=None, router=True, dry_run=False):
    """检查后暂存，升级失败则恢复旧技能及已改过的路由。"""
    home = home.expanduser().resolve()
    if home.is_relative_to(ROOT):
        raise ValueError("请将用户配置和本地数据库放在安装包目录外")
    skills = regular(home / "skills")
    dest = skills / "motor"
    expected = inventory(SOURCE, FILES)
    update = check_target(dest, expected)
    plans = [route(home)] if router else []
    if project:
        project = project.expanduser().resolve(strict=True)
        if not project.is_dir() or project == home:
            raise ValueError("请指定独立项目根目录")
        plans.append(route(project, True))
    plans = [plan for plan in plans if plan]
    print("待安装或更新" if update else "已是当前版本", dest)
    for path, _, _ in plans:
        print("拟追加电机指引", path)
    if dry_run or not (update or plans):
        return
    skills.mkdir(parents=True, exist_ok=True)
    # 旧技能与配置备份留在扫描路径外，记录库不参与升级。
    backup = regular(home / "motor-backups") / uuid4().hex
    backup.mkdir(parents=True, mode=0o700)
    done = []
    with tempfile.TemporaryDirectory(dir=home) as staging:
        stage = Path(staging) / "motor"
        if update:
            for name in FILES:
                (stage / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(SOURCE / name, stage / name)
            if inventory(stage, FILES) != expected:
                raise ValueError("暂存校验失败")
            meta = json.dumps(expected, indent=2, sort_keys=True) + "\n\n"
            (stage / MARK).write_bytes(meta.encode("utf-8"))
        try:
            for path, old, new in plans:
                kind = "user" if path.parent == home else "project"
                if old is not None:
                    (backup / (kind + ".md")).write_bytes(old)
                set_file(path, old, new)
                done.append((path, new, old))
            if update:
                if dest.exists():
                    check_target(dest, expected)
                    dest.rename(backup / "motor")
                stage.rename(dest)
        except BaseException:
            if not dest.exists() and (backup / "motor").exists():
                (backup / "motor").rename(dest)
            for item in reversed(done):
                set_file(*item)
            raise
    if any(backup.iterdir()):
        print("旧版备份", backup)
    else:
        backup.rmdir()
    print("电机助手安装完成。请新开对话，未发现技能时重启 Codex。")


def main():
    """默认注册用户级路由，指定 --project 时额外为目标工程追加指引。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="可选的目标电机工程根目录")
    parser.add_argument("--no-router", action="store_true", help="不改用户级 AGENTS.md")
    parser.add_argument("--dry-run", action="store_true", help="仅预览改动")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("需要 Python 3.11 或更新版本")
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    try:
        install(home, args.project, not args.no_router, args.dry_run)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

