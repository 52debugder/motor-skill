"""临时环境端到端验证命令行、确认和项目隔离。"""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "motor" / "scripts"
CARD = dict(kind="经验", title="回调低于预期", scope="合成场景", tags="计数回归",
            fact="尚未独立核对", check="同窗计数", source="样例", status="OPEN")


class NoteTests(unittest.TestCase):
    def setUp(self):
        """每次创建两个同名项目，不读取真实个人目录。"""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.home = self.base / "独立用户"
        self.a = self.base / "a" / "电机"
        self.b = self.base / "b" / "电机"
        self.a.mkdir(parents=True)
        self.b.mkdir(parents=True)

    def cli(self, *args, data=None, ok=True, root=None, search=False):
        """通过真实子进程传递中文和退出码。"""
        cmd = [sys.executable, "-X", "utf8", "-B"]
        script = "find_case.py" if search else "notes.py"
        cmd.extend([str(SCRIPTS / script), "--project", str(root or self.a), *args])
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        env = dict(os.environ, CODEX_HOME=str(self.home))
        run = subprocess.run(cmd, env=env, input=raw, capture_output=True)
        self.assertEqual(run.returncode == 0, ok, run.stderr.decode("utf-8"))
        return run.stdout.decode("utf-8")

    def preview(self, data=CARD, choice="4"):
        """获取某一范围的内容指纹。"""
        reply = self.cli("preview", data=data)
        return next(s.split()[-1] for s in reply.splitlines() if s.startswith(choice + " "))

    def save(self, data=CARD, choice="4", **opts):
        code = self.preview(data, choice)
        return self.cli("save", "--reply", choice, "--confirm", code, data=data, **opts)

    def test_no_write(self):
        """空库检索、预览、拒绝、缺确认、改卡、换项目或范围都不建库。"""
        self.cli("list")
        self.cli("resume")
        code = self.preview()
        self.cli("save", data=CARD, ok=False)
        for reply in ("1", "2", "3", "保存"):
            self.cli("save", "--reply", reply, "--confirm", code, data=CARD, ok=False)
        args = ("save", "--reply", "4", "--confirm", code)
        self.cli(*args, data=dict(CARD, fact="改动"), ok=False)
        self.cli(*args, data=CARD, root=self.b, ok=False)
        self.cli("preview", data=dict(CARD, status="擅自通过"), ok=False)
        self.assertFalse(self.home.exists())

    def test_project(self):
        """项目记录仅限对应根目录，个人记录可跨工程。"""
        self.assertIn("NOTE-0001@1", self.save())
        self.save(ok=False)
        self.assertIn("NOTE-0001", self.cli("计数回归", search=True))
        self.assertNotIn("NOTE-0001", self.cli("NOTE-0001", root=self.b, search=True))
        self.assertNotIn("NOTE-0001", self.cli("history", "NOTE-0001", root=self.b))
        self.assertNotIn("NOTE-0001", self.cli("--public", "计数回归", search=True))
        self.save(dict(CARD, title="个人经验", source="补充 ADC-002"), choice="1")
        self.assertIn("个人经验", self.cli("NOTE-0002", root=self.b, search=True))
        self.assertIn("个人经验", self.cli("ADC-002", root=self.b, search=True))

    def test_revision(self):
        """并发更正不能覆盖新版本，原版本仍可回看。"""
        self.save()
        update = dict(CARD, fact="新增反证", previous="NOTE-0001@1")
        self.cli("preview", data=update, root=self.b, ok=False)
        token = self.preview(update)
        self.assertIn("NOTE-0001@2", self.save(update))
        self.cli("save", "--reply", "4", "--confirm", token, data=update, ok=False)
        previous = self.cli("history", "NOTE-0001")
        self.assertIn("NOTE-0001@1", previous)
        self.assertIn("新增反证", previous)
        self.assertNotIn("尚未独立核对", self.cli("NOTE-0001", search=True))

    def test_resume(self):
        """交接只允许项目区，恢复最新一条，普通检索排除交接。"""
        note = dict(CARD, kind="交接")
        preview = self.cli("preview", data=note)
        self.assertNotIn("1 个人", preview)
        self.save(note)
        self.save(dict(note, title="新交接"))
        self.assertIn("新交接", self.cli("resume"))
        self.assertNotIn("回调低于预期", self.cli("resume"))
        self.assertNotIn("新交接", self.cli("resume", root=self.b))
        self.assertNotIn("新交接", self.cli("计数回归", search=True))


if __name__ == "__main__":
    unittest.main(verbosity=2)

