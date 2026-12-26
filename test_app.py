import tempfile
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
