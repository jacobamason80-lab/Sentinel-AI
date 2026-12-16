import unittest
from check_suite import passed


class PreviewGate(unittest.TestCase):
    def test_complete(self):
        result = unittest.TestResult()
        self.assertFalse(passed(result))
        unittest.FunctionTestCase(lambda: None).run(result)
        self.assertTrue(passed(result))

    def test_skip_after_success(self):
        result = unittest.TestResult()
        unittest.FunctionTestCase(lambda: None).run(result)
        unittest.FunctionTestCase(lambda: self.skipTest("missing tool")).run(result)
        self.assertTrue(result.wasSuccessful())
        self.assertFalse(passed(result))

    def test_defects(self):
        for method in ("addFailure", "addError", "addExpectedFailure", "addUnexpectedSuccess"):
            result = unittest.TestResult()
            unittest.FunctionTestCase(lambda: None).run(result)
            if method == "addUnexpectedSuccess":
                result.addUnexpectedSuccess(self)
            else:
                getattr(result, method)(self, (AssertionError, AssertionError("fixture"), None))
            self.assertFalse(passed(result))
