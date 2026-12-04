# Local fix: Ubuntu 26.04 installs gcc-16 (via gfortran-16) without g++-16/libstdc++-16-dev.
# The oneAPI 2026.1 drivers pick the newest GCC dir (16) and fail with
# "C++ header location not resolved". Pin them to GCC 15, whose C++ headers are installed.
FROM bigdft/ground:oneapi-2026.1-ubuntu26-cuda13.3-lean
RUN for f in icpx icx; do echo '--gcc-install-dir=/usr/lib/gcc/x86_64-linux-gnu/15' >> /opt/intel/oneapi/compiler/2026.1/bin/$f.cfg; done
