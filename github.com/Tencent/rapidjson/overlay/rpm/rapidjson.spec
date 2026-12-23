Name:           rapidjson
Version:        1.1.0
Release:        1%{?dist}
Summary:        Fast JSON parser and generator for C++
License:        MIT
URL:            https://rapidjson.org/
Source0:        %{name}-%{version}.tar.bz2

%define debug_package %{nil}

%description
RapidJSON is a header-only C++ library for parsing and generating JSON.

%package devel
Summary:        Development files for RapidJSON
Provides:       rapidjson-static = %{version}-%{release}

%description devel
RapidJSON is a header-only C++ library for parsing and generating JSON.
This package contains the headers.

%prep
%setup -q

%build

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_includedir}
cp -a include/rapidjson %{buildroot}%{_includedir}/
mkdir -p %{buildroot}%{_libdir}/pkgconfig
cat > %{buildroot}%{_libdir}/pkgconfig/RapidJSON.pc <<EOF
includedir=%{_includedir}

Name: RapidJSON
Description: A fast JSON parser/generator for C++ with both SAX/DOM style API
Version: %{version}
URL: https://rapidjson.org/
Cflags: -I\${includedir}
EOF

%files
%license license.txt
%doc readme.md

%files devel
%{_includedir}/rapidjson
%{_libdir}/pkgconfig/RapidJSON.pc
