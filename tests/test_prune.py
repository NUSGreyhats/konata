# ruff: noqa: PT009 - unittest suite without pytest dependencies
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase

from click.testing import CliRunner

from kona.__main__ import main


class PruneTest(TestCase):
    def setUp(self) -> None:
        self.requests: list[str] = []
        requests = self.requests

        class Scoreboard(BaseHTTPRequestHandler):
            def handle_request(self) -> None:
                self.rfile.read(int(self.headers.get('Content-Length', 0)))
                requests.append(f'{self.command} {self.path}')
                data = {
                    '/api/v1/auth/login': {'authToken': 'test'},
                    '/api/v2/admin/challs': [
                        {'id': 'keep', 'name': 'Keep', 'category': 'misc'},
                        {'id': 'old', 'name': 'Old', 'category': 'rev', 'hidden': True},
                    ],
                }
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({'data': data.get(self.path)}).encode())

            do_GET = do_POST = do_PUT = do_DELETE = handle_request  # noqa: N815

        server = HTTPServer(('127.0.0.1', 0), Scoreboard)
        thread = Thread(target=server.serve_forever, kwargs={'poll_interval': 0.01})
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.url = f'http://127.0.0.1:{server.server_port}'
        (self.root / 'kona.yaml').write_text(f'rctf: {{base_url: {self.url}, team_token: {{value: test}}}}')
        (self.root / 'keep').mkdir()
        (self.root / 'keep/kona.yaml').write_text(
            'challenges: [{override_id: keep, name: Keep, category: misc, author: me, flags: {rctf: test}}]'
        )

    def test_prune(self) -> None:
        runner = CliRunner()
        args = ['sync', '-d', str(self.root)]
        for options, answer in [([], 'y'), (['--prune'], 'n'), (['--prune'], 'y')]:
            result = runner.invoke(main, [*args, *options], input=answer + '\n')
            self.assertEqual(result.exit_code, 0, result.output)
            if options:
                self.assertIn(self.url, result.output)
                self.assertIn('old: rev/Old', result.output)
            else:
                self.assertNotIn('Permanently delete', result.output)
            if not options or answer == 'n':
                self.assertFalse(any(r.startswith('DELETE') for r in self.requests))
        self.assertEqual([r for r in self.requests if r.startswith('DELETE')], ['DELETE /api/v1/admin/challs/old'])

    def test_reject_partial_sync(self) -> None:
        args = ['sync', '-d', str(self.root), '--prune']
        for selector in [['keep'], ['--only', 'keep'], ['--challenge-path', 'keep']]:
            result = CliRunner().invoke(main, [*args, *selector], input='y\n')
            self.assertEqual(result.exit_code, 2, result.output)
        self.assertEqual(self.requests, [])

    def test_empty_directory_prevents_deletion(self) -> None:
        (self.root / 'keep/kona.yaml').unlink()
        result = CliRunner().invoke(main, ['sync', '-d', str(self.root), '--prune'], input='y\n')
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn('empty', result.output)
        self.assertFalse(any(r.startswith('DELETE') for r in self.requests))

    def test_skipped_challenge_prevents_deletion(self) -> None:
        (self.root / 'skip').mkdir()
        (self.root / 'skip/kona.yaml').write_text(
            'discovery: {skip: true}\nchallenges: [{name: Old, category: rev, author: me}]'
        )
        result = CliRunner().invoke(main, ['sync', '-d', str(self.root), '--prune'], input='y\n')
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn('incomplete sync', result.output)
        self.assertFalse(any(r.startswith('DELETE') for r in self.requests))
