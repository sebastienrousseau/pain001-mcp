# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Unix install contract for pain001-mcp (PREFIX and DESTDIR).
# GNU make reads GNUmakefile first and inherits developer tasks from Makefile.

UNIX_INSTALL_CONTRACT := 1
include Makefile

PREFIX      ?= /usr/local
DESTDIR     ?=
BINDIR      ?= $(PREFIX)/bin
MANDIR      ?= $(PREFIX)/share/man/man1
BASHCOMPDIR ?= $(PREFIX)/share/bash-completion/completions
ZSHCOMPDIR  ?= $(PREFIX)/share/zsh/site-functions
FISHCOMPDIR ?= $(PREFIX)/share/fish/vendor_completions.d
LICDIR      ?= $(PREFIX)/share/licenses/pain001-mcp
INSTALL     ?= install

.PHONY: all install install-docs uninstall

all: man completions ## Generate manpage and shell completions

build/bin/pain001-mcp:
	@mkdir -p build/bin
	@printf '%s\n' \
		'#!/usr/bin/env python3' \
		'# SPDX-License-Identifier: Apache-2.0 OR MIT' \
		'from pain001_mcp.server import main' \
		'if __name__ == "__main__":' \
		'    main()' > build/bin/pain001-mcp
	@chmod 755 build/bin/pain001-mcp

install-docs: all ## Install generated manpage, completions and licences under DESTDIR/PREFIX
	$(INSTALL) -d $(DESTDIR)$(MANDIR) $(DESTDIR)$(BASHCOMPDIR) \
		$(DESTDIR)$(ZSHCOMPDIR) $(DESTDIR)$(FISHCOMPDIR) $(DESTDIR)$(LICDIR)
	$(INSTALL) -m 644 build/man/pain001-mcp.1 $(DESTDIR)$(MANDIR)/pain001-mcp.1
	$(INSTALL) -m 644 build/completions/pain001-mcp.bash $(DESTDIR)$(BASHCOMPDIR)/pain001-mcp
	$(INSTALL) -m 644 build/completions/_pain001-mcp $(DESTDIR)$(ZSHCOMPDIR)/_pain001-mcp
	$(INSTALL) -m 644 build/completions/pain001-mcp.fish $(DESTDIR)$(FISHCOMPDIR)/pain001-mcp.fish
	$(INSTALL) -m 644 LICENSE LICENSES/Apache-2.0.txt LICENSES/MIT.txt $(DESTDIR)$(LICDIR)/

install: build/bin/pain001-mcp install-docs ## Stage CLI launcher, manpage, completions and licences under DESTDIR/PREFIX
	$(INSTALL) -d $(DESTDIR)$(BINDIR)
	$(INSTALL) -m 755 build/bin/pain001-mcp $(DESTDIR)$(BINDIR)/pain001-mcp

uninstall: ## Remove installed CLI launcher, manpage, completions and licences from DESTDIR/PREFIX
	rm -f $(DESTDIR)$(BINDIR)/pain001-mcp \
		$(DESTDIR)$(MANDIR)/pain001-mcp.1 \
		$(DESTDIR)$(BASHCOMPDIR)/pain001-mcp \
		$(DESTDIR)$(ZSHCOMPDIR)/_pain001-mcp \
		$(DESTDIR)$(FISHCOMPDIR)/pain001-mcp.fish \
		$(DESTDIR)$(LICDIR)/LICENSE \
		$(DESTDIR)$(LICDIR)/Apache-2.0.txt \
		$(DESTDIR)$(LICDIR)/MIT.txt
	rmdir $(DESTDIR)$(LICDIR) 2>/dev/null || true
