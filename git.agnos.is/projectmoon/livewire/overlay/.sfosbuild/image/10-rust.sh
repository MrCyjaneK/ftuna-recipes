#!/bin/sh
# Sailfish ships rust/cargo stubs. Livewire needs the FTuna Rust 1.101 toolchain.
set -eu
zypper --non-interactive install --force-resolution --oldpackage \
	rust-1.101.0
rustc --version
cargo --version
