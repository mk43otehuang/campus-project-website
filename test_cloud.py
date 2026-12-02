import os
import unittest
from unittest.mock import Mock, patch

import requests
import app


class CloudTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()

    def test_missing_render_config_is_503(self):
        with patch.dict(os.environ, {"RENDER": "true", "NOTION_TOKEN": "", "NOTION_DATA_SOURCE_ID": ""}, clear=True):
            self.assertEqual(self.client.get('/').status_code, 503)
            self.assertEqual(self.client.get('/health').status_code, 200)

    def test_query_and_page_render(self):
        record = {"id": "demo", "properties": {
            "Name": {"title": [{"plain_text": "Example"}]},
            "Summary": {"rich_text": [{"plain_text": "Summary"}]},
            "Category": {"select": {"name": "AI"}},
            "ImageURL": {"url": "https://example.com/pic.png"},
            "Link": {"url": None},
        }}
        response = Mock()
        response.json.return_value = {"results": [record], "has_more": False}
        with patch.dict(os.environ, {"NOTION_TOKEN": "test-token", "NOTION_DATA_SOURCE_ID": "test-id"}, clear=True), patch('app.requests.post', return_value=response) as post:
            page = self.client.get('/?q=Example&category=AI')
            self.assertEqual(page.status_code, 200)
            self.assertIn(b'https://example.com/pic.png', page.data)
            self.assertEqual(self.client.get('/project/demo').status_code, 200)
            self.assertEqual(post.call_args.kwargs['headers']['Notion-Version'], '2025-09-03')
            self.assertEqual(post.call_args.kwargs['json']['filter']['select']['equals'], 'Published')

    def test_failures_do_not_fall_back(self):
        response = Mock()
        response.status_code = 401
        errors = [requests.HTTPError(response=response), requests.Timeout(), KeyError('properties'), ValueError('invalid')]
        with patch.dict(os.environ, {"NOTION_TOKEN": "test-token", "NOTION_DATA_SOURCE_ID": "test-id"}, clear=True):
            for error in errors:
                with self.subTest(error=type(error).__name__), patch('app.requests.post', side_effect=error):
                    with self.assertLogs(app.app.logger, level='ERROR') as logs:
                        result = self.client.get('/')
                    self.assertEqual(result.status_code, 503)
                    self.assertNotIn('test-token', ' '.join(logs.output))
                    if isinstance(error, requests.HTTPError):
                        self.assertIn('401', ' '.join(logs.output))


if __name__ == '__main__':
    unittest.main()
