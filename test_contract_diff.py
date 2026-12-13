import unittest
from contract_diff import compare


def manifest(*tools):
    return {'tools': list(tools)}


def tool(name='lookup', **fields):
    return {'name': name, 'inputSchema': {'type': 'object'}, **fields}


class ContractDiffTests(unittest.TestCase):
    def test_same(self):
        self.assertEqual(compare(manifest(tool()), manifest(tool())), [])

    def test_order(self):
        self.assertEqual(compare(manifest(tool('a'), tool('b')), manifest(tool('b'), tool('a'))), [])

    def test_add_remove(self):
        self.assertEqual(compare(manifest(tool('a')), manifest(tool('b'))),
                         [{'tool': 'a', 'change': 'removed'}, {'tool': 'b', 'change': 'added'}])

    def test_annotation_change(self):
        self.assertEqual(compare(manifest(tool(annotations={'readOnlyHint': True})),
                                 manifest(tool(annotations={'readOnlyHint': False}))),
                         [{'tool': 'lookup', 'change': 'field_changed', 'field': 'annotations'}])

    def test_schema_change(self):
        self.assertEqual(compare(manifest(tool()), manifest(tool(inputSchema={'type': 'object', 'required': ['q']}))),
                         [{'tool': 'lookup', 'change': 'field_changed', 'field': 'inputSchema'}])

    def test_null_vs_missing(self):
        self.assertEqual(compare(manifest(tool()), manifest(tool(description=None))),
                         [{'tool': 'lookup', 'change': 'field_changed', 'field': 'description'}])

    def test_no_content_leak(self):
        self.assertNotIn('sensitive-example', str(compare(manifest(tool()), manifest(tool(description='sensitive-example')))))

    def test_invalid_inputs(self):
        for bad in (None, {}, {'tools': {}}, manifest(None), manifest(tool(), tool()), manifest(tool(inputSchema=None))):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                compare(bad, manifest())


    def test_jsonrpc_snapshot(self):
        envelope = {'jsonrpc': '2.0', 'id': 1, 'result': manifest(tool())}
        self.assertEqual(compare(manifest(tool()), envelope), [])
        self.assertEqual(compare(envelope, manifest(tool('new'))),
                         [{'tool': 'lookup', 'change': 'removed'},
                          {'tool': 'new', 'change': 'added'}])

    def test_incomplete_snapshot_rejected(self):
        for value in ('opaque-cursor', '', 0, False):
            page = dict(manifest(tool()), nextCursor=value)
            for snapshot in (page, {'jsonrpc': '2.0', 'id': 1, 'result': page}):
                with self.subTest(snapshot=snapshot), self.assertRaisesRegex(ValueError, 'incomplete'):
                    compare(manifest(), snapshot)
        self.assertEqual(compare(dict(manifest(tool()), nextCursor=None), manifest(tool())), [])

    def test_invalid_rpc_response_rejected(self):
        for bad in (
            {'jsonrpc': '2.0', 'id': 1, 'error': {'code': -32603}},
            {'jsonrpc': '1.0', 'id': 1, 'result': manifest()},
            {'jsonrpc': '2.0', 'result': manifest()},
            {'jsonrpc': '2.0', 'id': True, 'result': manifest()},
            {'jsonrpc': '2.0', 'id': 1, 'result': manifest(), 'tools': []},
            {'jsonrpc': '2.0', 'id': 1, 'result': []},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                compare(bad, manifest())


if __name__ == '__main__':
    unittest.main()
