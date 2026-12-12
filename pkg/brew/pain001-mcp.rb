# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

class Pain001Mcp < Formula
  include Language::Python::Virtualenv

  desc "Model Context Protocol server for ISO 20022 pain.001 payment files"
  homepage "https://pain001.com"
  url "https://files.pythonhosted.org/packages/source/p/pain001_mcp/pain001_mcp-0.0.98.tar.gz"
  version "0.0.98"
  license any_of: ["Apache-2.0", "MIT"]

  depends_on "python@3.12"

  def install
    virtualenv_install_with_resources
    system Formula["python@3.12"].opt_bin/"python3.12", "scripts/gen_cli_docs.py"
    man1.install "build/man/pain001-mcp.1"
    bash_completion.install "build/completions/pain001-mcp.bash" => "pain001-mcp"
    zsh_completion.install "build/completions/_pain001-mcp"
    fish_completion.install "build/completions/pain001-mcp.fish"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pain001-mcp --version")
  end
end
