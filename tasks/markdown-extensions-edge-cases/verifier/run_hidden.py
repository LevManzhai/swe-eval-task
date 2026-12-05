"""Run the hidden tests named on the command line with unittest, the
project's own runner, failing any single test that takes longer than
PER_TEST_SECONDS. Some of the bugs make rendering take quadratic or cubic
time; the reference solution needs under a second for every test (at most
about 0.9 s), and the slow code several seconds to minutes."""

import os
import signal
import sys
import unittest

# The tests are imported as the 'tests' package of the repository.
sys.path.insert(0, os.getcwd())

PER_TEST_SECONDS = 3.5


class TimeLimitExceeded(Exception):
    pass


def _alarm(signum, frame):
    raise TimeLimitExceeded(f'test took longer than {PER_TEST_SECONDS}s')


class TimedResult(unittest.TextTestResult):
    def startTest(self, test):
        signal.signal(signal.SIGALRM, _alarm)
        signal.setitimer(signal.ITIMER_REAL, PER_TEST_SECONDS)
        super().startTest(test)

    def stopTest(self, test):
        signal.setitimer(signal.ITIMER_REAL, 0)
        super().stopTest(test)


def main(names):
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    runner = unittest.TextTestRunner(resultclass=TimedResult, verbosity=1)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
