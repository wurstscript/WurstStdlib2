"""Common inputs and build IDs for the two offline regression-map suites."""

import hashlib
import json
import shutil
import string


def valid_project_name(name):
    allowed = string.ascii_letters + string.digits + '-_'
    return bool(name) and all(c in allowed for c in name)


def copy_map_inputs(root, destination, backend):
    shutil.copy2(root / 'wurst.build', destination / 'wurst.build')
    shutil.copy2(root / 'tests/fixtures/RegressionBase.w3x', destination / 'ExampleMap.w3x')
    options = [line for line in (root / 'wurst_run.args').read_text().splitlines() if line.strip() != '-lua']
    if backend == 'lua':
        options.append('-lua')
    (destination / 'wurst_run.args').write_text('\n'.join(options) + '\n')
    return options


def stamp_sources(destination, options):
    """Hash the selected sources and backend options before inserting the build ID."""
    files = {
        path.relative_to(destination).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted((destination / 'wurst').rglob('*.wurst'))
    }
    fingerprint = hashlib.sha256(json.dumps([files, options], sort_keys=True).encode()).hexdigest()
    support = destination / 'wurst/tests/RegressionChecks.wurst'
    support.write_text(support.read_text().replace('"working-tree"', '"' + fingerprint[:16] + '"'))
    return files, fingerprint
