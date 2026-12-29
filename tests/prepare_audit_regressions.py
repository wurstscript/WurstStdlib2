"""Prepare an isolated map for the four fresh-master audit regressions."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

from regression_project import copy_map_inputs, stamp_sources, valid_project_name

FILES = {
    'list': 'wurst/data/LinkedList.wurst',
    'index': 'wurst/util/UnitIndexer.wurst',
    'history': 'wurst/event/LastOrder.wurst',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--backend', choices=('lua', 'jass'), required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--baseline-ref')
    parser.add_argument('--baseline-file', choices=FILES)
    args = parser.parse_args()
    if not valid_project_name(args.name):
        parser.error('name must contain only letters, digits, hyphens and underscores')
    if bool(args.baseline_ref) != bool(args.baseline_file):
        parser.error('baseline-ref and baseline-file must be specified together')
    root = Path(__file__).resolve().parents[1]
    for name in ('tests/fixtures/RegressionBase.w3x', 'wurst.build', 'wurst_run.args',
                 'wurst/tests/RegressionChecks.wurst', 'wurst/tests/RegressionAuditTests.wurst',
                 'wurst/tests/RegressionAbortOrderConsumer.wurst'):
        if not (root / name).is_file():
            parser.error('Required regression input is missing: ' + name)
    destination = root / '_build' / (args.name + '-' + args.backend)
    destination.mkdir(parents=True, exist_ok=False)
    for source in (root / 'wurst').rglob('*.wurst'):
        relative = source.relative_to(root)
        if source.name.endswith('Tests.wurst') or source.name.startswith('StdlibIngame') or 'tests' in relative.parts:
            continue
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    testdir = destination / 'wurst/tests'
    testdir.mkdir()
    for name in ('RegressionChecks.wurst', 'RegressionAuditTests.wurst', 'RegressionAbortOrderConsumer.wurst'):
        shutil.copy2(root / 'wurst/tests' / name, testdir / name)
    if args.baseline_file:
        filename = FILES[args.baseline_file]
        content = subprocess.check_output(['git', 'show', args.baseline_ref + ':' + filename], cwd=root).decode()
        (destination / filename).write_text(content)
    (testdir / 'AuditRegressionRunner.wurst').write_text('''package AuditRegressionRunner
import RegressionChecks
import RegressionAuditTests
import ClosureTimers
import ErrorHandling

var unexpectedErrors = 0
var expectedErrors = 0

class AuditErrors implements ErrorListener
\toverride function onError(string _message)
\t\tif suppressErrorMessages
\t\t\texpectedErrors++
\t\telse
\t\t\tunexpectedErrors++

init
\taddErrorListener(new AuditErrors())
\tdoAfter(1.) ->
\t\tregressionNote("Audit regressions; build=" + REGRESSION_BUILD + "; backend=" + (isLua ? "Lua" : "Jass"))
\t\tregressionGuard("LinkedList", () -> runLinkedListAuditRegressions())
\t\tregressionGuard("order history", () -> runOrderHistoryAuditRegressions())
\t\tregressionGuard("abort order", () -> runAbortOrderAuditRegressions())
\t\tregressionGuard("UnitIndexer", () -> runDeindexAuditRegressions())
\t\tdoAfter(0.5) ->
\t\t\tregressionCheck(abortAuditCompleted, "native abort timer completed")
\t\t\tregressionCheck(unexpectedErrors == 0, "zero uncaught runtime errors")
\t\t\tregressionCheck(expectedErrors == 11, "exactly eleven caught bounds errors")
\t\t\tregressionSummary("AUDIT COMPLETE")
''')
    options = copy_map_inputs(root, destination, args.backend)
    hashes, fingerprint = stamp_sources(destination, options)
    (destination / 'source-manifest.json').write_text(json.dumps({
        'build': fingerprint[:16], 'backend': args.backend, 'baseline_ref': args.baseline_ref,
        'baseline_file': args.baseline_file, 'baseline_note': None,
        'files_before_stamp': hashes, 'options': options,
    }, indent=2) + '\n')
    print(destination)


if __name__ == '__main__':
    main()
