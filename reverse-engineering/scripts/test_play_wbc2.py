"""Run from the repo root: python3 reverse-engineering/scripts/test_play_wbc2.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import play_wbc2 as play  # noqa: E402


class ParseTests(unittest.TestCase):
    def test_reads_a_sequence_of_actions(self):
        self.assertEqual(
            play.parse("click 10 20 wait 1.5 key ctrl+c drag 1 2 3 4 shot base".split()),
            [("click", (10, 20)), ("wait", (1.5,)), ("key", ("ctrl+c",)), ("drag", (1, 2, 3, 4)), ("shot", ("base",))],
        )

    def test_rejects_a_bad_sequence_before_anything_runs(self):
        for words in (["jump"], ["click", "10"], ["click", "a", "b"], ["shot", "../escape"], ["wait", "-1"]):
            with self.subTest(words), self.assertRaises(ValueError):
                play.parse(words)


class IsolationTests(unittest.TestCase):
    def test_unreadable_prefix_subdirectory_aborts_isolation(self):
        with tempfile.TemporaryDirectory() as folder:
            private = Path(folder) / "private"
            private.mkdir(mode=0)
            try:
                with self.assertRaises(PermissionError):
                    play.isolate(Path(folder))
            finally:
                private.chmod(0o700)

    def test_hard_linked_screenshot_preserves_original(self):
        from unittest.mock import Mock, patch
        with tempfile.TemporaryDirectory() as folder:
            original = Path(folder) / "original"
            original.write_bytes(b"keep")
            (Path(folder) / "menu.png").hardlink_to(original)
            screen = Mock()
            window = screen.window.return_value
            window.get_geometry.return_value = Mock(width=1, height=1)
            window.get_image.return_value.data = bytes(4)
            with patch.object(play, "SHOTS", Path(folder)):
                with self.assertRaises(RuntimeError):
                    play.Screen.shot(screen, "menu")
            self.assertEqual(original.read_bytes(), b"keep")

    def test_home_links_become_private_folders(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            home = root / "home"
            home.mkdir()
            (home / "save.dat").write_text("owner")
            user = root / "prefix" / "drive_c" / "users" / "someone"
            user.mkdir(parents=True)
            (user / "Documents").symlink_to(home)
            (user / "AppData").mkdir()
            play.isolate(root / "prefix")
            self.assertTrue((user / "Documents").is_dir() and not (user / "Documents").is_symlink())
            self.assertEqual(list((user / "Documents").iterdir()), [])
            self.assertEqual((home / "save.dat").read_text(), "owner")

    def test_nested_links_and_drives_cannot_escape(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            home = root / "home"
            home.mkdir()
            (home / "untouched").symlink_to(root)
            prefix = root / "prefix"
            users = prefix / "drive_c/users"
            (users / "alice/AppData").mkdir(parents=True)
            (users / "bob").symlink_to(home)
            (users / "alice/AppData/link").symlink_to(home)
            (prefix / "dosdevices").mkdir()
            (prefix / "dosdevices/z:").symlink_to("/")
            play.isolate(prefix)
            self.assertTrue((home / "untouched").is_symlink())
            self.assertFalse((users / "bob").is_symlink())
            self.assertFalse((users / "alice/AppData/link").is_symlink())
            self.assertFalse((prefix / "dosdevices/z:").exists())

    def test_foreign_gamescope_command_is_not_ours(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder) / "saved"
            saved.write_text("123 123 123 456")
            with patch.object(play, "PID_FILE", saved), patch.object(play, "identity", return_value=(123,123,123,456)), patch.object(Path, "resolve", return_value=Path("/usr/bin/gamescope")), patch.object(Path, "read_bytes", return_value=b"gamescope\0--other\0"):
                self.assertIsNone(play.running())

    def test_stop_refuses_redirected_workspace(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "outside").mkdir()
            (root / "reverse-engineering").symlink_to(root / "outside")
            with patch.object(play, "ROOT", root), patch.object(play, "PLAY", root / "reverse-engineering/extracted/play"):
                with self.assertRaises(RuntimeError):
                    play.stop()

    def test_stale_display_file_cannot_authorize_a_connection(self):
        from unittest.mock import patch
        with patch.object(play, "running", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "No live"):
                play.Screen()

    def test_connection_from_another_session_is_refused(self):
        import socket
        import os
        connection, peer = socket.socketpair()
        with connection, peer:
            with self.assertRaises(RuntimeError):
                play.verify_peer(connection, os.getsid(0) + 1)

    def test_only_the_private_display_receives_input(self):
        self.assertEqual(play.private_display("DISPLAY=:2\nGAMESCOPE_WAYLAND_DISPLAY=gamescope-0\n", ":0"), ":2")
        for text, owner in (("DISPLAY=:0\n", ":0"), ("DISPLAY=:1\n", ":0"), ("DISPLAY=:2\nGAMESCOPE_WAYLAND_DISPLAY=g\n", ":2"), ("", None)):
            with self.subTest(text), self.assertRaises(RuntimeError):
                play.private_display(text, owner)


if __name__ == "__main__":
    unittest.main()
