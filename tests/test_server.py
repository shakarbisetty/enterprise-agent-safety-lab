import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import src.server as server_module
from src.workflow import WorkflowStore


class HTTPValidationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            server_module.Handler,
        )
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(
            target=cls.httpd.serve_forever,
            daemon=True,
        )
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join()

    def setUp(self):
        # Give each test an independent in-memory workflow store.
        server_module.STORE = WorkflowStore()
        self.url = (
            f"http://127.0.0.1:{self.port}"
            "/api/approvals/TEST/decision"
        )

    def post(self, body):
        request = Request(
            self.url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request) as response:
                return response.status, json.loads(response.read())
        except HTTPError as error:
            return error.code, json.loads(error.read())

    def test_array_returns_400(self):
        status, payload = self.post(b"[]")
        self.assertEqual(status, 400)
        self.assertEqual(
            payload["error"],
            "Request body must be a JSON object",
        )

    def test_null_returns_400(self):
        status, _ = self.post(b"null")
        self.assertEqual(status, 400)

    def test_string_returns_400(self):
        status, _ = self.post(b'"test"')
        self.assertEqual(status, 400)

    def test_number_returns_400(self):
        status, _ = self.post(b"123")
        self.assertEqual(status, 400)

    def test_empty_object_reaches_workflow(self):
        status, payload = self.post(b"{}")
        # {} passes JSON object validation. The unknown TEST approval
        # is then rejected by workflow-level validation.
        self.assertEqual(status, 400)
        self.assertIn("error", payload)
        self.assertNotEqual(
            payload["error"],
            "Request body must be a JSON object",
        )

    def test_malformed_json_returns_400(self):
        status, payload = self.post(b"{")
        self.assertEqual(status, 400)
        self.assertEqual(payload["error"], "Invalid JSON")

    def test_valid_proposal_returns_201(self):
        url = f"http://127.0.0.1:{self.port}/api/proposals"
        body = {
            "summary": "HTTP test",
            "target": "mock-change-system",
            "operation": "update",
            "parameters": {"id": "HTTP-1"},
        }
        request = Request(
            url,
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request) as response:
            self.assertEqual(response.status, 201)

    def test_valid_approval_decision_returns_200(self):
        action = {
            "summary": "HTTP test",
            "target": "mock-change-system",
            "operation": "update",
            "parameters": {"id": "HTTP-2"},
        }
        approval = server_module.STORE.create(action)
        request = Request(
            f"http://127.0.0.1:{self.port}"
            f"/api/approvals/{approval.approval_id}/decision",
            data=b'{"decision":"APPROVE"}',
            headers={
                "Content-Type": "application/json",
                "X-Demo-Reviewer": "test-reviewer",
                "X-Demo-Role": "change-approver",
            },
            method="POST",
        )
        with urlopen(request) as response:
            self.assertEqual(response.status, 200)


if __name__ == "__main__":
    unittest.main()
