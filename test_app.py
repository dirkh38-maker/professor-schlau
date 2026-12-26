import json
import tempfile
import threading
import urllib.request
import urllib.error
import unittest
from pathlib import Path
from unittest.mock import patch
import app

class TestApp(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        p=patch.object(app,"DATA",Path(self.temp.name))
        p.start()
        self.addCleanup(p.stop)
    def test_memory(self):
        app.save_note("Testnotiz")
        n=app.notes()
        self.assertEqual(n[0]["text"],"Testnotiz")
        app.delete_note(n[0]["id"])
        self.assertEqual(app.notes(),[])
    def test_empty_note(self):
        with self.assertRaises(ValueError): app.save_note("   ")
    def test_export_notes(self):
        app.save_note('Umlaute: äöü und "Zitat"')
        app.save_note("Zweite Notiz")
        backup = app.export_notes()
        self.assertEqual(backup["format"], "professor-schlau-notes")
        self.assertEqual(backup["version"], 1)
        self.assertTrue(backup["exported_at"])
        self.assertEqual(json.loads(json.dumps(backup))["notes"], app.notes())
        self.assertEqual(len(app.notes()), 2)

    def test_export_empty_notes(self):
        self.assertEqual(app.export_notes()["notes"], [])

    def test_export_requires_token(self):
        app.save_note("Nur lokal")
        with app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/notes/export"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with self.assertRaises(urllib.error.HTTPError) as err:
                    opener.open(url, timeout=3)
                self.assertEqual(err.exception.code, 403)
                err.exception.close()
                req = urllib.request.Request(url, headers={"X-Local-Token": app.TOKEN})
                with opener.open(req, timeout=3) as response:
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.headers["Cache-Control"], "no-store")
                    self.assertEqual(json.load(response)["notes"], app.notes())
            finally:
                server.shutdown()
                thread.join(timeout=3)

    def test_reject_non_text_note(self):
        for value in (None, 42, {}):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    app.save_note(value)

    def test_chat_context(self):
        app.save_note("Mein Hobby ist Modellbau")
        with patch.object(app,"ollama",return_value={"message":{"content":"Hallo"}}) as api:
            self.assertEqual(app.chat("test",[{"role":"user","content":"Hi"}]),"Hallo")
            self.assertIn("Modellbau",api.call_args.args[1]["messages"][0]["content"])
            app.chat("test",[{"role":"user","content":"Hi"}],False)
            self.assertNotIn("Modellbau",api.call_args.args[1]["messages"][0]["content"])
    def test_reject_cloud(self):
        with self.assertRaises(ValueError): app.chat("model:cloud",[{"role":"user","content":"Hi"}])
    def test_reject_invalid_role(self):
        with self.assertRaises(ValueError): app.chat("test",[{"role":"system","content":"Hi"}])
    def test_no_answer(self):
        with patch.object(app,"ollama",return_value={}):
            with self.assertRaises(RuntimeError): app.chat("test",[{"role":"user","content":"Hi"}])

if __name__=="__main__":
    unittest.main()
