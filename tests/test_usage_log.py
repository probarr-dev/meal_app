"""The usage log accepts events and files them under the signed-in person, whatever the body claims."""
import os, sys, tempfile, unittest

os.environ.setdefault("MEALPLAN_DB", os.path.join(tempfile.mkdtemp(), "t.db"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import server  # noqa: E402


class UsageLog(unittest.TestCase):
    def test_log(self):
        server.init_db()
        c = server.db()
        pid = c.execute("INSERT INTO person(name,role) VALUES ('LogKid','child')").lastrowid
        h = server.Handler.__new__(server.Handler)
        h.me, h.send_json = {"id": pid}, lambda *a: a
        h.api_post(c, "/api/log", {"events": [{"t": 4102444800000, "type": "tick", "d": {"item": "milk"}}, "junk"]})
        got = [tuple(r) for r in c.execute("SELECT type, data FROM usage_log WHERE person_id=?", (pid,))]
        self.assertEqual(got, [("tick", '{"item": "milk"}')])
        self.assertIn("/api/log", server.READ_ONLY_POSTS)


if __name__ == "__main__":
    unittest.main()
