# CLAUDE.md

Marketplace repozitář pluginu `rental-management` (Claude + ChatGPT / Codex). Aplikace a MCP
server žijí v `davidesner/cz-rental-management`; tady je jen plugin a jeho skilly.

- **Skilly čte produkční `/mcp` za běhu** z `main`, složka `plugins/rental-management/skills/`.
  Merge do `main` je tedy release skillu pro všechny agenty do pěti minut. Přejmenování nebo
  přesun té složky rozbije servírování, dokud se v aplikaci nezmění `SKILLS_DIR`.
- **Každá změna pluginu = bump verze v obou manifestech** (`.claude-plugin/plugin.json`,
  `.codex-plugin/plugin.json`) + záznam v `plugins/rental-management/CHANGELOG.md`.
  Kontrola: `node scripts/check-plugin-version.mjs` (běží v CI).
- **`.mcp.json` pluginu obsahuje jen URL**, přihlášení je OAuth. Nikdy do něj nedávej token.
- **Skilly nepočítají peníze v hlavě.** Aritmetika patří do Python skriptů v
  `skills/rocni-vyuctovani/scripts/`; testy: `python3 -m unittest -v test_generate_reconciliation_pdf`
  v té složce (potřebuje `reportlab`).
- **Žádné reálné osobní údaje** v příkladech a šablonách, jen `<placeholder>`.
- `main` je chráněný, změny přes PR se zeleným CI.
