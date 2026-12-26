"""在对话中预览、确认、回查本地经验卡。草稿从标准输入读取，不落盘。"""
import argparse
import json
import re
import sqlite3
import sys

import storage


def main():
    """保存命令与预览命令分开，拒绝默认同意。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="当前项目根目录")
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("preview")
    commit = commands.add_parser("save")
    commit.add_argument("--reply", required=True, choices=["1", "4"])
    commit.add_argument("--confirm", required=True)
    commands.add_parser("resume")
    commands.add_parser("list")
    history = commands.add_parser("history")
    history.add_argument("id", type=str.upper)
    args = parser.parse_args()
    try:
        area = storage.project_key(args.project)
        if args.cmd in ("preview", "save"):
            data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
            if args.cmd == "preview":
                choices = storage.targets(data, area)
                print("仅预览，尚未保存。", storage.encode(data))
                for reply, dest in choices.items():
                    label = "个人" if reply == "1" else "仅本项目"
                    print(reply, label, storage.token(data, area, dest))
                return
            uid, rev = storage.save(data, area, args.reply, args.confirm)
            rows = storage.read(area, uid)
            if not any(row[1] == rev and row[4] == data for row in rows):
                raise ValueError("写后回读异常，请核对本地历史")
            print(f"已保存并回读 NOTE-{uid:04d}@{rev}，仅本机。")
            return

        # 查询未找到时不要猜测或回退到其他项目。
        uid = None
        if args.cmd == "history":
            if not re.fullmatch(r"NOTE-[0-9]+", args.id):
                raise ValueError("需提供本地编号 NOTE-xxxx")
            uid = int(args.id[5:])
        rows = storage.read(area, uid, handoff=args.cmd == "resume")
        print("\n\n".join(map(storage.render, rows)) or "本范围暂无记录。")
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

