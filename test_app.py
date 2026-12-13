import unittest
from app import *

class ProjectTests(unittest.TestCase):
    def test_case_1(self):
        self.assertTrue(run({'tools':[{'name':'a','inputSchema':{'type':'object'}}]})[0]['valid'])
    def test_case_2(self):
        self.assertFalse(run({'tools':[{'name':'a','inputSchema':{'type':'object','required':['x']}}]})[0]['valid'])
    def test_invalid_schema_values_do_not_abort_manifest(self):
        for schema in (None, [], 'object', 42, True):
            with self.subTest(schema=schema):
                result=run({'tools':[{'name':'broken','inputSchema':schema},{'name':'valid','inputSchema':{'type':'object'}}]})
                self.assertFalse(result[0]['valid'])
                self.assertTrue(result[1]['valid'])
    def test_invalid_tool_entries_do_not_abort_manifest(self):
        for entry in (None, [], 'tool', 42, True):
            with self.subTest(entry=entry):
                result=run({'tools':[entry,{'name':'valid','inputSchema':{'type':'object'}}]})
                self.assertFalse(result[0]['valid'])
                self.assertTrue(result[1]['valid'])
