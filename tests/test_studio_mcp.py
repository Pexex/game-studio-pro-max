import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from tools.studio_mcp import Hub, serve, MAX_LINE
from tools.studio_tasks import create, transition, read, task_path
from tools.studio_checkpoint import save


class MCPTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.vault = Path(temp.name) / 'vault'
        self.vault.mkdir()
        self.root = Path(temp.name) / 'studio'
        self.root.mkdir()
        self.project = 'demo'
        role = 'core/agents/gameplay-programmer.md'
        skill = '.agents/skills/game-feel/SKILL.md'
        for path, text in [('AGENTS.md', 'Approval required'), (role, 'Role'),
                           (skill, '---\nname: game-feel\ndescription: Responsiveness\n---\nSkill body')]:
            p = self.root / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding='utf-8')
        self.plan = {'task': 'Prototype', 'acceptance': 'Tests', 'owner': 'gameplay-programmer',
                     'reviewer': None, 'status': 'proposed', 'cost_policy': 'free-only',
                     'approval_required': True, 'context_paths': [role, skill]}
        self.task = create(self.vault, self.project, self.plan)['id']
        self.hub = Hub(self.vault, self.project, self.root)
        self.note('state.md', 'Ball physics evidence')

    def note(self, name, text):
        p = self.hub.project_root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8')

    def rpc(self, method, params=None, rid=1):
        msg = {'jsonrpc': '2.0', 'method': method, 'params': params or {}}
        if rid is not None:
            msg['id'] = rid
        return self.hub.dispatch(msg)

    def init(self):
        result = self.rpc('initialize', {'protocolVersion': '2025-11-25', 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '1'}})
        self.assertEqual(result['result']['protocolVersion'], '2025-11-25')
        self.assertIsNone(self.rpc('notifications/initialized', rid=None))

    def call(self, name, args=None):
        result = self.rpc('tools/call', {'name': name, 'arguments': args or {}})['result']
        self.assertFalse(result['isError'], result)
        return json.loads(result['content'][0]['text'])

    def test_handshake_and_read_only_tools(self):
        self.assertIn('error', self.rpc('tools/list'))
        self.init()
        tools = self.rpc('tools/list')['result']['tools']
        self.assertEqual(len(tools), 16)
        self.assertTrue(all(t['annotations']['readOnlyHint'] for t in tools))
        self.assertIn('error', self.rpc('tools/call', {'name': 'approve'}))

    def test_queue_and_current_task(self):
        self.init()
        self.assertEqual(self.call('studio_queue')['total'], 1)
        self.assertEqual(self.call('studio_queue', {'ready': True})['total'], 0)
        self.assertEqual(self.call('studio_task', {'task_id': self.task})['status'], 'proposed')
        transition(self.vault, self.project, self.task, 'approve', 'executive-producer', 'Approved')
        self.assertEqual(self.call('studio_queue', {'ready': True})['total'], 1)

    def test_catalog_and_pack(self):
        self.init()
        self.assertEqual(self.call('studio_catalog')['items'][0]['name'], 'game-feel')
        p = self.call('studio_context', {'task_id': self.task, 'required_notes': ['state.md']})
        self.assertIn('Ball physics evidence', p['context'])
        self.assertIn('Approval required', p['context'])
        self.assertEqual(p['authorization'], 'none')

    def test_scope_search_and_path_rejection(self):
        self.init()
        self.note('.hidden/secret.md', 'physics secret')
        self.note('Checkpoints/secret.md', 'physics secret')
        other = self.vault / '03-Projects/other'
        other.mkdir()
        (other / 'secret.md').write_text('physics secret', encoding='utf-8')
        self.assertEqual([r['path'] for r in self.call('studio_search', {'query': 'physics'})['results']], ['state.md'])
        for name in ('../other/secret.md', '.hidden/secret.md', 'Checkpoints/secret.md'):
            r = self.rpc('tools/call', {'name': 'studio_context', 'arguments': {'task_id': self.task, 'required_notes': [name]}})['result']
            self.assertTrue(r['isError'])
            self.assertNotIn('secret', r['content'][0]['text'])

    def test_symlink_and_invalid_args(self):
        self.init()
        try:
            (self.hub.project_root / 'alias.md').symlink_to(self.root / 'AGENTS.md')
        except OSError:
            self.skipTest('Symlinks unavailable')
        self.assertEqual(self.call('studio_search', {'query': 'approval'})['results'], [])
        for args in ({'limit': True}, {'vault': '/tmp'}, {'limit': 31}):
            self.assertTrue(self.rpc('tools/call', {'name': 'studio_queue', 'arguments': args})['result']['isError'])

    def test_checkpoint_is_read_only_and_live(self):
        notes = {'summary': 'Not started', 'next_step': 'Request approval', 'decisions': [], 'files': [], 'tests': [], 'blockers': [], 'context_refs': []}
        cp = save(self.vault, self.project, self.task, notes)['id']
        self.init()
        args = {'task_id': self.task, 'checkpoint_id': cp}
        self.assertFalse(self.call('studio_resume', args)['stale'])
        transition(self.vault, self.project, self.task, 'approve', 'executive-producer', 'Approved')
        before = read(task_path(self.vault, self.project, self.task))
        self.assertTrue(self.call('studio_resume', args)['stale'])
        self.assertEqual(read(task_path(self.vault, self.project, self.task)), before)

    def test_wire_errors_and_limit(self):
        output = io.BytesIO()
        serve(self.hub, io.BytesIO(b'bad\n{"jsonrpc":"2.0","id":2,"method":"ping"}\n'), output)
        messages = [json.loads(s) for s in output.getvalue().splitlines()]
        self.assertEqual(messages[0]['error']['code'], -32700)
        self.assertEqual(messages[1]['result'], {})
        output = io.BytesIO()
        serve(self.hub, io.BytesIO(b'x'*(MAX_LINE+1)+b'\n'), output)
        self.assertEqual(output.getvalue(), b'')

    def test_stdio_subprocess(self):
        script = Path(__file__).resolve().parents[1] / 'tools/studio_mcp.py'
        messages = [
            {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-11-25', 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '1'}}},
            {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
            {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'},
            {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'studio_queue'}}]
        p = subprocess.run([sys.executable, str(script), '--vault', str(self.vault), '--project', self.project],
                           input=''.join(json.dumps(m)+'\n' for m in messages), text=True, capture_output=True, timeout=10, cwd=self.vault)
        self.assertEqual(p.returncode, 0, p.stderr)
        replies = [json.loads(s) for s in p.stdout.splitlines()]
        self.assertEqual([r['id'] for r in replies], [1, 2, 3])
        self.assertEqual(json.loads(replies[-1]['result']['content'][0]['text'])['total'], 1)
