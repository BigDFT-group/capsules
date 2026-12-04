#!/bin/bash
# Enable ScaLAPACK/BLACS (MKL) in futile, chess, psolver, bigdft. With --with-ext-linalg, linalg.m4 detects
# ScaLAPACK only by probing pdsygvx+blacs_get INSIDE the ext-linalg line, so the MKL libs go there (bugs 18/20).
set -e
O=/opt/bigdft/rcfiles-overlay-suite; rm -rf $O; cp -a /opt/bigdft/sources/rcfiles $O
python3 - $O/oneapi-cuda-hpc.rc <<'PY'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); s = p.read_text()
old = '--with-ext-linalg="-lmkl_intel_lp64 -lmkl_intel_thread'
new = '--with-ext-linalg="-lmkl_scalapack_lp64 -lmkl_blacs_intelmpi_lp64 -lmkl_intel_lp64 -lmkl_intel_thread'
assert s.count(old) == 1; s = s.replace(old, new)
s += '''
# ---- local overlay: futile and chess also need the ScaLAPACK-enabled MKL linalg ----
for _m in ("futile", "chess"):
    _base = module_autogenargs.get(_m, autogenargs)
    if "with-ext-linalg" not in _base:
        module_autogenargs[_m] = _base + mkl_configuration()
'''
p.write_text(s); print("rcfile patched")
PY
export I_MPI_F90=ifx I_MPI_CC=icx I_MPI_CXX=icpx
cd /opt/bigdft
for m in futile chess psolver bigdft; do
  $PYTHON "$BIGDFT_SUITE_SOURCES/bundler/jhbuild.py" -f $O/oneapi-cuda-hpc.rc buildone -f -a -c $m > /tmp/rb-$m.log 2>&1 || { echo "FAILED $m"; grep -E "undefined reference|error:" /tmp/rb-$m.log | sed -E 's/.*(undefined reference to .[A-Za-z0-9_]+).*/\1/' | sort | uniq -c | head -6; exit 1; }
  echo "$m: $(grep -m1 -E 'checking for pdsygvx and blacs_get' -A1 /opt/bigdft/$m/config.log | grep -oE 'result: [a-z]+' | head -1)"
done
n=$(nm -D /opt/bigdft/install/lib/libCheSS-1.so 2>/dev/null | grep -ciE " T descinit_?$"); echo "CheSS exported descinit symbols: $n (0 = fakes gone)"
