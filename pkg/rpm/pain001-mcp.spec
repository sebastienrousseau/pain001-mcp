# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

Name:           pain001-mcp
Version:        0.0.97
Release:        1%{?dist}
Summary:        Model Context Protocol server for ISO 20022 pain.001 payment files
License:        Apache-2.0 OR MIT
URL:            https://github.com/sebastienrousseau/pain001-mcp
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  python3-devel >= 3.11
BuildRequires:  pyproject-rpm-macros

%description
Model Context Protocol (MCP) server exposing the pain001 ISO 20022 Customer
Credit Transfer Initiation library as 24 typed agent tools.

%prep
%autosetup -n %{name}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel
%{make_build} -f GNUmakefile man completions

%install
%pyproject_install
%pyproject_save_files pain001_mcp
%{make_install} -f GNUmakefile PREFIX=%{_prefix} install-docs

%files -f %{pyproject_files}
%license LICENSE LICENSES/Apache-2.0.txt LICENSES/MIT.txt
%doc README.md CHANGELOG.md DEPRECATIONS.md
%{_bindir}/pain001-mcp
%{_mandir}/man1/pain001-mcp.1*
%{_datadir}/bash-completion/completions/pain001-mcp
%{_datadir}/zsh/site-functions/_pain001-mcp
%{_datadir}/fish/vendor_completions.d/pain001-mcp.fish
