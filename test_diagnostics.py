import unittest
from unittest.mock import patch, Mock
import requests

from diagnostics import diagnose_rpc


RPC_URL = "https://eth.api.pocket.network"


def mock_response(status, data=None, invalid_json=False):

    response = Mock()

    response.status_code = status
    response.ok = 200 <= status < 400

    if invalid_json:
        response.json.side_effect = ValueError(
            "Invalid JSON"
        )
    else:
        response.json.return_value = data

    return response


class DiagnosticTests(unittest.TestCase):

    @patch("diagnostics.requests.post")
    def test_connection_failure(self, mock_post):

        mock_post.side_effect = requests.exceptions.ConnectionError()

        result = diagnose_rpc(RPC_URL)

        self.assertFalse(result["success"])
        print("PASS: Connection failure detected.")

    @patch("diagnostics.requests.post")
    def test_timeout(self, mock_post):

        mock_post.side_effect = requests.exceptions.Timeout()

        result = diagnose_rpc(RPC_URL)

        self.assertFalse(result["success"])
        self.assertIn("timed out", result["error"])

        print("PASS: Timeout detected.")

    @patch("diagnostics.requests.post")
    def test_http_500(self, mock_post):

        mock_post.return_value = mock_response(
            500,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "result": "0x123"
            }
        )

        result = diagnose_rpc(RPC_URL)

        self.assertFalse(result["success"])
        self.assertEqual(result["http_status"], 500)
        self.assertIn("HTTP error", result["error"])
        self.assertNotIn("block_number", result)

        print("PASS: HTTP 500 detected.")

    @patch("diagnostics.requests.post")
    def test_invalid_json(self, mock_post):

        mock_post.return_value = mock_response(
            200,
            invalid_json=True
        )

        result = diagnose_rpc(RPC_URL)

        self.assertFalse(result["success"])
        self.assertFalse(result["json_valid"])

        print("PASS: Invalid JSON detected.")

    @patch("diagnostics.requests.post")
    def test_json_rpc_error(self, mock_post):

        mock_post.return_value = mock_response(
            200,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "error": {
                    "code": -32601,
                    "message": "Method not found"
                }
            }
        )

        result = diagnose_rpc(RPC_URL)

        self.assertFalse(result["success"])
        self.assertIn("rpc_error", result)

        print("PASS: JSON-RPC error detected.")

    @patch("diagnostics.requests.post")
    def test_mismatched_response_id(self, mock_post):

        mock_post.return_value = mock_response(
            200,
            {
                "jsonrpc": "2.0",
                "id": 2,
                "result": "0x123"
            }
        )

        result = diagnose_rpc(RPC_URL)

        self.assertFalse(result["success"])
        self.assertFalse(result["json_rpc_valid"])

        print("PASS: Mismatched response ID detected.")

    @patch("diagnostics.requests.post")
    def test_result_and_error_together(self, mock_post):

        mock_post.return_value = mock_response(
            200,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "result": "0x123",
                "error": {
                    "code": -32601,
                    "message": "Method not found"
                }
            }
        )

        result = diagnose_rpc(RPC_URL)

        self.assertFalse(result["success"])
        self.assertFalse(result["json_rpc_valid"])

        print("PASS: Conflicting result and error detected.")

    @patch("diagnostics.requests.post")
    def test_invalid_error_object(self, mock_post):

        mock_post.return_value = mock_response(
            200,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "error": {
                    "message": "Method not found"
                }
            }
        )

        result = diagnose_rpc(RPC_URL)

        self.assertFalse(result["success"])
        self.assertFalse(result["json_rpc_valid"])

        print("PASS: Invalid error object detected.")

if __name__ == "__main__":
    unittest.main(verbosity=2)