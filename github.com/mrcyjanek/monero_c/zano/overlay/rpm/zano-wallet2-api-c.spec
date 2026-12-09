Name:           libzano-wallet2-api-c
Version:        0.18.0
Release:        1
Summary:        C API for the Zano wallet
License:        LGPLv3
URL:            https://github.com/mrcyjanek/monero_c
Source0:        %{name}-%{version}.tar.bz2

BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  git
BuildRequires:  make
BuildRequires:  pkgconfig
BuildRequires:  simplybs-boost+1_83_0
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
C wrapper around the Zano wallet API.

%package devel
Summary:        Development files for %{name}
Requires:       %{name} = %{version}-%{release}

%description devel
Header for the Zano wallet C API.

%prep
%autosetup

%build
prefix=/opt/_/aarch64-linux-gnu
ln -sfn libtinfow.a "$prefix/lib/libtinfo.a"
ln -sfn libncursesw.a "$prefix/lib/libncurses.a"

git -C zano config user.email ftuna@localhost
git -C zano config user.name ftuna
bash ./apply_patches.sh zano

export PREFIX="$prefix"
export HOST=aarch64-linux-gnu
mkdir -p zano_libwallet2_api_c/build
cd zano_libwallet2_api_c/build
cmake .. \
  -DCMAKE_TOOLCHAIN_FILE="$PWD/../../toolchain-aarch64.cmake" \
  -DCMAKE_BUILD_TYPE=Release \
  -DSTATIC=ON \
  -DOUTPUT_MODE=SHARED \
  -DMONERO_FLAVOR=zano \
  -DHOST_ABI=aarch64-linux-gnu \
  -DCAKEWALLET=ON
make %{?_smp_mflags}

%install
install -D -m 755 zano_libwallet2_api_c/build/libzano_wallet2_api_c.so \
  %{buildroot}%{_libdir}/libzano_wallet2_api_c.so
install -D -m 644 zano_libwallet2_api_c/src/main/cpp/zano_wallet2_api_c.h \
  %{buildroot}%{_includedir}/zano_wallet2_api_c.h

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%{_libdir}/libzano_wallet2_api_c.so

%files devel
%{_includedir}/zano_wallet2_api_c.h
