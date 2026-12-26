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
    def test_memory_prefers_matching_notes(self):
        app.save_note("Drohnen Thermografie")
        app.save_note("Kaffee am Morgen")
        result = json.loads(app.memory_context("Wozu dient Thermografie?", limit=30))
        self.assertEqual(result, ["Drohnen Thermografie"])

    def test_memory_uses_whole_notes_and_valid_json(self):
        app.save_note('Zitat: "' * 200)
        for i in range(12):
            app.save_note(f"Notiz {i} " + "x" * 1900)
        context = app.memory_context("Zitat", limit=4000)
        parsed = json.loads(context)
        self.assertLessEqual(len(context), 4000)
        self.assertTrue(parsed)
        self.assertTrue(all(n in [v["text"] for v in app.notes()] for n in parsed))

    def test_document_is_user_context_and_not_saved(self):
        doc = {"name": "bericht.txt", "text": "Testdokument: 42"}
        with patch.object(app, "ollama", return_value={"message":{"content":"OK"}}) as api:
            app.chat("test", [{"role":"user","content":"Fasse zusammen"}], False, doc)
            messages = api.call_args.args[1]["messages"]
            self.assertEqual(messages[0]["role"], "system")
            self.assertNotIn(doc["text"], messages[0]["content"])
            self.assertEqual(messages[1]["role"], "user")
            self.assertIn(doc["text"], messages[1]["content"])
            self.assertEqual(messages[-1]["content"], "Fasse zusammen")
        self.assertEqual(app.notes(), [])

    def test_document_can_be_removed(self):
        with patch.object(app, "ollama", return_value={"message":{"content":"OK"}}) as api:
            app.chat("test", [{"role":"user","content":"Hi"}], False, None)
            self.assertEqual(len(api.call_args.args[1]["messages"]), 2)

    def test_invalid_documents_rejected(self):
        docs = [42, {}, {"name":"x", "text":" "},
                {"name":"x", "text":"a" * (app.DOCUMENT_LIMIT + 1)},
                {"name":"x", "text":"a" + chr(0) + "b"},
                {"name":"x" * 201, "text":"ok"}]
        for doc in docs:
            with self.subTest(doc_type=type(doc)):
                with patch.object(app, "ollama") as api:
                    with self.assertRaises(ValueError):
                        app.chat("test", [{"role":"user","content":"Hi"}], False, doc)
                    api.assert_not_called()

    def test_document_http_route(self):
        doc = {"name":"demo.txt", "text":"Beispielinhalt"}
        data = {"model":"test", "messages":[{"role":"user","content":"Fasse zusammen"}],
                "memory":False, "document":doc}
        with app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/chat"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with patch.object(app, "ollama", return_value={"message":{"content":"OK"}}) as api:
                    def request(body):
                        return urllib.request.Request(url, data=json.dumps(body).encode(),
                            headers={"X-Local-Token": app.TOKEN, "Content-Type":"application/json"})
                    with opener.open(request(data), timeout=3) as response:
                        self.assertEqual(json.load(response), {"answer":"OK"})
                    self.assertIn(doc["text"], api.call_args.args[1]["messages"][1]["content"])
                    invalid = dict(data, document={"name":"x","text":"a"*(app.DOCUMENT_LIMIT+1)})
                    with self.assertRaises(urllib.error.HTTPError) as err:
                        opener.open(request(invalid), timeout=3)
                    self.assertEqual(err.exception.code, 400)
                    err.exception.close()
                    self.assertEqual(api.call_count, 1)
            finally:
                server.shutdown()
                thread.join(timeout=3)
        self.assertEqual(app.notes(), [])

    def test_document_limit(self):
        doc = {"name":"x.txt","text":"a" * app.DOCUMENT_LIMIT}
        self.assertEqual(app.validate_document(doc), doc)

    def test_html_has_document_controls(self):
        self.assertIn('id="docfile"', app.HTML)
        self.assertIn('id="removedoc"', app.HTML)
        self.assertNotIn(chr(0), app.HTML)

    def test_reject_cloud(self):
        with self.assertRaises(ValueError): app.chat("model:cloud",[{"role":"user","content":"Hi"}])
    def test_reject_invalid_role(self):
        with self.assertRaises(ValueError): app.chat("test",[{"role":"system","content":"Hi"}])
    def test_no_answer(self):
        with patch.object(app,"ollama",return_value={}):
            with self.assertRaises(RuntimeError): app.chat("test",[{"role":"user","content":"Hi"}])

if __name__=="__main__":
    unittest.main()
