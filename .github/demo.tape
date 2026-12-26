# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
# Renders .github/demo.gif with VHS (https://github.com/charmbracelet/vhs).
# Run `make demo` from a local checkout; zero network calls.

Output .github/demo.gif

Set Shell "bash"
Set FontSize 15
Set Width 1280
Set Height 640
Set Padding 20
Set TypingSpeed 22ms
Set Theme "Catppuccin Mocha"

Hide
Type "export PS1='$ ' COLUMNS=120"
Enter
Type 'agtmls() { python3 scripts/agtmls.py "$@"; }'
Enter
Type "rm -rf /tmp/agtmls-demo-ws && mkdir -p /tmp/agtmls-demo-ws/svc-a && clear"
Enter
Sleep 400ms
Show

Type "# 1. Inspect the content-addressed registry"
Enter
Type "agtmls stats"
Enter
Sleep 2s

Type "# 2. Run static security analysis across every skill and command"
Enter
Type "agtmls audit --all --strict"
Enter
Sleep 2.5s

Type "# 3. Install verified skills with a digest lockfile, then verify integrity"
Enter
Type "agtmls install rust claude --target /tmp/agtmls-demo-ws/svc-a --skills-only --profile minimal"
Enter
Sleep 2s

Type "agtmls verify claude --target /tmp/agtmls-demo-ws/svc-a"
Enter
Sleep 2s

Type "# 4. Audit a fleet of repositories in one command"
Enter
Type "agtmls fleet /tmp/agtmls-demo-ws"
Enter
Sleep 3.5s

Hide
Type "rm -rf /tmp/agtmls-demo-ws"
Enter
