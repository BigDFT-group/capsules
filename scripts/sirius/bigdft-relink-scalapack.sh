#!/bin/bash
# Fix bug 18 at the consumer side: add MKL ScaLAPACK/BLACS to BigDFT's --with-ext-linalg (rcfile overlay), rebuild bigdft only.
set -e
O=/opt/bigdft/rcfiles-overlay-suite; rm -rf $O; cp -a /opt/bigdft/sources/rcfiles $O
python3 - $O/oneapi-cuda-hpc.rc <<'PY'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); s = p.read_text()
old = '--with-ext-linalg="-lmkl_intel_lp64 -lmkl_intel_thread'
new = '--with-ext-linalg="-lmkl_scalapack_lp64 -lmkl_blacs_intelmpi_lp64 -lmkl_intel_lp64 -lmkl_intel_thread'
assert s.count(old) == 1, "pattern"; p.write_text(s.replace(old, new)); print("rcfile patched")
PY
cd /opt/bigdft
# Installer buildone skips the module ("not updated"); force configure+build through jhbuild
export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx
$PYTHON "$BIGDFT_SUITE_SOURCES/bundler/jhbuild.py" -f $O/oneapi-cuda-hpc.rc buildone -f -a -c bigdft > /tmp/relink.log 2>&1 || { grep -E "Error|error:" /tmp/relink.log | head; tail -15 /tmp/relink.log; exit 1; }
grep -m1 -oE "with-ext-linalg=[^ ]+ [^ ]+ [^ ]+" /opt/bigdft/bigdft/config.log
tail -3 /tmp/relink.log
source /opt/bigdft/install/bin/bigdftvars.sh >/dev/null 2>&1
export LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/stubs$' | paste -sd:)   # bug 12
echo "ldd bigdft scalapack/blacs: $(ldd $(which bigdft) | grep -oE 'libmkl_(scalapack|blacs)[^ ]*' | sort -u | tr '\n' ' ')"
set +e; cd /tmp && rm -rf si && cp -r /opt/bigdft/sources/bigdft/tests/DFT/sirius/Si si && cd si && bigdft > out.txt 2>&1; echo "Si (no preload) rc=$? $(grep -m1 '^ Energy (Hartree)' log.yaml)"
