#!/bin/sh
# Standalone Rust from static.rust-lang.org, same layout as the YAST recipe.
# Cake Wallet's Dart hooks still exec a program named rustup, so this also
# installs a small wrapper that runs the standalone cargo/rustc.
# https://static.rust-lang.org/dist/rust-1.100.0
set -eu

case $(uname -m) in
aarch64) triple=aarch64-unknown-linux-gnu sum=95dabd6b3a6c7114646e067a36f512cbbf03eb09bec8b0dbef454aa2c721c364 ;;
*)
	echo "20-rust.sh: cake_wallet is aarch64 only, got $(uname -m)" >&2
	exit 1
	;;
esac

ver=1.100.0
prefix=/opt/cake-wallet/rust
tmp=/tmp/rust.tar.gz
curl -fL --retry 3 -o "$tmp" "https://static.rust-lang.org/dist/rust-${ver}-${triple}.tar.gz"
echo "${sum}  ${tmp}" | sha256sum -c
tar -C /tmp -xzf "$tmp"
/tmp/rust-${ver}-${triple}/install.sh --prefix="$prefix" --disable-ldconfig
rm -rf /tmp/rust-${ver}-${triple} "$tmp"

# Keep the SDK cargo/rustc stubs. Hooks look up rustup on PATH.
cat > /usr/bin/rustup << EOF
#!/bin/sh
set -eu
PATH="$prefix/bin:\$PATH"
export PATH
triple=$triple
ver=$ver

cmd=\${1:-}
case "\$cmd" in
show)
	shift
	if [ "\${1:-}" = "active-toolchain" ]; then
		echo "\$ver-\$triple (default)"
		exit 0
	fi
	;;
run)
	shift
	shift
	exec "\$@"
	;;
toolchain)
	shift
	case "\${1:-}" in
	list)
		echo "stable-\$triple (default)"
		echo "\$ver-\$triple"
		exit 0
		;;
	install)
		exit 0
		;;
	esac
	;;
target)
	shift
	case "\${1:-}" in
	list)
		echo "\$triple"
		exit 0
		;;
	add)
		exit 0
		;;
	esac
	;;
component)
	shift
	if [ "\${1:-}" = "add" ]; then
		exit 0
	fi
	;;
esac

echo "rustup wrapper: unsupported command: rustup \$*" >&2
exit 1
EOF
chmod +x /usr/bin/rustup
"$prefix/bin/rustc" --version
"$prefix/bin/cargo" --version
