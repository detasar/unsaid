"""Offline contextual routing contracts, including real stdio and installed consumers."""

from __future__ import annotations

import json
from io import StringIO
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from urllib.parse import unquote, urlsplit

from scripts.build_dist import build_all
from unsaid.ledger import Ledger
from unsaid.mcp_server import TOOLS, call_tool, handle_request, serve
from unsaid.models import Settings
from unsaid.preferences import ProfileStore, default_profile

ROOT = Path(__file__).resolve().parents[1]


def observation(key: str = "audience", kind: str = "preference", impact: str = "medium",
                source: str = "user") -> dict:
    """Build a complete candidate without any inferred authority or rationale."""
    return {"key": key, "kind": kind, "impact": impact, "solvable_by": source,
            "question": "Will this support a live decision or be read independently?",
            "dependent_action": "Choose the report structure"}


def comparison(items: object) -> dict:
    """Supply just the outcome of the host comparison."""
    return dict(basis='open' if items else 'shared')


class RouteTests(unittest.TestCase):
    """Keep observations, source checks, human choices and authority distinct."""

    def setUp(self) -> None:
        """Use a fresh private ledger for each behavior check."""
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.path = Path(self.temporary.name).resolve() / 'state.sqlite3'
        self.now = 1000.0
        self.ledger = Ledger(self.path, clock=lambda: self.now)
        self.addCleanup(self.ledger.close)

    def route(self, items: list, **kwargs: object) -> dict:
        """Call the actual MCP tool dispatcher with required scope."""
        args = dict(stage='intake', job='report-v1', **comparison(items), observations=items)
        args.update(kwargs)
        return call_tool(self.ledger, 'unsaid_route', args)

    def test_basis_and_scope_validation(self) -> None:
        """The verdict is required and cannot close an unresolved preference."""
        for basis in ('given', 'delegated', 'shared'):
            closed = self.route([], basis=basis)
            self.assertEqual(closed['basis'], basis)
            self.assertIsNone(closed['next'])
            for kind, action in (('fact', 'ask_focused'), ('permission', 'gate_action')):
                routed = self.route([observation(kind=kind, impact='low')], basis=basis)
                self.assertEqual(routed['next']['action'], action)
            with self.assertRaises(ValueError):
                self.route([observation()], basis=basis)
        for basis in ('', 'closed', 'OPEN', None, False, 1, [], {}):
            with self.subTest(basis=basis), self.assertRaises(ValueError):
                self.route([observation()], basis=basis)
        with self.assertRaises(ValueError):
            self.route([], basis='open')
        valid = dict(stage='intake', job='j', basis='shared', observations=[])
        for field in valid:
            with self.subTest(field=field), self.assertRaises(ValueError):
                call_tool(self.ledger, 'unsaid_route', {k: v for k, v in valid.items() if k != field})
        before = self.path.read_bytes()
        routed = self.route([observation()])
        self.assertEqual(routed['decisions'][0]['impact'], 'medium')
        self.assertEqual(routed['basis'], 'open')
        self.assertEqual(self.path.read_bytes(), before)
        self.ledger.enqueue_question('report-v1', 'pending', 1, 'Pending?',
                                     dependent_action='Keep held', is_gate=True)
        closed = self.route([], basis='shared')
        self.assertIsNone(closed['next'])
        self.assertEqual(closed['holds'][0]['dependent_action'], 'Keep held')
        self.assertEqual(closed['holds'][0]['action'], 'gate_action')

    def test_saved_threshold_measures_scope_of_deliverable_change(self) -> None:
        """The same decision switches from sample to held rework under saved policy."""
        profile = default_profile()
        profile['stages']['intake']['sensitivity'] = 'medium'
        with ProfileStore(self.path) as store:
            store.save(profile, None)
        for impact, action in (('low', 'reversible_sample'), ('medium', 'ask_focused'),
                               ('high', 'ask_focused')):
            routed = self.route([observation('structure', impact=impact)])
            self.assertEqual(routed['decisions'][0]['action'], action)
            self.assertEqual(routed['decisions'][0]['impact'], impact)

    def test_packaged_readme_examples_in_both_modes(self) -> None:
        """Shipping argument examples execute without edits except the native job omission."""
        examples = re.findall(r'```json\n(.*?)\n```', (ROOT / 'README.md').read_text(), re.DOTALL)
        count = 0
        for block in examples:
            args = json.loads(block)
            if 'observations' not in args:
                continue
            for bound in (None, 'documentation-task'):
                actual = dict(args)
                if bound is None:
                    actual.setdefault('job', 'documentation-task')
                else:
                    actual.pop('job', None)
                request = dict(jsonrpc='2.0', id=1, method='tools/call',
                               params=dict(name='unsaid_route', arguments=actual))
                response = handle_request(self.ledger, request, route_job=bound)['result']
                self.assertFalse(response['isError'], response)
                self.assertEqual(response['structuredContent']['basis'], args['basis'])
            count += 1
        self.assertGreaterEqual(count, 8)

    def test_primary_contract_and_single_question(self) -> None:
        """All observations retain order and scope; only next contains a question."""
        items = [observation('use'), observation('layout'), observation('send', 'permission', 'low')]
        result = self.route(items)
        self.assertEqual(result['next']['key'], 'use')
        self.assertEqual(result['next']['question'], items[0]['question'])
        self.assertEqual([d['key'] for d in result['decisions']], ['use', 'layout', 'send'])
        self.assertTrue(all('question' not in d for d in result['decisions'] + result['holds']))
        self.assertEqual(result['decisions'][2]['action'], 'gate_action')
        self.assertEqual(len(result['holds']), 3)
        self.assertFalse(result['authority_granted'])
        self.assertEqual(result['independent_work'], 'proceed')
        self.assertEqual(self.ledger.list_pending('report-v1'), [])
        tool = next(t for t in TOOLS if t['name'] == 'unsaid_route')
        self.assertTrue(tool['annotations']['readOnlyHint'])
        self.assertEqual(list(tool['inputSchema']['properties']),
                         ['stage', 'job', 'basis', 'observations'])
        self.assertEqual(set(tool['inputSchema']['required']), {'stage', 'job', 'basis', 'observations'})

    def test_strict_batches_are_errors_not_clear(self) -> None:
        """Wrong shapes, types, enums, IDs and bounds fail the entire batch."""
        good = observation()
        bad_items = [None, False, 0, '', {}, (), [good] * 4, [good, good], [None], [[]]]
        for name in good:
            missing = dict(good)
            del missing[name]
            bad_items.append([missing])
            for value in (None, False, 1, [], {}, '', '   '):
                bad_items.append([dict(good, **{name: value})])
        for name, value in [('kind', 'taste'), ('impact', 'critical'), ('solvable_by', 'delegated'),
                            ('key', ' bad'), ('key', 'x\n'), ('key', '../'), ('key', 'x' * 129),
                            ('question', 'x' * 321), ('dependent_action', 'x' * 201),
                            ('rationale', 'unneeded'), ('ownership', 'agent'), ('suppress', True)]:
            bad_items.append([dict(good, **{name: value})])
        for items in bad_items:
            with self.subTest(items=items), self.assertRaises(ValueError):
                self.route(items)
        for args in ({'stage': 'intake', 'job': 'j'},
                     {'job': 'j', 'observations': []},
                     {'stage': 'intake', 'observations': []}):
            with self.assertRaises(ValueError):
                call_tool(self.ledger, 'unsaid_route', args)
        for stage in (None, [], {}, False, 'final'):
            with self.assertRaises(ValueError):
                self.route([], stage=stage)
        for job in (None, [], {}, False, '', ' j', 'j\n', 'x' * 129):
            with self.assertRaises(ValueError):
                self.route([], job=job)
        with self.assertRaises(ValueError):
            self.route([], prompt='Do something')
        self.assertIsNone(self.route([])['next'])
        self.assertEqual(self.route([])['decisions'], [])
        boundary = dict(good, key='x' * 128, question='x' * 320, dependent_action='x' * 200)
        self.assertEqual(self.route([boundary])['next']['key'], boundary['key'])

    def test_person_owned_fact_always_asks(self) -> None:
        """A required personal fact survives minimum interruption settings and delegation."""
        self.ledger.save_settings(Settings(sensitivity='high', ownership={k: 'agent' for k in ('low', 'medium', 'high')}))
        result = self.route([observation('name', 'fact', 'low')])
        self.assertEqual(result['next']['action'], 'ask_focused')

    def test_sensitivity_and_ownership(self) -> None:
        """Open preferences follow the exact selected phase threshold or user ownership."""
        for sensitivity, asked in [('low', [True, True, True]), ('medium', [False, True, True]),
                                   ('high', [False, False, True])]:
            self.ledger.save_settings(Settings(sensitivity=sensitivity,
                ownership={k: 'agent' for k in ('low', 'medium', 'high')}))
            for source in ('local', 'research', 'user'):
                for impact, asks in zip(('low', 'medium', 'high'), asked):
                    with self.subTest(sensitivity=sensitivity, source=source, impact=impact):
                        result = self.route([observation(impact=impact, source=source)])
                        self.assertEqual(result['next'] is not None, asks)
                        self.assertEqual(result['decisions'][0]['action'],
                                         'ask_focused' if asks else 'reversible_sample')
                        for kind, action in (('fact', 'ask_focused'), ('permission', 'gate_action')):
                            result = self.route([observation(kind=kind, impact=impact, source=source)])
                            self.assertEqual(result['next']['action'], action)
                            self.assertEqual(result['holds'][0]['action'], action)
                            self.assertFalse(result['authority_granted'])
        self.ledger.save_settings(Settings(sensitivity='high', ownership={k: 'user' for k in ('low', 'medium', 'high')}))
        for source in ('local', 'research', 'user'):
            self.assertIsNotNone(self.route([observation(impact='low', source=source)])['next'])

    def test_permission_always_holds_and_does_not_displace_choice(self) -> None:
        """Permission is independent of source, strategy, sensitivity or impact ownership."""
        for sensitivity in ('low', 'medium', 'high'):
            self.ledger.save_settings(Settings(sensitivity=sensitivity, strategy='research',
                ownership={k: 'agent' for k in ('low', 'medium', 'high')}))
            for source in ('context', 'local', 'research', 'user'):
                result = self.route([observation(kind='permission', impact='low', source=source)])
                self.assertEqual(result['next']['action'], 'gate_action')
                self.assertFalse(result['authority_granted'])
            result = self.route([observation('use', impact='high'), observation('send', 'permission', 'low', 'context')])
            self.assertEqual(result['next']['key'], 'use')
            self.assertEqual(result['holds'][1]['action'], 'gate_action')

    def test_source_check_is_not_resolution_and_blocks_downstream(self) -> None:
        """Earlier evidence checks cannot be skipped for a tempting downstream question."""
        self.ledger.save_settings(Settings(strategy='detailed'))
        items = [observation('reference', source='local'), observation('format'),
                 observation('publish', 'permission', source='context')]
        result = self.route(items)
        self.assertIsNone(result['next'])
        self.assertEqual(result['decisions'][0]['action'], 'check_evidence')
        self.assertEqual(result['decisions'][0]['source'], 'local')
        self.assertEqual(len(result['holds']), 3)
        # Only the host's verified context update removes a resolved observation.
        self.assertEqual(self.route(items[1:])['next']['key'], 'format')
        self.assertEqual(self.route([items[2], items[0]])['next']['key'], 'publish')

    def test_existing_reference_unknown_audience_and_known_format(self) -> None:
        """Current references are checked; settled format cannot hide an unresolved use."""
        result = self.route([observation('reference', source='context'), observation('audience')])
        self.assertEqual(result['decisions'][0]['action'], 'check_evidence')
        self.assertIsNone(result['next'])
        # The host has read the reference and keeps only the unresolved use.
        result = self.route([dict(observation(), question='Who will use the PDF, and for what decision?')])
        self.assertEqual(result['next']['key'], 'audience')
        self.assertEqual(len(result['decisions']), 1)

    def test_delegated_tiny_work_and_settled_choices(self) -> None:
        """Explicitly settled/delegated choices are omitted; cheap samples proceed."""
        result = self.route([])
        self.assertIsNone(result['next'])
        self.assertEqual(result['holds'], [])
        result = self.route([observation('spacing', impact='low', source='local'), observation('use')])
        self.assertEqual(result['decisions'][0]['action'], 'reversible_sample')
        self.assertEqual(result['next']['key'], 'use')
        self.assertIn('hold costly final choices', result['guidance'])
        # Merely leaving a consequential choice unspecified never delegates it.
        self.assertIsNotNone(self.route([observation('use', impact='high', source='local')])['next'])

    def test_sources_follow_authorized_strategy(self) -> None:
        """Policy determines evidence access, with no inference of personal taste."""
        for strategy, checks in [('practical', ['context']), ('detailed', ['context', 'local']),
                                  ('research', ['context', 'local', 'research'])]:
            self.ledger.save_settings(Settings(strategy=strategy))
            for source in ('context', 'local', 'research'):
                result = self.route([observation(source=source)])
                self.assertEqual(result['decisions'][0]['action'],
                                 'check_evidence' if source in checks else 'ask_focused')
                self.assertIn('research cannot infer private tastes', result['guidance'])

    def test_saved_phase_policy_and_preferred_channel(self) -> None:
        """All three stages use the existing saved human policy, not caller overrides."""
        profile = default_profile()
        profile['channel'] = 'telegram'
        profile['stages']['intake']['sensitivity'] = 'low'
        profile['stages']['execution']['sensitivity'] = 'high'
        profile['stages']['delivery']['strategy'] = 'detailed'
        with ProfileStore(self.path) as store:
            store.save(profile, None)
        item = observation(impact='low', source='local')
        self.assertIsNotNone(self.route([item])['next'])
        self.assertEqual(self.route([item], stage='execution')['decisions'][0]['action'], 'reversible_sample')
        result = self.route([item], stage='delivery')
        self.assertEqual(result['decisions'][0]['action'], 'check_evidence')
        self.assertEqual(result['effective']['preferred_channel'], 'telegram')
        self.assertIn('unless', result['effective']['delivery'])
        for field in ('sensitivity', 'strategy', 'ownership', 'channel'):
            with self.assertRaises(ValueError):
                self.route([item], **{field: 'low'})

    def test_saved_phase_thresholds_do_not_assign_ownership_from_source(self) -> None:
        """Saved stage policies apply the same preference thresholds to every unavailable source."""
        profile = default_profile()
        thresholds = [('intake', 'low', 3), ('execution', 'medium', 2), ('delivery', 'high', 1)]
        for stage, sensitivity, _ in thresholds:
            profile['stages'][stage]['sensitivity'] = sensitivity
            profile['stages'][stage]['ownership'] = {k: 'agent' for k in ('low', 'medium', 'high')}
        with ProfileStore(self.path) as store:
            store.save(profile, None)
        # Conflicting ledger settings must not override the saved stage policy.
        self.ledger.save_settings(Settings(sensitivity='low', strategy='research',
            ownership={k: 'user' for k in ('low', 'medium', 'high')}))
        for stage, sensitivity, count in thresholds:
            for source in ('local', 'research', 'user'):
                with self.subTest(stage=stage, source=source):
                    items = [observation(impact, impact=impact, source=source)
                             for impact in ('low', 'medium', 'high')]
                    result = self.route(items, stage=stage)
                    expected = ['reversible_sample'] * (3 - count) + ['ask_focused'] * count
                    self.assertEqual([d['action'] for d in result['decisions']], expected)
                    self.assertEqual(result['next']['key'], ('low', 'medium', 'high')[3 - count])
                    self.assertEqual(len(result['holds']), count)
                    self.assertEqual(result['effective']['settings']['sensitivity'], sensitivity)
                    self.assertTrue(result['effective']['profile_available'])
                    for kind, action in (('fact', 'ask_focused'), ('permission', 'gate_action')):
                        result = self.route([observation(kind=kind, impact='high', source=source)], stage=stage)
                        self.assertEqual(result['next']['action'], action)
                        self.assertEqual(result['holds'][0]['action'], action)
                        self.assertFalse(result['authority_granted'])

    def test_pending_and_current_scope_share_one_strict_hold(self) -> None:
        """A new observation cannot duplicate or downgrade the effective pending decision."""
        for gate, kind in ((True, "preference"), (False, "permission"), (True, "permission")):
            job = "scope-" + str(gate) + "-" + kind
            self.ledger.enqueue_question(job, "choice", 2, "Continue?", is_gate=gate,
                                         dependent_action="Queued work")
            result = self.route([observation("choice", kind=kind)], job=job)
            hold, = result["holds"]
            self.assertEqual((hold["revision"], hold["dependent_action"]), (2, "Queued work"))
            self.assertTrue(hold["is_gate"])
            self.assertEqual(hold["action"], "gate_action")
            self.assertEqual(result["decisions"][0]["action"], hold["action"])
            self.assertEqual(result["waiting"][0]["is_gate"], gate)
            self.assertEqual(self.ledger.peek_pending(job)[0]["is_gate"], gate)
            self.assertIsNone(result["next"])
            self.assertFalse(result["authority_granted"])

    def test_invalid_parameter_envelopes_preserve_correlation(self) -> None:
        """Reject malformed params by request ID, then handle a valid request in either mode."""
        for bound in (None, 'single'):
            requests = [dict(jsonrpc='2.0', id=i, method=method, params=value)
                        for i, (method, value) in enumerate([('initialize', []), ('tools/call', False),
                                                             ('tools/call', 'bad'), ('tools/list', None)])]
            requests.append(dict(jsonrpc='2.0', id=4, method='tools/list'))
            output = StringIO()
            serve(self.ledger, StringIO(''.join(json.dumps(r) + '\n' for r in requests)),
                  output, route_job=bound)
            frames = [json.loads(line) for line in output.getvalue().splitlines()]
            self.assertEqual([r['id'] for r in frames], list(range(5)))
            self.assertEqual([r['error']['code'] for r in frames[:-1]], [-32602] * 4)
            self.assertTrue(frames[-1]['result']['tools'])

    def test_pending_same_job_is_not_repeated_or_skipped(self) -> None:
        """One waiting question owns the slot, including an otherwise clear empty batch."""
        self.ledger.enqueue_question('report-v1', 'use', 1, 'Live or independent?',
                                     dependent_action='Choose structure')
        self.ledger.enqueue_question('other', 'private', 1, 'PRIVATE unrelated?',
                                     dependent_action='PRIVATE send', is_gate=True)
        for items in ([], [observation('use'), observation('format')], [observation('format')]):
            result = self.route(items)
            self.assertIsNone(result['next'])
            self.assertEqual([p['key'] for p in result['waiting']], ['use'])
            self.assertIn('Choose structure', [h['dependent_action'] for h in result['holds']])
            self.assertNotIn('PRIVATE', json.dumps(result))
            self.assertNotIn('Live or independent?', json.dumps(result))
        result = self.route([observation('use')])
        self.assertEqual(result['decisions'][0]['action'], 'wait_for_reply')
        self.assertIsNotNone(self.route([observation('format')], job='new-revision')['next'])

    def test_replies_do_not_grant_authority_across_scope_or_revision(self) -> None:
        """Historical answers cannot clear a fresh permission observation or revision."""
        self.ledger.enqueue_question('report-v1', 'send', 1, 'Send?', is_gate=True, dependent_action='Send report')
        self.ledger.answer_question('report-v1', 'send', 1, 'yes')
        item = observation('send', 'permission', 'low', 'context')
        self.assertEqual(self.route([item])['next']['action'], 'gate_action')
        self.assertEqual(self.route([item], job='report-v2')['next']['action'], 'gate_action')
        self.ledger.enqueue_question('report-v1', 'send', 2, 'Send revised report?', is_gate=True,
                                     dependent_action='Send revision')
        result = self.route([item])
        self.assertIsNone(result['next'])
        self.assertEqual(result['waiting'][0]['revision'], 2)
        self.assertEqual(result['decisions'][0]['action'], 'gate_action')
        self.assertEqual(len(self.ledger.list_answered('report-v1')), 0)
        empty = self.route([])
        self.assertIsNone(empty['next'])
        self.assertEqual(empty['holds'][0]['action'], 'gate_action')
        self.assertEqual(empty['holds'][0]['dependent_action'], 'Send revision')
        self.assertFalse(empty['authority_granted'])

    def test_read_only_even_with_expired_rows_and_auto_mode(self) -> None:
        """Routing neither updates expiry nor calls detectors, models or channels."""
        self.ledger.enqueue_question('report-v1', 'expired', 1, 'Old?', ttl=1)
        self.now += 2
        before = self.path.read_bytes()
        changes = self.ledger.conn.total_changes
        with patch('unsaid.mcp_server.analyze_prompt', side_effect=AssertionError('detector called')), \
             patch('unsaid.mcp_server.send_macos_notification', side_effect=AssertionError('notified')):
            self.ledger.conn.execute('PRAGMA query_only=ON')
            result = self.route([observation()])
            self.ledger.conn.execute('PRAGMA query_only=OFF')
        self.assertIsNotNone(result['next'])
        self.assertEqual(result['waiting'], [])
        self.assertEqual(self.ledger.conn.total_changes, changes)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.ledger.conn.execute('SELECT state FROM async_questions').fetchone()[0], 'pending')
        self.assertEqual(self.ledger.list_preferences(), [])

    def test_actual_mcp_errors_and_empty_batch(self) -> None:
        """JSON-RPC distinguishes malformed data from a valid clear route."""
        for items, error in [(None, True), ({}, True), ([], False), ([observation()], False)]:
            request = {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                       'params': {'name': 'unsaid_route', 'arguments': {
                           'stage': 'execution', 'job': 'mcp-job', **comparison(items), 'observations': items}}}
            result = handle_request(self.ledger, request)['result']
            self.assertEqual(result['isError'], error)
            if not error:
                self.assertEqual(json.loads(result['content'][0]['text']), result['structuredContent'])

    def test_installed_zip_skill_mcp_and_real_stdio(self) -> None:
        """The allowlisted ZIP routes observations through an installed MCP template."""
        base = Path(self.temporary.name).resolve()
        build_all(ROOT, base / 'build')
        extracted = base / 'paket şğıöüç'
        with zipfile.ZipFile(base / 'build/unsaid-plugin.zip') as archive:
            self.assertIn('unsaid/route.py', archive.namelist())
            archive.extractall(extracted)
        target = base / 'host ş'
        program = '''import sys
from pathlib import Path
from unsaid.installer import install_host
install_host('codex', Path(sys.argv[1]))
'''
        env = dict(os.environ, PYTHONPATH=str(extracted), PYTHONDONTWRITEBYTECODE='1',
                   UNSAID_DB=str(base / 'mcp.sqlite3'))
        installed = subprocess.run([sys.executable, '-B', '-c', program, str(target)],
                                   cwd=str(extracted), env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(installed.returncode, 0, installed.stderr)
        skill = (target / 'skills/unsaid/SKILL.md').read_text()
        self.assertIn('unsaid_route', skill)
        self.assertNotIn('unsaid_analyze', skill)
        self.assertLessEqual(len(skill.splitlines()), 20)
        config = json.loads((target / 'plugins/unsaid/mcp.json').read_text())['mcpServers']['unsaid']
        requests = [{'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'}]
        for i, items in enumerate(([observation()], [], None), 2):
            requests.append({'jsonrpc': '2.0', 'id': i, 'method': 'tools/call', 'params': {
                'name': 'unsaid_route', 'arguments': {'stage': 'intake', 'job': 'installed', **comparison(items), 'observations': items}}})
        run = subprocess.run([config['command']] + config['args'], cwd=config['cwd'],
                             env=dict(env, **config['env']),
                             input='\n'.join(json.dumps(r) for r in requests) + '\n',
                             text=True, capture_output=True, timeout=10)
        self.assertEqual(run.returncode, 0, run.stderr)
        responses = [json.loads(line)['result'] for line in run.stdout.splitlines()]
        self.assertEqual(len(responses[0]['tools']), 5)
        self.assertEqual(responses[1]['structuredContent']['next']['key'], 'audience')
        self.assertIsNone(responses[2]['structuredContent']['next'])
        self.assertTrue(responses[3]['isError'])

    def test_bound_server_is_read_only_and_does_not_mutate_default_schema(self) -> None:
        """Lifetime binding reuses dispatch under query-only mode without global changes."""
        before_tools = json.dumps(TOOLS, sort_keys=True)
        before_db = self.path.read_bytes()
        changes = self.ledger.conn.total_changes
        requests = [{'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'}]
        for stage in ('intake', 'execution', 'delivery'):
            requests.append({'jsonrpc': '2.0', 'id': len(requests) + 1,
                             'method': 'tools/call', 'params': {
                                 'name': 'unsaid_route', 'arguments': {
                                     'stage': stage, **comparison([observation()]), 'observations': [observation()]}}})
        output = StringIO()
        self.ledger.conn.execute('PRAGMA query_only=ON')
        with patch('unsaid.mcp_server.TOOLS', list(reversed(TOOLS))), \
             patch('unsaid.mcp_server.call_tool', wraps=call_tool) as dispatch:
            serve(self.ledger, StringIO('\n'.join(json.dumps(r) for r in requests)),
                  output, route_job='host-task')
        self.ledger.conn.execute('PRAGMA query_only=OFF')
        self.assertEqual(dispatch.call_count, 3)
        self.assertTrue(all(call.args[2]['job'] == 'host-task' for call in dispatch.call_args_list))
        self.assertTrue(all(not json.loads(line)['result'].get('isError', False)
                            for line in output.getvalue().splitlines()))
        bound_tool, = json.loads(output.getvalue().splitlines()[0])['result']['tools']
        self.assertEqual(bound_tool['name'], 'unsaid_route')
        self.assertEqual(set(bound_tool['inputSchema']['required']), {'stage', 'basis', 'observations'})
        self.assertEqual(self.ledger.conn.total_changes, changes)
        self.assertEqual(self.path.read_bytes(), before_db)
        self.assertEqual(json.dumps(TOOLS, sort_keys=True), before_tools)
        default = StringIO()
        serve(self.ledger, StringIO(json.dumps(requests[0]) + '\n' + json.dumps(requests[1])), default)
        listed, missing_job = [json.loads(line)['result'] for line in default.getvalue().splitlines()]
        self.assertEqual(len(listed['tools']), 5)
        self.assertIn('job', listed['tools'][0]['inputSchema']['required'])
        self.assertTrue(missing_job['isError'])
        for invalid in ('', ' task', 'task\n', 'x' * 129, False):
            with self.subTest(invalid=invalid), \
                 patch('unsaid.mcp_server.Ledger', side_effect=AssertionError('ledger opened')), \
                 self.assertRaises(ValueError):
                serve(stdin=StringIO(), stdout=StringIO(), route_job=invalid)

    def test_dedicated_installed_zip_stdio_scope_and_errors(self) -> None:
        """Extracted native server rejects overrides/tools and retains only its task holds."""
        base = Path(self.temporary.name).resolve()
        build_all(ROOT, base / 'native-build')
        extracted = base / 'native paket ş'
        with zipfile.ZipFile(base / 'native-build/unsaid-plugin.zip') as archive:
            archive.extractall(extracted)
        db = base / 'native-state.sqlite3'
        with Ledger(db) as ledger:
            ledger.enqueue_question('task-7f2c9a', 'same', 1, 'Same task?',
                                    dependent_action='Hold same work', is_gate=True)
            ledger.enqueue_question('unrelated', 'private-key', 1, 'Private other question?',
                                    dependent_action='Private other work')
        env = dict(os.environ, PYTHONPATH=str(extracted), UNSAID_DB=str(db))

        def run_server(requests: list, options: list) -> list:
            """Run one real short-lived server from the extracted full plugin."""
            run = subprocess.run([sys.executable, '-B', '-m', 'unsaid', 'mcp'] + options,
                                 cwd=str(extracted), env=env,
                                 input='\n'.join(json.dumps(r) for r in requests) + '\n',
                                 capture_output=True, text=True, timeout=10)
            self.assertEqual(run.returncode, 0, run.stderr)
            return [json.loads(line)['result'] for line in run.stdout.splitlines()]

        requests = [{'jsonrpc': '2.0', 'id': 1, 'method': 'initialize'},
                    {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'}]

        def add_call(arguments: object, name: str = 'unsaid_route', **params: object) -> None:
            """Append a native tools/call frame, including deliberately forbidden fields."""
            requests.append({'jsonrpc': '2.0', 'id': len(requests) + 1, 'method': 'tools/call',
                             'params': dict(name=name, arguments=arguments, **params)})

        for stage in ('intake', 'execution', 'delivery'):
            add_call(dict(stage=stage, **comparison([]), observations=[]))
        valid = dict(stage='intake', **comparison([observation()]), observations=[observation()])
        add_call(valid)
        for field, value in (('job', 'task-7f2c9a'), ('job', 'unrelated'), ('extra', True)):
            add_call(dict(valid, **{field: value}))
        add_call(valid, job='task-7f2c9a')
        add_call(dict(valid, _meta={'progressToken': 'argument-metadata'}))
        for metadata in (None, [], 'token', 1, False):
            add_call(valid, _meta=metadata)
        add_call(valid, task={'ttl': 1000})
        add_call(valid)
        requests[-1]['job'] = 'task-7f2c9a'
        for args in ({}, [], None, {'observations': []}, {'stage': 'intake'},
                     dict(stage='bad', observations=[]), dict(stage='intake', observations=None),
                     dict(stage='intake', observations=[dict(observation(), extra=True)])):
            add_call(args)
        for name in [t['name'] for t in TOOLS if t['name'] != 'unsaid_route'] + ['unknown']:
            add_call({}, name=name)
        before = db.read_bytes()
        responses = run_server(requests, ['--route-job', 'task-7f2c9a'])
        tool, = responses[1]['tools']
        self.assertEqual(tool['name'], 'unsaid_route')
        self.assertEqual(set(tool['inputSchema']['properties']), {'stage', 'basis', 'observations'})
        self.assertEqual(set(tool['inputSchema']['required']), {'stage', 'basis', 'observations'})
        self.assertFalse(tool['inputSchema']['additionalProperties'])
        self.assertIn('omit job even if the general skill requests it', tool['description'])
        for result in responses[2:6]:
            self.assertFalse(result['isError'])
            routed = result['structuredContent']
            self.assertIsNone(routed['next'])
            self.assertEqual([w['key'] for w in routed['waiting']], ['same'])
            self.assertEqual(routed['holds'][0]['action'], 'gate_action')
        self.assertTrue(all(r['isError'] for r in responses[6:]))
        for private_value in ('private-key', 'Private other question?', 'Private other work'):
            self.assertNotIn(private_value, json.dumps(responses))
        # Repeat the exact successful calls on the installed subprocess, changing
        # only optional transport metadata, including an attempted scope override.
        metadata_requests = []
        for request in requests[2:6]:
            metadata_requests.append(request)
            for metadata in ({}, {'progressToken': 'transport-only-sentinel'},
                             {'progressToken': 42, 'job': 'unrelated'}):
                metadata_requests.append(dict(request, params=dict(request['params'], _meta=metadata)))
        metadata_responses = run_server(metadata_requests, ['--route-job', 'task-7f2c9a'])
        self.assertEqual(len(metadata_responses), 16)
        for index, expected in enumerate(responses[2:6]):
            self.assertEqual(metadata_responses[index * 4:index * 4 + 4], [expected] * 4)
        self.assertNotIn('transport-only-sentinel', json.dumps(metadata_responses))
        self.assertNotIn('progressToken', json.dumps(metadata_responses))
        self.assertNotIn('unrelated', json.dumps(metadata_responses))
        self.assertEqual(db.read_bytes(), before)
        default = run_server([requests[1], requests[2]], [])
        self.assertEqual(len(default[0]['tools']), 5)
        self.assertIn('job', default[0]['tools'][0]['inputSchema']['required'])
        self.assertTrue(default[1]['isError'])
        for invalid in ('', ' task', 'task\n', 'x' * 129):
            absent = base / 'must-not-create' / 'ledger.sqlite3'
            run = subprocess.run([sys.executable, '-B', '-m', 'unsaid', 'mcp', '--route-job', invalid],
                                 cwd=str(extracted), env=dict(env, UNSAID_DB=str(absent)),
                                 input=json.dumps(requests[1]), capture_output=True, text=True, timeout=10)
            self.assertEqual(run.returncode, 2, run.stderr)
            self.assertEqual(run.stdout, '')
            self.assertFalse(absent.parent.exists())

    def test_session_scope_is_fresh_and_does_not_accept_a_named_job(self) -> None:
        """Isolate a personal routing process and keep explicit scopes mutually exclusive."""
        from unsaid.cli import main
        with patch("unsaid.cli.serve") as start:
            for _ in range(2):
                self.assertEqual(main(["mcp", "--route-session"]), 0)
            scopes = [c.kwargs["route_job"] for c in start.call_args_list]
            self.assertNotEqual(scopes[0], scopes[1])
            self.assertTrue(all(scopes))
            with patch("sys.stderr", StringIO()), self.assertRaises(SystemExit) as raised:
                main(["mcp", "--route-session", "--route-job", "existing"])
            self.assertEqual(raised.exception.code, 2)
            self.assertEqual(start.call_count, 2)

    def test_session_install_respects_profile_without_importing_named_holds(self) -> None:
        """Exercise the extracted personal endpoint with an unrelated job and a saved threshold."""
        base = self.path.parent
        build_all(ROOT, base / "session-dist")
        package = base / "session package"
        with zipfile.ZipFile(base / "session-dist/unsaid-plugin.zip") as archive:
            archive.extractall(package)
        self.ledger.enqueue_question("named", "source", 1, "Private?", dependent_action="Named hold")
        profile = default_profile()
        profile["stages"]["execution"]["sensitivity"] = "high"
        with ProfileStore(self.path) as store:
            store.save(profile, None)
        command = [sys.executable, "-B", "-m", "unsaid", "mcp", "--route-session"]
        opts = dict(cwd=str(package), env=dict(os.environ, PYTHONPATH=str(package),
                    UNSAID_DB=str(self.path)), text=True, capture_output=True, check=True)
        policy = subprocess.run(command + ["--print-policy"], **opts).stdout
        self.assertIn("Omit job.", policy)
        self.assertNotIn("Named hold", policy)
        items = [observation()]
        args = dict(stage="execution", basis="open", observations=items)
        requests = [dict(jsonrpc="2.0", id=1, method="tools/list")]
        for fields in (args, dict(args, job="named"), dict(args, stage="intake")):
            requests.append(dict(jsonrpc="2.0", id=len(requests) + 1, method="tools/call",
                                 params=dict(name="unsaid_route", arguments=fields)))
        run = subprocess.run(command, input="".join(json.dumps(r) + "\n" for r in requests), **opts)
        listed, sampled, injected, asked = [json.loads(line)["result"] for line in run.stdout.splitlines()]
        self.assertEqual([t["name"] for t in listed["tools"]], ["unsaid_route"])
        self.assertIsNone(sampled["structuredContent"]["next"])
        self.assertEqual(sampled["structuredContent"]["decisions"][0]["action"], "reversible_sample")
        self.assertTrue(injected["isError"])
        self.assertEqual(asked["structuredContent"]["next"]["question"], items[0]["question"])
        self.assertNotIn("Named hold", run.stdout)

    def test_packaged_host_policy_is_scoped_and_stateless(self) -> None:
        """A host can see the full route grammar without opening state or embedding job IDs."""
        base = self.path.parent
        build_all(ROOT, base / 'policy-build')
        with zipfile.ZipFile(base / 'policy-build/unsaid-plugin.zip') as archive:
            package = base / 'policy package ş'
            archive.extractall(package)
        ledger = base / 'absent' / 'must-not-exist.sqlite3'
        for bound in (False, True):
            options = ['--route-job', 'opaque-job-123'] if bound else []
            run = subprocess.run([sys.executable, '-B', '-m', 'unsaid', 'mcp', '--print-policy'] + options,
                                 cwd=str(package), env=dict(os.environ, PYTHONPATH=str(package),
                                 UNSAID_DB=str(ledger)), capture_output=True, text=True, check=True)
            body = (package / 'integrations/AGENTS.md').read_text()
            self.assertTrue(run.stdout.startswith(body))
            signature = run.stdout[len(body):].strip()
            self.assertIn("stage: intake|execution|delivery", signature)
            self.assertIn("basis: given|delegated|shared|open", signature)
            self.assertIn("observations: [{key:", signature)
            for field in observation():
                self.assertIn(field + ": ", signature)
            self.assertEqual("job: host-id" in signature, not bound)
            self.assertEqual("Omit job." in signature, bound)
            self.assertNotIn('opaque-job-123', run.stdout)
            self.assertFalse(ledger.parent.exists())

    def test_installed_comparison_paths_in_both_stdio_modes(self) -> None:
        """Real packaged servers enforce the comparison contract for closed and open calls."""
        base = Path(self.temporary.name).resolve()
        build_all(ROOT, base / 'comparison-build')
        extracted = base / 'comparison package ş'
        with zipfile.ZipFile(base / 'comparison-build/unsaid-plugin.zip') as archive:
            archive.extractall(extracted)
        examples = [json.loads(block) for block in re.findall(
            r'```json\n(.*?)\n```', (extracted / 'README.md').read_text(), re.DOTALL)]
        examples = [args for args in examples if 'observations' in args]
        bad = [dict(result='one', basis='shared', observations=[]),
               dict(alternative='two', basis='open', observations=[observation()]),
               dict(basis='open', observations=[]),
               dict(basis='shared', observations=[observation()]),
               dict(basis='unknown', observations=[])]
        for bound in (False, True):
            requests = []
            for args in examples + bad:
                actual = dict(args, stage=args.get('stage', 'intake'))
                if bound:
                    actual.pop('job', None)
                else:
                    actual['job'] = 'installed-comparison'
                requests.append(dict(jsonrpc='2.0', id=len(requests) + 1, method='tools/call',
                                     params=dict(name='unsaid_route', arguments=actual)))
            options = ['--route-job', 'installed-comparison'] if bound else []
            run = subprocess.run([sys.executable, '-B', '-m', 'unsaid', 'mcp'] + options,
                                 cwd=str(extracted), env=dict(os.environ, PYTHONPATH=str(extracted),
                                 UNSAID_DB=str(base / ('bound.sqlite3' if bound else 'full.sqlite3'))),
                                 input='\n'.join(json.dumps(r) for r in requests) + '\n',
                                 capture_output=True, text=True, timeout=10)
            self.assertEqual(run.returncode, 0, run.stderr)
            responses = [json.loads(line)['result'] for line in run.stdout.splitlines()]
            self.assertEqual([r['isError'] for r in responses], [False] * len(examples) + [True] * len(bad))
            for args, response in zip(examples, responses):
                payload = response['structuredContent']
                self.assertEqual(payload['basis'], args['basis'])
                self.assertNotIn('result', payload)
                self.assertNotIn('alternative', payload)
                self.assertFalse(payload['authority_granted'])

    def test_distributed_readme_links_match_archive_members(self) -> None:
        """Packaged relative links resolve locally; historical evidence stays out of ZIPs."""
        destination = Path(self.temporary.name).resolve() / 'links-build'
        build_all(ROOT, destination)
        with zipfile.ZipFile(destination / 'unsaid-plugin.zip') as archive:
            members = set(archive.namelist())
            readme = archive.read('README.md').decode('utf-8')
            links = re.findall(r'\[[^\]]*\]\(([^)]+)\)', readme)
            for target in links:
                parsed = urlsplit(target)
                if not parsed.scheme and parsed.path:
                    self.assertIn(unquote(parsed.path), members, target)
            evidence = [url for url in links if '/eval/' in url or '/pilot/' in url]
            self.assertEqual(len(evidence), 6)
            for url in evidence:
                self.assertTrue(url.startswith('https://github.com/detasar/unsaid/blob/'
                                               'd8ffa5ee16312b64f7ebc3656ba18a37902107ef/'))
            for filename in ('CONTRIBUTING.md', 'PROCESS.md', 'CHANGELOG.md'):
                self.assertIn('https://github.com/detasar/unsaid/blob/main/' + filename, links)
            self.assertFalse(any(name.startswith(('eval/', 'pilot/')) for name in members))
            self.assertIn('mcp --route-job task-7f2c9a', readme)
            self.assertIn('Practical checks context only', readme)
