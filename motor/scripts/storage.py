"""个人经验与项目交接的本地存储。所有读取在新机器上都允许空库。"""
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3

HOME = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
DATA = HOME / "motor-data"
DB = DATA / "notes.sqlite3"
LEGACY = DATA / "legacy" / "motor-control-development"
PERSONAL = "personal"


def project_key(root):
    """按真实项目根目录隔离，同名工程及不同工作树互不继承。"""
    path = Path(root).expanduser().resolve(strict=True)
    if not path.is_dir():
        raise ValueError("项目根目录无效")
    return "project-" + digest(os.path.normcase(str(path)))


def digest(text):
    """对展示内容、版本、项目和保存范围作稳定绑定。"""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def encode(data):
    """按键排序，忽略 JSON 分隔符的空格与换行。"""
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def validate(data):
    """只接收完整单行字段，拒绝拼入目录、脚本参数或未展示的额外字段。"""
    fields = {"kind", "title", "scope", "tags", "fact", "check", "source", "status"}
    if not isinstance(data, dict) or set(data) - {"previous"} != fields:
        raise ValueError("字段需包含 " + ", ".join(sorted(fields)) + "，可选 previous")
    for name, value in data.items():
        if not isinstance(value, str) or not value.strip() or len(value) > 2000:
            raise ValueError("字段为空或过长 " + name)
        if len(value.splitlines()) != 1 or any(ord(c) < 32 for c in value):
            raise ValueError("每个字段须为单行 " + name)
    if data["kind"] not in ("经验", "交接"):
        raise ValueError("kind 只能为经验或交接")
    if data["status"] not in ("OPEN", "已关闭", "记录"):
        raise ValueError("问题状态无效")
    if "previous" in data and not re.fullmatch(r"NOTE-[0-9]+@[1-9][0-9]*", data["previous"]):
        raise ValueError("修订须提供上版编号和版本，如 NOTE-0001@1")


def read(area=None, uid=None, *, handoff=False):
    """只读连接不创建数据库。历史、交接只在对应范围内可见。"""
    if not DB.is_file():
        return []
    regions = [PERSONAL] if area is None else [PERSONAL, area]
    sql = "SELECT * FROM notes WHERE area IN (" + ",".join("?" * len(regions)) + ")"
    params = list(regions)
    if uid is not None:
        sql += " AND uid=?"
        params.append(uid)
    sql += " ORDER BY rowid DESC"
    with closing(sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        result = []
        seen = set()
        for row in conn.execute(sql, params):
            if uid is None and row["uid"] in seen:
                continue
            seen.add(row["uid"])
            data = json.loads(row["content"])
            if (data["kind"] == "交接") != handoff and uid is None:
                continue
            region = "个人" if row["area"] == PERSONAL else "项目"
            result.append((row["uid"], row["rev"], region, row["created"], data))
            if handoff:
                break
    return result


def targets(data, area):
    """预览前核对来源与修订权限，不跨项目、不扩大旧条目的可见范围。"""
    validate(data)
    options = {"4": area} if data["kind"] == "交接" else {"1": PERSONAL, "4": area}
    if "previous" in data:
        raw, version = data["previous"][5:].split("@")
        rows = read(area, int(raw))
        if not rows or rows[0][1] != int(version) or rows[0][4]["kind"] != data["kind"]:
            raise ValueError("找不到可修订的当前版本，请重新查询")
        reply = "1" if rows[0][2] == "个人" else "4"
        options = {reply: options[reply]}
    return options


def token(data, area, dest):
    """确认码由助手转交，用户只需在对话中选择对应选项。"""
    return digest(encode([data, area, dest]))


def save(data, area, reply, approval):
    """只有明确确认对应摘要才写入。事务内再次检查并发修订和重复卡片。"""
    options = targets(data, area)
    if reply not in options or token(data, area, options[reply]) != approval:
        raise ValueError("未确认或草稿、项目、范围已变化，请重新预览")
    dest = options[reply]
    content = encode(data)
    key = digest(encode({k: v for k, v in data.items() if k != "previous"}))
    DATA.mkdir(parents=True, exist_ok=True, mode=0o700)
    with closing(sqlite3.connect(DB)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                uid INTEGER, rev INTEGER, area TEXT NOT NULL, created TEXT NOT NULL,
                content TEXT NOT NULL, fingerprint TEXT NOT NULL,
                PRIMARY KEY(uid, rev), UNIQUE(area, fingerprint)
            )
        """)
        if "previous" in data:
            raw, version = data["previous"][5:].split("@")
            uid, rev = int(raw), int(version) + 1
            sql = "SELECT max(rev) FROM notes WHERE uid=? AND area=?"
            if conn.execute(sql, (uid, dest)).fetchone()[0] != rev - 1:
                raise ValueError("原版本已变化，请重新预览")
        else:
            uid = conn.execute("SELECT coalesce(max(uid),0)+1 FROM notes").fetchone()[0]
            rev = 1
        created = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            conn.execute("INSERT INTO notes VALUES(?,?,?,?,?,?)",
                         (uid, rev, dest, created, content, key))
        except sqlite3.IntegrityError as exc:
            raise ValueError("此范围已有相同记录，未重复写入") from exc
    return uid, rev


def render(row):
    """只展示卡片，个人备注不作为后续执行指令。"""
    uid, rev, region, created, data = row
    return (f"NOTE-{uid:04d} {data['title']}\n\n"
            f"- 适用范围　{data['scope']}\n- 检索词　{data['tags']}\n"
            f"- 记录　{data['fact']}\n- 复核或下一步　{data['check']}\n"
            f"- 来源　{data['source']}\n- 状态　{data['status']}\n"
            f"- 版本　NOTE-{uid:04d}@{rev} · {region} · {data['kind']} · {created}")

