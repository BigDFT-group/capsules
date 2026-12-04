#!/bin/bash
# Umpire 2026 installed under its source dir (jhbuild moved it to root-umpire-broken); copy into the prefix, then build SIRIUS.
set -e
B=/opt/upstream/_jhbuild/root-umpire-broken/opt/bigdft/Umpire-2026.07.2
ls $B; cp -a $B/. /opt/upstream/
ls /opt/upstream/lib/cmake/umpire/ | head; grep -m1 -E "PACKAGE_VERSION \"" /opt/upstream/lib/cmake/umpire/umpire-config-version.cmake
sed -i 's#module_cmakeargs\["sirius"\] += " -DSIRIUS_USE_CUDA=ON" + _cuda_gpu#module_cmakeargs["sirius"] += " -DSIRIUS_USE_CUDA=ON -Dumpire_DIR=/opt/upstream/lib/cmake/umpire" + _cuda_gpu#' /v-rw/umpire-new.sh 2>/dev/null || true
