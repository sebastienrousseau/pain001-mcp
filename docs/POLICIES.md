<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Toolchain policy

Python 3.11 is the minimum toolchain floor (`>=3.11,<4.0`), tested in CI across
Python 3.11, 3.12, 3.13 and 3.14 on Linux and macOS. Floor changes require a
maintainer decision and coordinated compatibility review with `pain001`. No
distro-system Python compatibility is claimed without an explicit verified
matrix. Versions advance one step at a time with core.
