"""Prepare an offline, disposable test project without modifying the source map.

Run from any directory. Requires Python 3; the base map is a tracked test fixture.
Use --baseline-ref to replace only the selected production files with an older revision;
the current regression tests stay identical. No commands are executed in the prepared project.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import hashlib
import json

REPAIRED = (
    'wurst/closures/ClosureEvents.wurst',
    'wurst/closures/ClosureFrames.wurst',
    'wurst/closures/ClosureKeyPresses.wurst',
    'wurst/data/ArrayList.wurst',
    'wurst/dummy/DummyRecycler.wurst',
    'wurst/util/TimerUtils.wurst',
    'wurst/util/TerrainUtils.wurst',
    'wurst/util/UnitSpatialIndex.wurst',
)

MAP_FIXTURES = ('UnitIndexer_config.wurst', 'RegressionIndexerPolicy.wurst', 'RegressionLateIndexHook.wurst',
                'UnitSpatialIndex_config.wurst', 'RegressionSpatialEligibility.wurst',
                'StdlibIngameTests_config.wurst', 'RegressionNativeLifecycle.wurst')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--backend', choices=('jass', 'lua'), required=True)
    parser.add_argument('--baseline-ref', help='Git revision for the repaired files only')
    parser.add_argument('--name', default='regression-map')
    parser.add_argument('--focus', choices=('all', 'indexing', 'custom-index', 'dummy-recycler'), default='all',
                        help='Select the full suite or a focused integration fixture')
    args = parser.parse_args()
    if not args.name or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for c in args.name):
        parser.error('--name must contain only letters, digits, hyphens and underscores')
    root = Path(__file__).resolve().parents[1]
    base_map = root / 'tests/fixtures/RegressionBase.w3x'
    for required in (base_map, root / 'wurst.build', root / 'wurst_run.args',
                     root / 'wurst/tests/RegressionChecks.wurst',
                     root / 'wurst/tests/StdlibRegressionTests.wurst',
                     *(root / 'tests/fixtures' / name for name in MAP_FIXTURES),
                     *(root / 'tests/fixtures' / name for name in
                        ('CustomUnitIndexer_config.wurst', 'RegressionCustomIndex.wurst') if args.focus == 'custom-index')):
        if not required.is_file():
            parser.error('Required regression input is missing: ' + str(required))
    destination = root / '_build' / (args.name + '-' + args.backend)
    # Never overwrite another prepared run or its evidence.
    destination.mkdir(parents=True, exist_ok=False)
    shutil.copytree(root / 'wurst', destination / 'wurst')
    for name in MAP_FIXTURES:
        shutil.copy2(root / 'tests/fixtures' / name, destination / 'wurst/tests' / name)
    entry = destination / 'wurst/tests/StdlibRegressionTests.wurst'
    entry.write_text(entry.read_text().replace(
        'import RegressionChecks', 'import RegressionChecks\nimport RegressionIndexerPolicy\nimport RegressionLateIndexHook\nimport RegressionSpatialEligibility\nimport RegressionNativeLifecycle').replace(
        '\t\tregressionGuard("terrain normal"',
        '\t\tregressionGuard("index policy", () -> runIndexerPolicyRegressions())\n\t\tregressionGuard("spatial eligibility", () -> runSpatialEligibilityRegressions())\n\t\tregressionGuard("terrain normal"').replace(
        'checkRegressionAsyncCompletion()', 'checkRegressionAsyncCompletion()\n\t\t\tfinishIndexerPolicyRegressions()\n\t\t\tfinishLateIndexHookRegression()').replace(
        'regressionSummary("AUTOMATIC COMPLETE; INTERACTIVE PENDING")',
        'regressionSummary("AUTOMATIC COMPLETE; INTERACTIVE PENDING")\n\t\t\trunNativeLifecycleRegressions()'))
    if args.focus == 'indexing':
        entry.write_text('''package StdlibRegressionTests
import RegressionChecks
import RegressionGameplayTests
import RegressionIndexerPolicy
import RegressionLateIndexHook
import RegressionSpatialEligibility
import RegressionNativeLifecycle
import ClosureTimers

init
    doAfter(1.) ->
        regressionGuard("gameplay regressions", () -> runGameplayRegressions())
        regressionGuard("index policy", () -> runIndexerPolicyRegressions())
        regressionGuard("spatial eligibility", () -> runSpatialEligibilityRegressions())
        doAfter(1.5) ->
            checkRegressionAsyncCompletion(2)
            finishIndexerPolicyRegressions()
            finishLateIndexHookRegression()
            regressionSummary("INDEXING AUTOMATIC COMPLETE")
            runNativeLifecycleRegressions()
''')
    if args.focus == 'custom-index':
        for source, target in (('CustomUnitIndexer_config.wurst', 'UnitIndexer_config.wurst'),
                               ('RegressionCustomIndex.wurst', 'RegressionCustomIndex.wurst')):
            shutil.copy2(root / 'tests/fixtures' / source, destination / 'wurst/tests' / target)
        entry.write_text('''package StdlibRegressionTests
import RegressionCustomIndex
import ClosureTimers
init
    doAfter(1.) ->
        runCustomIndexRegressions()
''')
    if args.focus == 'dummy-recycler':
        entry.write_text('''package StdlibRegressionTests
import RegressionChecks
import RegressionDummyRecyclerTests
import ClosureTimers
init
    doAfter(1.) ->
        regressionNote("Stdlib regressions; build=" + REGRESSION_BUILD + "; backend=" + (isLua ? "Lua" : "Jass"))
        regressionGuard("dummy recycler", () -> runDummyRecyclerRegressions())
        doAfter(1.5) ->
            regressionSummary("DUMMY RECYCLER COMPLETE")
''')
    shutil.copy2(root / 'wurst.build', destination / 'wurst.build')
    shutil.copy2(base_map, destination / 'ExampleMap.w3x')
    options = [line for line in (root / 'wurst_run.args').read_text().splitlines() if line.strip() != '-lua']
    if args.backend == 'lua':
        options.append('-lua')
    (destination / 'wurst_run.args').write_text('\n'.join(options) + '\n')
    if args.baseline_ref:
        for filename in REPAIRED:
            content = subprocess.check_output(['git', 'show', args.baseline_ref + ':' + filename], cwd=root)
            (destination / filename).write_bytes(content)
    files = {str(path.relative_to(destination)).replace('\\', '/'): hashlib.sha256(path.read_bytes()).hexdigest()
             for path in sorted((destination / 'wurst').rglob('*.wurst'))}
    fingerprint = hashlib.sha256(json.dumps([files, options], sort_keys=True).encode()).hexdigest()
    support = destination / 'wurst/tests/RegressionChecks.wurst'
    support.write_text(support.read_text().replace('"working-tree"', '"' + fingerprint[:16] + '"'))
    (destination / 'source-manifest.json').write_text(json.dumps({
        'build': fingerprint[:16], 'sha256': fingerprint, 'backend': args.backend,
        'base_map_sha256': hashlib.sha256(base_map.read_bytes()).hexdigest(),
        'baseline_ref': args.baseline_ref, 'files_before_stamp': files, 'options': options,
        'focus': args.focus,
    }, indent=2) + '\n')
    print(destination)
    print('Build there: rtk proxy grill build ExampleMap.w3x --quiet')
    print('Launch there: rtk proxy grill run ExampleMap.w3x --quiet')


if __name__ == '__main__':
    main()
