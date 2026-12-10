import unittest
from scripts.preflight import local_base, connection_states


class PreflightTests(unittest.TestCase):
    def test_local(self):
        self.assertEqual(local_base("http://127.0.0.1:8182/restconf/"), "http://127.0.0.1:8182/restconf")

    def test_reject_nonlocal_and_credentials(self):
        for url in ("http://example.org/restconf", "http://user:secret@localhost/restconf", "http://localhost/?x=1"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                local_base(url)

    def test_extract_status_only(self):
        data = {"node": [{"netconf-node:connection-status": "connected", "password": "dummy"}, {"connection-status": "unexpected"}]}
        self.assertEqual(connection_states(data), ["connected", "outro"])


if __name__ == "__main__":
    unittest.main()
