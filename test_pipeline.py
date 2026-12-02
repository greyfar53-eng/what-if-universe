import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch, Mock
import main


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.script = json.loads(Path('fixture.json').read_text())

    def test_model_response_formats(self):
        variants = [self.script, json.dumps(self.script), {'response': self.script},
                    {'response': json.dumps(self.script)},
                    {'choices': [{'message': {'content': json.dumps(self.script)}}]}]
        for value in variants:
            self.assertEqual(main.parse_script_response(value), self.script)

    def test_duplicate_title_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Repeated'):
            main.validate_script(self.script, [self.script['title'].upper()])

    def test_caption_injection_and_long_lines_rejected(self):
        for text in ['{\\pos(1,1)} This is an unsafe caption to display in video.', 'word ' * 20]:
            data = copy.deepcopy(self.script)
            data['scenes'][0]['lines'][0] = text
            with self.assertRaises(ValueError):
                main.validate_script(data)

    def test_valid_fixture_and_time_boundary(self):
        main.validate_script(self.script)
        self.assertEqual(main.stamp(60), '00:01:00,000')

    @patch.dict('os.environ', {'GITHUB_REPOSITORY': 'x/y', 'GITHUB_TOKEN': 'fake'})
    @patch('main.requests.get')
    @patch('main.requests.put')
    def test_failed_ledger_write_blocks_progress(self, put, get):
        get.return_value = Mock(status_code=404)
        put.return_value = Mock(ok=False, status_code=403)
        ledger = main.Ledger()
        ledger.data['2026-12-02'] = {'status': 'upload_pending'}
        with self.assertRaisesRegex(RuntimeError, 'persist'):
            ledger.save()

    @patch('main.upload')
    @patch('main.Ledger')
    @patch('sys.argv', ['main.py', '--mode', 'publish'])
    def test_pending_upload_is_never_retried_automatically(self, ledger, upload):
        day = main.dt.datetime.now(main.ZoneInfo('Asia/Singapore')).date().isoformat()
        ledger.return_value.data = {day: {'status': 'upload_pending'}}
        with self.assertRaisesRegex(RuntimeError, 'Unresolved'):
            main.main()
        upload.assert_not_called()


if __name__ == '__main__':
    unittest.main()
