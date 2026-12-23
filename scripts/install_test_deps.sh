#!/bin/sh
# Install the test dependencies at the versions Home Assistant itself ships with.
#
# requirements_test.txt pins only the test package, which pins only Home
# Assistant. Deeper dependencies would float to their latest release, and a
# breaking one (habluetooth 10, December 2026) fails every test with no change
# here. The second install applies the constraints file bundled with the
# installed Home Assistant, so it follows version bumps by itself.
set -eu
cd "$(dirname "$0")/.."

python -m pip install -q -r requirements_test.txt
constraints=$(python -c 'import importlib.util as u; print(u.find_spec("homeassistant").submodule_search_locations[0])')/package_constraints.txt
python -m pip install -q -r requirements_test.txt -c "$constraints"
