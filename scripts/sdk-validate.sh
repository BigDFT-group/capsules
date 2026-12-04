#!/bin/bash
# SDK validation (run inside the SDK with --gpus all). Prints labelled sections.
set +e
[ -f /opt/intel/oneapi/setvars.sh ] && source /opt/intel/oneapi/setvars.sh >/dev/null 2>&1
[ -f /opt/upstream/bin/bigdftvars.sh ] && source /opt/upstream/bin/bigdftvars.sh >/dev/null 2>&1
echo "== env"; echo "CODENAME=$CODENAME BIGDFT_KOKKOS_CUDA_ARCH=$BIGDFT_KOKKOS_CUDA_ARCH"
echo "== stub hygiene (LD_LIBRARY_PATH must not contain stubs)"; echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -i stub && echo "FAIL: stubs in LD_LIBRARY_PATH" || echo "OK: no stubs"
echo "== nvidia-smi"; nvidia-smi --query-gpu=name,compute_cap,driver_version --format=csv,noheader
echo "== clinfo platforms"; clinfo -l 2>&1 | head -8
echo "== sycl-ls"; ls /opt/upstream/lib/ur-adapters 2>/dev/null | grep -i cuda; sycl-ls 2>&1 | head -8
echo "== kokkos config"; f=$(find /opt/upstream -name KokkosCore_config.h | head -1); echo "$f"; grep -E "KOKKOS_ENABLE_CUDA|KOKKOS_ARCH_BLACKWELL|KOKKOS_ARCH_" "$f" | head -6
grep -E 'set\(Kokkos_VERSION|PACKAGE_VERSION "' $(find /opt/upstream -name 'KokkosConfigVersion.cmake' | head -1) 2>/dev/null | head -2
echo "== cuda arch in built libraries"; for l in $(find /opt/upstream/lib* -name 'libkokkoscore.so*' -o -name 'libKokkosFFT*.so*' | head -2); do echo "$l: $(/usr/local/cuda/bin/cuobjdump --list-elf $l 2>/dev/null | grep -oE 'sm_[0-9]+' | sort -u | tr '\n' ' ')"; done
echo "== onemath header + DFT on the default SYCL device"
cat > /tmp/om.cpp <<'CPP'
#include <sycl/sycl.hpp>
#include <oneapi/math.hpp>
#include <complex>
#include <cstdio>
#include <cmath>
int main(){
  sycl::queue q{sycl::gpu_selector_v};
  printf("device: %s\n", q.get_device().get_info<sycl::info::device::name>().c_str());
  const int N=64; auto *x = sycl::malloc_shared<std::complex<double>>(N,q);
  for(int i=0;i<N;i++) x[i]=std::complex<double>(std::cos(2*M_PI*3*i/N),0.0);
  namespace dft = oneapi::math::dft;
  dft::descriptor<dft::precision::DOUBLE, dft::domain::COMPLEX> d(N);
  d.commit(q); dft::compute_forward(d, x).wait();
  printf("|X[3]|=%.6f (expect %d) |X[5]|=%.2e (expect 0)\n", std::abs(x[3]), N/2, std::abs(x[5]));
  return (std::fabs(std::abs(x[3])-N/2)<1e-9 && std::abs(x[5])<1e-9)?0:1; }
CPP
inc=$(dirname $(find /opt/upstream/include -path '*oneapi/math.hpp' | head -1))/..; echo "header: $(find /opt/upstream/include -path '*oneapi/math.hpp' | head -1)"
icpx -fsycl -fsycl-targets=nvptx64-nvidia-cuda -Xsycl-target-backend=nvptx64-nvidia-cuda --cuda-gpu-arch=sm_120 -I$inc /tmp/om.cpp -o /tmp/om -L/opt/upstream/lib -lonemath 2>&1 | grep -vE "Wgcc-install-dir|^$" | tail -5
ls /opt/upstream/lib | grep -iE 'onemath' | head -5
/tmp/om; echo "onemath exit=$?"
