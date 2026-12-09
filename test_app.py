import unittest
from app import *

class ProjectTests(unittest.TestCase):
    def test_case_1(self):
        self.assertTrue(run({'tools':[{'name':'a','inputSchema':{'type':'object'}}]})[0]['valid'])
    def test_case_2(self):
        self.assertFalse(run({'tools':[{'name':'a','inputSchema':{'type':'object','required':['x']}}]})[0]['valid'])
