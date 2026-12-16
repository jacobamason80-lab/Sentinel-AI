"""Require a complete unittest run for Windows preview packaging."""
import sys
import unittest


def passed(result):
    return (result.testsRun > 0 and result.wasSuccessful()
            and not result.skipped and not result.expectedFailures)


if __name__ == "__main__":
    if sys.platform != "win32":
        sys.exit("Windows required for preview testing.")
    suite = unittest.defaultTestLoader.discover(".")
    outcome = unittest.TextTestRunner(verbosity=2).run(suite)
    if not passed(outcome):
        sys.exit("Preview blocked. The Windows suite must run without skips or failures.")
