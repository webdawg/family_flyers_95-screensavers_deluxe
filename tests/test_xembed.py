import os
from pathlib import Path
import subprocess
import sys
import time
import unittest

try:
    import gi

    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    from gi.repository import Gtk
except Exception:
    Gtk = None


@unittest.skipUnless(os.environ.get("DISPLAY") and Gtk is not None, "GTK XEmbed test needs an X11 display and PyGObject")
class XEmbedTests(unittest.TestCase):
    def test_app_embeds_into_an_x11_socket(self):
        Gtk.init([])
        socket = Gtk.Socket()
        host = Gtk.Window(title="temporary XEmbed test host")
        host.set_default_size(480, 270)
        host.add(socket)
        host.show_all()

        project = Path(__file__).resolve().parents[1]
        env = os.environ.copy()
        env["PYTHONPATH"] = str(project / "src") + os.pathsep + env.get("PYTHONPATH", "")
        env["XSCREENSAVER_WINDOW"] = str(socket.get_id())
        process = subprocess.Popen(
            [sys.executable, "-m", "family_flyers_95", "--count", "5", "--seed", "1"],
            cwd=project,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            deadline = time.monotonic() + 5.0
            embedded = False
            while time.monotonic() < deadline:
                while Gtk.events_pending():
                    Gtk.main_iteration_do(False)
                if socket.get_plug_window() is not None:
                    embedded = True
                    break
                if process.poll() is not None:
                    break
                time.sleep(0.025)
            self.assertTrue(embedded, "GTK screensaver process did not attach to the XEmbed socket")
        finally:
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2.0)
            host.destroy()
            while Gtk.events_pending():
                Gtk.main_iteration_do(False)


if __name__ == "__main__":
    unittest.main()
