import unittest
from snapshot_pages import assemble_pages
from contract_diff import compare


def tool(name):
    return {"name": name, "inputSchema": {"type": "object"}}


def page(request, names, next_cursor=None, rpc=False):
    response = {"tools": [tool(name) for name in names]}
    if next_cursor is not None:
        response["nextCursor"] = next_cursor
    if rpc:
        response = {"jsonrpc": "2.0", "id": 1, "result": response}
    return {"requestCursor": request, "response": response}


class SnapshotPageTests(unittest.TestCase):
    def test_single_terminal(self):
        self.assertEqual(assemble_pages([page(None, ["a"])]), {"tools": [tool("a")]})

    def test_complete_rpc_and_flat_capture(self):
        result = assemble_pages([page(None, ["a"], "next", True),
                                 page("next", ["b"])])
        self.assertEqual(result, {"tools": [tool("a"), tool("b")]})
        self.assertEqual(compare(result, {"tools": [tool("b"), tool("a")]}), [])

    def test_empty_cursor_is_opaque(self):
        self.assertEqual(assemble_pages([page(None, [], ""), page("", ["a"])]),
                         {"tools": [tool("a")]})

    def test_missing_final_page(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            assemble_pages([page(None, ["a"], "more")])

    def test_mismatched_cursor(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            assemble_pages([page(None, [], "x"), page("y", [])])

    def test_repeated_cursor(self):
        with self.assertRaisesRegex(ValueError, "repeated"):
            assemble_pages([page(None, [], "x"), page("x", [], "x")])

    def test_duplicate_tools_across_pages(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            assemble_pages([page(None, ["a"], "x"), page("x", ["a"])])

    def test_extra_page_after_terminal(self):
        with self.assertRaisesRegex(ValueError, "terminal"):
            assemble_pages([page(None, []), page(None, [])])

    def test_requires_initial_cursor_evidence(self):
        for record in ({}, {"response": {"tools": []}}, page("last", [])):
            with self.subTest(record=record), self.assertRaises(ValueError):
                assemble_pages([record])

    def test_invalid_rpc_and_cursor(self):
        for response in ({"jsonrpc": "2.0", "id": 1, "error": {}},
                         {"jsonrpc": "2.0", "id": True, "result": {"tools": []}},
                         {"tools": [], "nextCursor": False},
                         {"tools": [None]},
                         {"tools": [{"name": "a", "inputSchema": None}]}):
            with self.subTest(response=response), self.assertRaises(ValueError):
                assemble_pages([{"requestCursor": None, "response": response}])

    def test_bounds(self):
        with self.assertRaisesRegex(ValueError, "page count"):
            assemble_pages([page(None, [], "x"), page("x", [])], max_pages=1)
        with self.assertRaisesRegex(ValueError, "tool count"):
            assemble_pages([page(None, ["a", "b"])], max_tools=1)
        for limit in (0, -1, True):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                assemble_pages([page(None, [])], max_pages=limit)

    def test_result_does_not_mutate_capture(self):
        captured = [page(None, ["a"])]
        result = assemble_pages(captured)
        result["tools"][0]["name"] = "modified"
        self.assertEqual(captured[0]["response"]["tools"][0]["name"], "a")


if __name__ == "__main__":
    unittest.main()
