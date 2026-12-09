# SPDX-License-Identifier: Apache-2.0
"""Adapt the pinned Suite's own Adastra SYCL rcfile for the capsule GPU path."""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("base", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("architecture", choices=("gfx90a", "gfx942"))
args = parser.parse_args()

source = args.base.read_text()
prefix_line = "extra_prefixes=['path/to/build_upstream/install']"
if source.count(prefix_line) != 1 or "--offload-arch=gfx90a" not in source:
    raise SystemExit("Review the new Suite rcfile. The pinned base markers changed.")

source = source.replace(prefix_line, "extra_prefixes = [os.environ['BIGDFT_UPSTREAM_PREFIX']]")
source = source.replace("gfx90a", args.architecture)
source += """
prefix = os.environ['BIGDFT_PREFIX']
jobs = int(os.environ.get('BUILD_JOBS', '4'))
conditions.add('kokkos')
module_cmakeargs['psolverkokkos'] = (
    '-DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=hipcc '
    '-DCMAKE_CXX_STANDARD=20 -DKokkos_ENABLE_HIP=ON '
    '-DPSOLVERKOKKOS_BACKENDS=CPU,HIP -DPSOLVERKOKKOS_BUILD_TESTS=OFF '
    '-DFETCHCONTENT_FULLY_DISCONNECTED=ON'
)
"""
compile(source, str(args.output), "exec")
args.output.write_text(source)
