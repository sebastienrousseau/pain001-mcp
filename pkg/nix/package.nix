# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
{
  lib,
  buildPythonApplication,
  fetchPypi,
  installShellFiles,
  poetry-core,
  mcp,
  anyio,
  pyjwt,
  cryptography,
  opentelemetry-api,
}:

buildPythonApplication rec {
  pname = "pain001-mcp";
  version = "0.0.98";
  pyproject = true;

  src = fetchPypi {
    pname = "pain001_mcp";
    inherit version;
    hash = "";
  };

  build-system = [ poetry-core ];
  nativeBuildInputs = [ installShellFiles ];

  dependencies = [
    mcp
    anyio
    pyjwt
    cryptography
    opentelemetry-api
  ];

  postInstall = ''
    python scripts/gen_cli_docs.py
    installManPage build/man/pain001-mcp.1
    installShellCompletion --cmd pain001-mcp \
      --bash build/completions/pain001-mcp.bash \
      --zsh build/completions/_pain001-mcp \
      --fish build/completions/pain001-mcp.fish
  '';

  pythonImportsCheck = [ "pain001_mcp" ];

  meta = {
    description = "Model Context Protocol server for ISO 20022 pain.001 payment files";
    homepage = "https://pain001.com";
    license = with lib.licenses; [ asl20 mit ];
    mainProgram = "pain001-mcp";
  };
}
