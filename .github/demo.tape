# SPDX-License-Identifier: Apache-2.0 OR MIT
Output .github/demo.gif

Set Shell "bash"
Set FontSize 14
Set Width 1200
Set Height 640
Set Padding 20
Set Theme "Catppuccin Mocha"

Hide
Type `export PS1='$ ' && clear`
Enter
Sleep 500ms
Show

Type "pain001-mcp --help"
Sleep 500ms
Enter
Sleep 2s

Type "python examples/01_mcp_tools.py"
Sleep 500ms
Enter
Sleep 4s
