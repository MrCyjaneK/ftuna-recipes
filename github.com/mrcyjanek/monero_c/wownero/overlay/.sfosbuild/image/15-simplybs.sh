#!/bin/sh
set -eu
case "${SFOS_ARCH:-}" in
aarch64) ;;
*)
	echo "15-simplybs.sh: no simplybs repo for SFOS_ARCH=${SFOS_ARCH:-} (aarch64 only)"
	exit 0
	;;
esac

repo="https://static.mrcyjanek.net/simplybs/aarch64-linux-gnu/"
keydir=/usr/share/simplybs
mkdir -p "$keydir"
curl -fsSL -o "$keydir/simplybs-public.asc" "${repo}simplybs-public.asc"
rpm --import "$keydir/simplybs-public.asc"

# This zypper probes baseurl/content unless type=rpm-md, and it cannot
# verify the Ed25519 repomd signature. rpm can verify the package signatures.
cat > /etc/zypp/repos.d/simplybs.repo <<EOF
[simplybs]
name=simplybs
baseurl=${repo}
enabled=1
autorefresh=1
type=rpm-md
gpgcheck=0
repo_gpgcheck=0
pkg_gpgcheck=1
gpgkey=file://${keydir}/simplybs-public.asc
EOF
zypper --non-interactive refresh simplybs
