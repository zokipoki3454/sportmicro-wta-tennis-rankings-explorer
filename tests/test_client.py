import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from io import BytesIO

from client import SportmicroAPIError, SportmicroClient


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.body


class TestSportmicroClient(unittest.TestCase):
    @patch("client.urlopen")
    def test_get_rankings_success_builds_documented_query(self, mock_urlopen):
        expected = [{"rank": 1, "name": "Example player"}]
        mock_urlopen.return_value = FakeResponse(json.dumps(expected).encode())
        client = SportmicroClient(api_key="test-key")

        result = client.get_rankings()

        self.assertEqual(result, expected)
        request = mock_urlopen.call_args.args[0]
        self.assertIn("type=eq.wta", request.full_url)
        self.assertIn("class=eq.official", request.full_url)
        self.assertIn("lang=en", request.full_url)
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        mock_urlopen.assert_called_once()

    @patch("client.urlopen")
    def test_http_failure_is_reported_without_external_request(self, mock_urlopen):
        mock_urlopen.side_effect = HTTPError(
            "https://tennis.sportmicro.com/rankings", 429, "limited", {}, BytesIO(b"quota exhausted")
        )
        client = SportmicroClient(api_key="test-key")

        with self.assertRaisesRegex(SportmicroAPIError, "HTTP 429.*quota exhausted"):
            client.get_rankings()

    @patch("client.urlopen")
    def test_missing_key_fails_before_transport(self, mock_urlopen):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(SportmicroAPIError, "SPORTMICRO_API_KEY"):
                SportmicroClient().get_rankings()
        mock_urlopen.assert_not_called()

    @patch("client.urlopen")
    def test_unexpected_response_shape_is_rejected(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse(b'{"records": []}')
        with self.assertRaisesRegex(SportmicroAPIError, "expected an array"):
            SportmicroClient(api_key="test-key").get_rankings()


if __name__ == "__main__":
    unittest.main()
