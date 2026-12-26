<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Skill Impact and Rejected-Change Ledger

Append-only record of skill wording or rule changes rejected by paired uplift
or real-model trigger evaluations (Plan P1.17). Every entry records the date,
skill name, proposed change, paired verdict (`improved`, `no_detectable_change`,
or `regressed`), sample size `n`, exact McNemar `p_value`, 95% score-difference
interval, and model/CLI pinning.

| Date | Skill | Proposed Change | Verdict | n | p-value | Mean Diff (95% CI) | Model / CLI |
| :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| 2026-12-26 | `system-prompts/compact/rust` (P2.7) | Compact 5-rule Rust prompt profile vs bare prompt (1.57x tokens; bare 16/30 vs compact 11/30; D3 -> Drop P2.8 to P2.11) | `no_detectable_change` | 30 | 0.3018 | -0.1667 (-0.4168, +0.0834) | `qwen3.5:4b` (Ollama 0.40.22) / `rustc 1.100.1` |
| 2026-12-26 | 15 general skills (P1.13, D5) | Live-model paired trigger eval (`evals/results/p113-real-trigger-2026-12-26.json`): lexical baseline 24/60 (40.0%) vs live Haiku 57/60 (95.0%; 27/30 positive recall, 30/30 stay-quiet precision, 0 false positives -> D5 keeps all 15 general skills at `invocation: model`; flagged 3 positive-routing overlaps on `receiving-code-review` and `authoring-portable-skills`) | `improved` | 60 | 0.0000 | +0.5500 (+0.4148, +0.6852) | `claude-haiku-4-5-20251001` (`claude 2.1.358`) |
