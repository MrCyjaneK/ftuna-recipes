Name:           libwownero-wallet2-api-c
Version:        0.18.0
Release:        1
Summary:        C API for the Wownero wallet
License:        LGPLv3
URL:            https://github.com/mrcyjanek/monero_c
Source0:        %{name}-%{version}.tar.bz2

BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  git
BuildRequires:  make
BuildRequires:  pkgconfig
BuildRequires:  simplybs-boost+1_90_0
BuildRequires:  simplybs-openssl
BuildRequires:  simplybs-sodium
BuildRequires:  simplybs-unbound
BuildRequires:  simplybs-zeromq
BuildRequires:  simplybs-protobuf
BuildRequires:  simplybs-zlib
BuildRequires:  simplybs-libiconv
BuildRequires:  simplybs-curl
BuildRequires:  simplybs-readline
BuildRequires:  simplybs-ncurses
BuildRequires:  simplybs-unwind
BuildRequires:  simplybs-libusb

%description
C wrapper around the Wownero wallet2 API.

%package devel
Summary:        Development files for %{name}
Requires:       %{name} = %{version}-%{release}

%description devel
Header for the Wownero wallet2 C API.

%prep
%autosetup

%build
prefix=/opt/_/aarch64-linux-gnu
ln -sfn libtinfow.a "$prefix/lib/libtinfo.a"
ln -sfn libncursesw.a "$prefix/lib/libncurses.a"

git -C wownero config user.email ftuna@localhost
git -C wownero config user.name ftuna
bash ./apply_patches.sh wownero

export PREFIX="$prefix"
export HOST=aarch64-linux-gnu
mkdir -p wownero_libwallet2_api_c/build
cd wownero_libwallet2_api_c/build
cmake .. \
  -DCMAKE_TOOLCHAIN_FILE="$PWD/../../toolchain-aarch64.cmake" \
  -DCMAKE_BUILD_TYPE=Release \
  -DSTATIC=ON \
  -DOUTPUT_MODE=SHARED \
  -DMONERO_FLAVOR=wownero \
  -DHOST_ABI=aarch64-linux-gnu
make %{?_smp_mflags}

%install
install -D -m 755 wownero_libwallet2_api_c/build/libwownero_wallet2_api_c.so \
  %{buildroot}%{_libdir}/libwownero_wallet2_api_c.so
install -D -m 644 wownero_libwallet2_api_c/src/main/cpp/wownero_wallet2_api_c.h \
  %{buildroot}%{_includedir}/wownero_wallet2_api_c.h

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%{_libdir}/libwownero_wallet2_api_c.so

%files devel
%{_includedir}/wownero_wallet2_api_c.h
