"""安装、重复安装、更新失败与原始资料保护。"""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import install


class InstallerTests(unittest.TestCase):
    def setUp(self):
        """隔离中文路径、用户指引与项目工作区。"""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name) / "用户"
        self.project = Path(temp.name) / "测试 工程"
        self.project.mkdir()
        self.guide = self.home / "AGENTS.md"
        self.local = self.project / "AGENTS.md"
        self.dest = self.home / "skills" / "motor"
        self.notes = self.home / "motor-data" / "notes.sqlite3"

    def test_repeat(self):
        """首次追加保留 BOM 与原始字节，二次执行完全一致。"""
        self.home.mkdir()
        before = "保留原文\r\n".encode("utf-8-sig")
        self.guide.write_bytes(before)
        self.notes.parent.mkdir()
        self.notes.write_bytes(b"private")
        install.install(self.home, self.project)
        first = self.guide.read_bytes()
        self.assertTrue(first.startswith(before))
        self.assertIn(install.BEGIN, self.local.read_text(encoding="utf-8"))
        self.assertEqual(next(self.home.rglob("user.md")).read_bytes(), before)
        install.install(self.home, self.project)
        self.assertEqual(first, self.guide.read_bytes())
        self.assertEqual(self.local.read_bytes().count(install.BEGIN.encode()), 1)
        self.assertEqual(self.notes.read_bytes(), b"private")
        self.assertEqual(install.inventory(self.dest, install.FILES),
                         install.inventory(install.SOURCE, install.FILES))

    def test_safe_install(self):
        """预演零写入。同名未托管、用户修改均不覆盖。"""
        install.install(self.home, self.project, dry_run=True)
        self.assertFalse(self.home.exists())
        self.assertFalse(self.local.exists())
        self.dest.mkdir(parents=True)
        with self.assertRaises(ValueError):
            install.install(self.home)
        self.dest.rmdir()
        install.install(self.home, router=False)
        self.assertFalse(self.guide.exists())
        (self.dest / "SKILL.md").write_bytes(b"mine")
        with self.assertRaises(ValueError):
            install.install(self.home)
        self.assertEqual((self.dest / "SKILL.md").read_bytes(), b"mine")

    def test_update(self):
        """以少一个文件的旧版清单模拟更新，备份和数据库均应保留。"""
        install.install(self.home)
        marker = self.dest / install.MARK
        data = json.loads(marker.read_bytes())
        name = "scripts/notes.py"
        data.pop(name)
        marker.write_bytes(json.dumps(data).encode())
        (self.dest / name).unlink()
        self.notes.parent.mkdir()
        self.notes.write_bytes(b"private")
        install.install(self.home)
        self.assertTrue((self.dest / name).is_file())
        self.assertTrue(list(self.home.glob("motor-backups/*/motor/SKILL.md")))
        self.assertEqual(self.notes.read_bytes(), b"private")

    def test_rollback(self):
        """模拟最后一步无法移动，用户和项目指引应恢复原状。"""
        self.home.mkdir()
        self.guide.write_bytes(b"keep")
        with patch.object(Path, "rename", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                install.install(self.home, self.project)
        self.assertEqual(self.guide.read_bytes(), b"keep")
        self.assertFalse(self.local.exists())
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

