#!/usr/bin/env python3
"""Exercise a second desktop app on an isolated display and D-Bus session."""
import http.server
import json
import sqlite3
import subprocess
import threading
import time

from gui_harness import Desktop, ROOT, wait_for


FIXTURE = """
import sys
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import GLib, Gtk
from pathlib import Path
GLib.set_prgname('TelegramDesktop')
GLib.set_application_name('TelegramDesktop')
workspace = Path(sys.argv[1])
window = Gtk.Window(title='Fixture inbox')
window.set_default_size(300, 150)
box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
draft = Gtk.Entry()
draft.get_accessible().set_name('Message draft')
draft.set_text('Original draft')
draft.connect('changed', lambda field: (workspace / 'draft').write_text(field.get_text()))
button = Gtk.Button(label='Send to fixture')
button.connect('clicked', lambda _: (workspace / 'sent').write_text(draft.get_text()))
search = Gtk.Entry()
search.get_accessible().set_name('Search')
results = Gtk.Label()
search.connect('changed', lambda field: results.set_text('Match for ' + field.get_text()))
box.pack_start(draft, False, False, 0)
box.pack_start(button, False, False, 0)
box.pack_start(search, False, False, 0)
box.pack_start(results, False, False, 0)
window.add(box)
window.show_all()
Gtk.main()
"""


class Model(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        messages = request["messages"]
        assert "desktop.inspect" in messages[0]["content"]
        results = [m["content"].split("\n", 1)[1] for m in messages
                   if m["content"].startswith("TOOL RESULT")]
        app = "TelegramDesktop"
        goal = next(m["content"] for m in reversed(messages)
                    if m["role"] == "user" and not m["content"].startswith("TOOL RESULT"))
        searching = goal == "Search Telegram for fixture phrase."
        if searching and not results:
            answer = ("desktop.inspect", {"app": app})
        elif searching and len(results) == 1:
            answer = ("desktop.search", {"app": "Telegram", "query": "fixture phrase"})
        elif searching:
            assert json.loads(results[-1])["matches"][0]["name"] == "Match for fixture phrase", results
            answer = None
        elif len(results) == 0:
            answer = ("desktop.apps", {})
        elif len(results) == 1:
            assert app in json.loads(results[0])["running"], results
            answer = ("desktop.inspect", {"app": app})
        elif len(results) in (2, 3, 4):
            controls = {node["name"]: node["id"] for node in json.loads(results[1])["elements"]}
            if len(results) == 2:
                answer = ("desktop.read", {"id": controls["Message draft"]})
            elif len(results) == 3:
                assert results[2] == "Original draft", results
                answer = ("desktop.type", {"id": controls["Message draft"], "text": "Approved fixture draft"})
            else:
                answer = ("desktop.activate", {"id": controls["Send to fixture"], "recipient": "Fixture inbox"})
        elif len(results) == 5:
            assert results[4] == "Activated the approved desktop control.", results
            answer = ("desktop.inspect", {"app": app})
        else:
            assert "elements" in json.loads(results[5]), results
            answer = None
        summary = "Match for fixture phrase" if searching else "Fixture message sent."
        result = ({"kind": "done", "summary": summary, "success": True} if answer is None
                  else {"kind": "tool", "name": answer[0], "arguments": answer[1]})
        body = json.dumps({"choices": [{"message": {"content": json.dumps(result)}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Model) as server, Desktop() as app:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    env = dict(app.env)
    env.pop("AT_SPI_BUS_ADDRESS", None)
    env["NO_AT_BRIDGE"] = "0"
    env["GDK_BACKEND"] = "x11"
    runtime = app.path / "runtime"
    runtime.mkdir(mode=0o700)
    env["XDG_RUNTIME_DIR"] = str(runtime)
    app.env = env
    launcher = subprocess.Popen(["/usr/libexec/at-spi-bus-launcher", "--launch-immediately"],
                                env=env, stderr=subprocess.DEVNULL)
    fixture = None
    try:
        def bus_ready():
            result = subprocess.run(
                ["gdbus", "call", "--session", "--dest", "org.a11y.Bus", "--object-path",
                 "/org/a11y/bus", "--method", "org.a11y.Bus.GetAddress"],
                env=env, capture_output=True, text=True, timeout=2)
            return result.returncode == 0

        wait_for(bus_ready)
        fixture = subprocess.Popen(["/usr/bin/python3", "-c", FIXTURE, app.path], env=env)
        db_path = app.path / "data/qyroq/qyroq.db"
        db_path.parent.mkdir(parents=True)
        launchers = app.path / "data/applications"
        launchers.mkdir()
        (launchers / "qyroq-launch-fixture.desktop").write_text(
            f"[Desktop Entry]\nType=Application\nName=Qyroq Launch Fixture\n"
            f"Exec=/usr/bin/touch {app.path / 'launched'}\n"
        )
        with sqlite3.connect(db_path) as db:
            db.execute("CREATE TABLE settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)")
            db.executemany("INSERT INTO settings VALUES (?,?)", [
                ("workspace", str(app.path)), ("native:service", "custom"), ("native:custom:model", "fixture"),
                ("native:custom:endpoint", f"http://127.0.0.1:{server.server_port}/v1"),
            ])

        def sql(query, values=()):
            with sqlite3.connect(db_path) as db:
                return db.execute(query, values).fetchall()

        app.start()
        time.sleep(.8)
        app.click(500, 747)
        app.type("buka Qyroq Launch Fixture")
        app.key("Return")
        wait_for(lambda: (app.path / "launched").exists())
        wait_for(lambda: sql("SELECT state FROM runs") == [("completed",)])
        assert sql("SELECT tool,state FROM actions ORDER BY id") == [("desktop.open", "completed")]
        app.stop()
        app.start()
        (app.path / "launched").unlink()
        app.click(500, 747)
        app.type("buka Qyroq Launch Fixture")
        app.key("Return")
        wait_for(lambda: (app.path / "launched").exists())
        wait_for(lambda: sql("SELECT state FROM runs ORDER BY id") == [("completed",)] * 2)
        assert sql("SELECT tool,state FROM actions WHERE run_id=2") == [("desktop.open", "completed")]
        assert sql("SELECT count(*) FROM settings WHERE key GLOB 'approval:v1:*'") == [(0,)]
        app.click(500, 747)
        app.type("Search Telegram for fixture phrase.")
        app.key("Return")
        wait_for(lambda: sql("SELECT state FROM runs ORDER BY id") == [("completed",)] * 3)
        assert sql("SELECT tool,state FROM actions WHERE run_id=3") == [("desktop.search", "completed")]
        app.click(500, 747)
        app.type("Read the fixture draft and send the approved replacement.")
        app.key("Return")
        wait_for(lambda: sql("SELECT tool,state FROM actions WHERE run_id=(SELECT max(id) FROM runs)") == [("agent.run", "pending")])
        app.approve_action()
        wait_for(lambda: sql("SELECT state FROM actions WHERE run_id=(SELECT max(id) FROM runs) AND tool='desktop.activate'") == [("pending",)])
        wait_for(lambda: (app.path / "draft").read_text() == "Approved fixture draft")
        time.sleep(.22)
        assert not (app.path / "sent").exists()
        app.approve_action()
        wait_for(lambda: (app.path / "sent").exists())
        assert (app.path / "sent").read_text() == "Approved fixture draft"
        wait_for(lambda: sql("SELECT state FROM runs ORDER BY id") == [("completed",)] * 4)
        assert sql("SELECT count(*) FROM actions WHERE tool='desktop.activate' AND state='completed'") == [(1,)]
        print("PASS desktop GUI: policy-auto launch/search on restart, run-start approval for model task, scoped reads, separate send approval")
    finally:
        for process in (fixture, launcher):
            if process is not None:
                process.terminate()
                process.wait(timeout=5)
        server.shutdown()
