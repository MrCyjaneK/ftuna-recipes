# Define Sailfish as it is absent
%if !0%{?fedora}
%define sailfishos 1
%endif

# FTuna builds Sailfish OS 5.2. The SDK image does not define this macro,
# and the 5.2 protobuf and gcc patches stay gated on it.
%define sailfishos_version 50200


Summary: Open Source Routing Engine for OpenStreetMap
Name: valhalla-lite
Version: 3.4.0
Release: 1%{?dist}
License: MIT
Group: Development/Libraries
URL: https://github.com/valhalla/valhalla

Source: %{name}-%{version}.tar.gz
Source1: libvalhalla.pc
Patch0: 0001-drop-cmake-required-version-to-3.8.patch
Patch1: 0002-Set-boost-version-to-1.66.patch
Patch2: 0003-cpp-statsd-client-older-cmake.patch
Patch3: 0004-Update-configuration-for-newer-Protobuf.patch
Patch4: 0005-PR-4154-gcc13-was-missing-some-std-header-includes.patch
BuildRoot: %{_tmppath}/%{name}-%{version}-%{release}-root

BuildRequires: gcc-c++ libtool vim-enhanced
BuildRequires: cmake lua lua-devel
BuildRequires: jq, protobuf-devel, libcurl-devel >= 7.22.0
BuildRequires: boost-devel >= 1.51, boost-date-time >= 1.51, boost-filesystem >= 1.51
BuildRequires: boost-iostreams >= 1.51, boost-regex >= 1.51
BuildRequires: boost-system >= 1.51
BuildRequires: lz4-devel >= 1.7.3, zlib-devel >= 1.2.8
%if %{defined sailfishos_version} && 0%{?sailfishos_version} >= 40600
BuildRequires: protobuf-lite-devel
%endif
Requires: protobuf
Requires: boost-date-time >= 1.51, boost-filesystem >= 1.51
Requires: boost-iostreams >= 1.51, boost-regex >= 1.51
Requires: boost-system >= 1.51
Requires: lz4 >= 1.7.3, zlib >= 1.2.8
Conflicts: valhalla-devel

%description
Valhalla Libraries - Open Source Routing Engine for OpenStreetMap

PackageName: Valhalla Library
Categories:
  - Maps
  - Science
  - Library

%package devel
Summary: Valhalla development package
Group: Development/Libraries/Other
Requires: %{name} = %{version}
%if %{defined sailfishos_version} && 0%{?sailfishos_version} >= 40600
Requires: protobuf-lite-devel
%endif

%description devel
%summary

PackageName: Valhalla Library Development
Categories:
  - Maps
  - Science
  - Library

%package tools
Summary: valhalla tools
Group: Libraries/Location
Requires: %{name} = %{version}
Conflicts: valhalla-tools

%description tools
Tools for valhalla

PackageName: Valhalla Tools
Type: console-application
Categories:
  - Maps
  - Science

%prep
%setup -q -n %{name}-%{version}/valhalla
%patch0 -p1
%patch1 -p1
%patch2 -p1
%if %{defined sailfishos_version} && 0%{?sailfishos_version} >= 40600
%patch3 -p1
%endif
%if %{defined sailfishos_version} && 0%{?sailfishos_version} >= 50100
%patch4 -p1
%endif

%build
%{__make} clean || true
mkdir build-rpm || true
cd build-rpm

%cmake .. -DCMAKE_INSTALL_PREFIX:PATH=/usr \
       -DBUILD_SHARED_LIBS=ON \
       -DENABLE_DATA_TOOLS=OFF -DENABLE_PYTHON_BINDINGS=OFF \
       -DENABLE_SERVICES=OFF \
       -DENABLE_TESTS=OFF -DENABLE_WERROR=OFF -DENABLE_SINGLE_FILES_WERROR=OFF

%{__make} %{?_smp_mflags}
cd ..

%install
cd build-rpm
%{__rm} -rf %{buildroot}
%{__make} install DESTDIR=%{buildroot}
cd ..

# remove thirdparty files
rm -rf %{buildroot}%{_includedir}/include/cpp-statsd-client
rm -rf %{buildroot}%{_includedir}/robin_hood.h
rm -rf %{buildroot}%{_libdir}/cmake/robin_hood
rm -rf %{buildroot}%{_datadir}/cpp-statsd-client

%if %{defined sailfishos_version} && 0%{?sailfishos_version} >= 40600
# replace pkg=config file
rm %{buildroot}%{_libdir}/pkgconfig/libvalhalla.pc
cp %{SOURCE1} %{buildroot}%{_libdir}/pkgconfig/libvalhalla.pc
%endif

%clean
%{__rm} -rf %{buildroot}

%pre

%post -n valhalla-lite -p /sbin/ldconfig

%postun -n valhalla-lite -p /sbin/ldconfig

%files
%defattr(-, root, root, 0755)
%{_docdir}/valhalla/*
%{_libdir}/libvalhalla.so*
%{_docdir}/libvalhalla0/*

%files devel
%defattr(-, root, root, 0755)
%{_includedir}/valhalla
%{_libdir}/pkgconfig/libvalhalla.pc
%{_docdir}/libvalhalla-dev/*

%files tools
%defattr(-, root, root, 0755)
%{_bindir}/valhalla_*

%changelog
* Sat Jun 15 2024 rinigus <rinigus.git@gmail.com> - 3.4.0-2
- swap to shared libs for SFOS

* Mon Aug 27 2018 rinigus <rinigus.git@gmail.com> - 2.6.3-1
- packaging lite version

* Tue Jul 10 2018 rinigus <rinigus.git@gmail.com> - 2.6.2-1
- packaging lite version
