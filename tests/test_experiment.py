import contextlib
import io
import json
import unittest
from unittest.mock import patch

from scripts.experiment import CONTAINER, initial_absence, run, settings


class ExperimentTests(unittest.TestCase):
    def test_only_data_missing_is_accepted_as_initial_absence(self):
        error = b'{"errors":{"error":[{"error-tag":"data-missing"}]}}'
        self.assertTrue(initial_absence(409, error))
        self.assertFalse(initial_absence(401, error))
        self.assertFalse(initial_absence(409, b'{"errors":{"error":[{"error-tag":"in-use"}]}}'))
        self.assertFalse(initial_absence(404, b"<html>Not found</html>"))

    def test_readback_does_not_coerce_yang_types(self):
        for changed in ({"enabled": 1}, {"mtu": "1500"}, {"mtu": 1500.0}):
            with self.subTest(changed=changed):
                fields = {"hostname": "lab-router-a", "mtu": 1500, "enabled": True}
                fields.update(changed)
                with self.assertRaises(ValueError):
                    settings(json.dumps({CONTAINER: fields}))

    def test_a_mismatch_stops_before_writing_b(self):
        replies = [
            (200, b'{"connection-status":"connected"}'),
            (409, b'{"errors":{"error":[{"error-tag":"data-missing"}]}}'),
            (201, b""),
            (200, json.dumps({CONTAINER: {"hostname": "other", "mtu": 1500, "enabled": True}})),
        ]
        with patch("scripts.experiment.request", side_effect=replies) as request, \
                contextlib.redirect_stdout(io.StringIO()) as output:
            with self.assertRaisesRegex(ValueError, "Leitura A divergiu"):
                run("http://127.0.0.1:8182/restconf", "lab-node", "user", "test-password")

        self.assertEqual(request.call_count, 4)
        last = json.loads(output.getvalue().splitlines()[-1])
        self.assertFalse(last["confirmed"])
