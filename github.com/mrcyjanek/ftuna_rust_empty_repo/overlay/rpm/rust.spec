Name:           rust
Version:        1.101.0
Release:        0
Summary:        Rust compiler, Cargo, rustfmt, and Clippy
License:        MIT OR Apache-2.0
URL:            https://www.rust-lang.org/
Source0:        %{name}-%{version}.tar.bz2
BuildRequires:  bash
BuildRequires:  binutils
BuildRequires:  curl
BuildRequires:  gcc
BuildRequires:  glibc-devel
BuildRequires:  tar
BuildRequires:  xz

# Prebuilt toolchain. Stripping rlibs and compiler shared libraries breaks them.
%define debug_package %{nil}
%global __strip /bin/true

# rustc's private shared libraries. They are not a stable ABI.
%global _privatelibs lib(LLVM.*rust.*|rustc_driver-.*|std-.*)[.]so.*
%global __provides_exclude ^(%{_privatelibs})$
%global __requires_exclude ^(%{_privatelibs})$

Requires:       gcc
Requires:       binutils
Requires:       glibc
Provides:       rustc = %{version}-%{release}
Provides:       cargo = %{version}-%{release}
# Sailfish ships cargo as a separate package, and the SDK images install stub
# rust/cargo binaries. This package replaces both with the real toolchain.
Obsoletes:      cargo
Conflicts:      cargo

%global rustlib %{_prefix}/lib/rustlib

%description
Rust %{version}

%prep
# Source0 is the packaging repo. The compiler comes from the official
# standalone tarball, checked against the SHA-256 from
# https://static.rust-lang.org/dist/channel-rust-stable.toml
%setup -q -c -T

case $(uname -m) in
aarch64|arm64)
	triple=aarch64-unknown-linux-gnu
	sum=e220bb96590b2916669dc431dda267366907fdedfc5a9e6877cf47cb70e93d17
	;;
armv7l|armv7hl|armv8l)
	triple=armv7-unknown-linux-gnueabihf
	sum=c30be18818a9d8ea37d5b71d430cc6d4d87dab43bdf98604b59f13dc1c0c92bc
	;;
i386|i486|i586|i686)
	triple=i686-unknown-linux-gnu
	sum=a36722e1d8e73a7fbe7ace5cf93f42541d990ca21c455613b5d3c1ae8548bdb5
	;;
*)
	echo "unsupported architecture $(uname -m)" >&2
	exit 1
	;;
esac

dist=rust-%{version}-${triple}
archive=${dist}.tar.xz
curl -fL --retry 3 -o "$archive" "https://static.rust-lang.org/dist/${archive}"
echo "${sum}  ${archive}" | sha256sum -c
tar -xJf "$archive"
test "$(cat ${dist}/git-commit-hash)" = "4fe83d837d4fb63f0c49e9bf5c74ea07cb8ced25"
echo "$triple" > .rust-triple

%build

%install
rm -rf %{buildroot}
triple=$(cat .rust-triple)
dist=rust-%{version}-${triple}
"$dist/install.sh" \
	--prefix=%{buildroot}%{_prefix} \
	--sysconfdir=%{buildroot}%{_sysconfdir} \
	--disable-ldconfig \
	--components=rustc,cargo,rust-std-${triple},rustfmt-preview,clippy-preview
rm -f %{buildroot}%{rustlib}/install.log
rm -f %{buildroot}%{rustlib}/uninstall.sh
# The installer records DESTDIR paths. RPM rejects buildroot paths in the payload.
find %{buildroot}%{rustlib} -name 'manifest-*' -exec sed -i "s|%{buildroot}||g" {} +
rm -f %{_builddir}/%{name}.llvm
if ls %{buildroot}%{_prefix}/lib/libLLVM* >/dev/null 2>&1; then
	echo "%{_prefix}/lib/libLLVM*" > %{_builddir}/%{name}.llvm
else
	: > %{_builddir}/%{name}.llvm
fi

%check
triple=$(cat .rust-triple)
export PATH=%{buildroot}%{_bindir}:$PATH
export LD_LIBRARY_PATH=%{buildroot}%{_prefix}/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
rustc --version
cargo --version
rustfmt --version
clippy-driver --version
cat > %{_builddir}/hello.rs << 'EOF'
fn main() {
	println!("ok");
}
EOF
rustc %{_builddir}/hello.rs -o %{_builddir}/hello
test "$(%{_builddir}/hello)" = "ok"
mkdir -p %{_builddir}/hello-cargo/src
cat > %{_builddir}/hello-cargo/Cargo.toml << 'EOF'
[package]
name = "hello"
version = "0.1.0"
edition = "2021"
EOF
cat > %{_builddir}/hello-cargo/src/main.rs << 'EOF'
fn main() {
	println!("ok");
}
EOF
cargo run --offline --manifest-path %{_builddir}/hello-cargo/Cargo.toml

%post -p /sbin/ldconfig

%postun -p /sbin/ldconfig

%files -f %{_builddir}/%{name}.llvm
%{_bindir}/cargo
%{_bindir}/cargo-clippy
%{_bindir}/cargo-fmt
%{_bindir}/clippy-driver
%{_bindir}/rust-gdb
%{_bindir}/rust-gdbgui
%{_bindir}/rust-lldb
%{_bindir}/rustc
%{_bindir}/rustdoc
%{_bindir}/rustfmt
%{_prefix}/lib/librustc_driver-*.so
%{rustlib}
%{_libexecdir}/rust-analyzer-proc-macro-srv
%{_sysconfdir}/bash_completion.d/cargo
%{_sysconfdir}/target-spec-json-schema.json
%{_datadir}/doc/cargo
%{_datadir}/doc/clippy
%{_datadir}/doc/rust
%{_datadir}/doc/rustfmt
%{_mandir}/man1/cargo*.1*
%{_mandir}/man1/rustc.1*
%{_mandir}/man1/rustdoc.1*
%{_datadir}/zsh/site-functions/_cargo

%changelog
