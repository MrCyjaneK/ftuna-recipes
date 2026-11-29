Name:           golang-19
Version:        1.19.13
Release:        0
Summary:        Go 1.19 compiler and tools
License:        BSD-3-Clause
URL:            https://go.dev/
Source0:        %{name}-%{version}.tar.bz2
BuildRequires:  bash
BuildRequires:  binutils
BuildRequires:  gcc
BuildRequires:  gcc-go
BuildRequires:  glibc-devel

# The toolchain stores its own paths. Stripping and debuginfo are not useful here.
%define debug_package %{nil}
%global __strip /bin/true

# src and misc contain Plan 9 and perl helpers. They are not used to run the compiler.
%global __requires_exclude_from ^/usr/lib/golang-19/(src|misc)/.*$

%global goroot %{_prefix}/lib/golang-19

%description
Go 1.19.13

%prep
%setup -q

%build
boot=%{_builddir}/go-bootstrap
rm -rf "$boot"
mkdir -p "$boot/bin"
cat > "$boot/bin/go" << 'EOF'
#!/bin/sh
unset GOROOT
exec /usr/bin/go.gcc "$@"
EOF
chmod 755 "$boot/bin/go"

export GOROOT_BOOTSTRAP=$boot
export GOROOT_FINAL=%{goroot}
export PATH="/opt/gccgo/bin:$PATH"
%ifarch aarch64 x86_64
export LD_LIBRARY_PATH="/opt/gccgo/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
%else
export LD_LIBRARY_PATH="/opt/gccgo/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
%endif
export GOCACHE=%{_builddir}/go-cache
export GO111MODULE=off
export GOPROXY=off
export GODEBUG=asyncpreemptoff=1,madvdontneed=0
export GOMAXPROCS=1
export BOOT_GO_GCFLAGS=-c=1
export GO_GCFLAGS=-c=1
export GOGC=10
cd src
(
  set +x
  while true; do
    echo "golang build still running: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    sleep 100
  done
) &
heartbeat=$!
set +e
bash ./make.bash -v
rc=$?
set -e
kill "$heartbeat" 2>/dev/null || :
wait "$heartbeat" 2>/dev/null || :
exit "$rc"

%install
rm -rf %{buildroot}
dest=%{buildroot}%{goroot}
mkdir -p "$dest"
cd %{_builddir}/%{name}-%{version}
rm -rf pkg/bootstrap pkg/obj
for part in api bin lib misc pkg src VERSION LICENSE PATENTS; do
  if [ -e "$part" ]; then
    cp -a "$part" "$dest/"
  fi
done

%check
export GOROOT=%{_builddir}/%{name}-%{version}
export PATH="$GOROOT/bin:$PATH"
export GO111MODULE=off
export GOPROXY=off
export GODEBUG=asyncpreemptoff=1,madvdontneed=0
go version
cat > %{_builddir}/hello.go << 'EOF'
package main

import "fmt"

func main() {
	fmt.Println("ok")
}
EOF
go run %{_builddir}/hello.go

%files
%license LICENSE
%dir %{goroot}
%{goroot}/*

%changelog
