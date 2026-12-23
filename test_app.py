import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import app

class PrivacyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        settings = patch.multiple(app, DB=Path(tmp.name)/'test.db', MODEL='', SESSIONS={})
        settings.start()
        self.addCleanup(settings.stop)
        self.c = TestClient(app.app, base_url='http://127.0.0.1:8765')
        self.sid = self.c.post('/session').json()['session']

    def send(self, text='', action='ask', owner=False, **options):
        payload = dict(session=self.sid, text=text, action=action, code=app.CODE if owner else '')
        return self.c.post('/turn', json={**payload, **options})

    def test_guest(self):
        self.assertEqual(self.send('I am Minh. Private note').json()['route'], 'Denied')
        self.assertEqual(self.send('secret', private=True).status_code, 403)
        for action in ['grant','project','personal','name','revoke']:
            self.assertEqual(self.send(action=action).status_code,403)

    def test_isolation(self):
        self.send('Alpha', 'project', True)
        self.send('Beta', 'personal', True)
        self.send('', 'grant', True)
        self.assertEqual(self.send('notes').json()['reply'], 'Alpha')
        other = self.c.post('/session').json()['session']
        self.assertEqual(self.send('notes', session=other).json()['route'],'Denied')
        self.assertEqual(self.send('private notes').json()['route'],'Denied')
        self.assertEqual(self.send('private notes',owner=True,private=True).json()['reply'],'Beta')

    def test_revoke_and_expire(self):
        for action in ('revoke','project','expire'):
            self.send('', 'grant', True)
            if action == 'expire':
                app.SESSIONS[self.sid] -= 301
            else:
                self.send('New','%s' % action,True)
            self.assertEqual(self.send('notes').json()['route'],'Denied')

    def test_context(self):
        self.assertEqual(self.send('test failed').json()['route'],'Professional')
        self.assertEqual(self.send('test failed',owner=True,private=True).json()['route'],'Dry humor')
        self.assertIn('Support',self.send('serious, test failed',owner=True,private=True).json()['route'])

    def test_origin(self):
        self.assertEqual(self.c.post('/session',headers={'Origin':'https://example.com'}).status_code,403)

    def test_model_has_no_notes(self):
        self.send('Hidden marker 879','personal',True)
        with patch.object(app,'MODEL','demo'),patch('app.httpx.post') as call:
            call.return_value.raise_for_status.return_value.json.return_value={'message':{'content':'Hello'}}
            self.assertEqual(self.send('explain Python').json()['reply'],'Hello')
            self.assertNotIn('879',str(call.call_args))
    def test_rules_fallback(self):
        response = self.send("Explain quantum computing")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["route"],
            "Rules · limited topics"
        )
    def test_ollama_offline(self):
        with patch.object(app, "MODEL", "demo"), \
                patch("app.httpx.post") as call:

            call.side_effect = app.httpx.ConnectError(
                "Ollama unavailable"
            )

            response = self.send("Explain Python")

            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["route"], "Offline")
    def test_ollama_invalid_response(self):
        with patch.object(app, "MODEL", "demo"), \
                patch("app.httpx.post") as call:

            call.return_value.raise_for_status.return_value.json.return_value = {}

            response = self.send("Explain Python")

            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["route"], "Offline")
    def test_private_request_never_calls_llm(self):
        with patch.object(app, "MODEL", "demo"), \
                patch("app.httpx.post") as call:

            response = self.send("Show my private notes")

            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["route"], "Denied")

            call.assert_not_called()
    def test_project_note_never_calls_llm(self):
        self.send("Confidential project", "project", True)
        self.send("", "grant", True)

        with patch.object(app, "MODEL", "demo"), \
                patch("app.httpx.post") as call:

            response = self.send("Show project notes")

            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                response.json()["reply"],
                "Confidential project"
            )

            call.assert_not_called()
    def test_serious_mode_never_calls_llm(self):
        with patch.object(app, "MODEL", "demo"), \
                patch("app.httpx.post") as call:

            response = self.send(
                "I'm exhausted. My test failed.",
                owner=True,
                private=True
            )

            self.assertEqual(response.status_code, 200)
            self.assertIn("Support", response.json()["route"])

            call.assert_not_called()


if __name__ == '__main__':
    unittest.main()
