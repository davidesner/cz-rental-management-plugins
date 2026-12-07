# cz-rental-management-plugins

Plugin **rental-management** pro Claude a ChatGPT: konektor na aplikaci
[cz-rental-management](https://github.com/davidesner/cz-rental-management) (remote MCP,
přihlášení přes OAuth) a skilly, které agenta naučí roční vyúčtování nájemcům, smlouvy,
dodatky a založení pracovní složky s dokumenty.

| Plugin | Konektor | Skilly |
|---|---|---|
| `rental-management` | `https://cz-rental-management.vercel.app/mcp` | `rocni-vyuctovani`, `smlouvy`, `init` |

Instalace, první spuštění a jak plugin pracuje s tvou složkou dokumentů:
[`plugins/rental-management/README.md`](plugins/rental-management/README.md).

## Instalace ve zkratce

Tenhle repozitář je marketplace pro oba klienty.

- **Claude (Cowork, claude.ai, Desktop):** Customize → Plugins → Add marketplace →
  `davidesner/cz-rental-management-plugins`, nainstaluj `rental-management` a v záložce
  Connectors pluginu připoj konektor.
- **Claude Code:** `/plugin install rental-management --marketplace davidesner/cz-rental-management-plugins`
- **ChatGPT desktop / Codex:** `codex plugin marketplace add davidesner/cz-rental-management-plugins`,
  pak `codex plugin add rental-management@rental-management`.
- **Upload** (claude.ai, ChatGPT): zipy z `./scripts/build-plugin.sh [https://<tvoje-app>]`
  do `dist/`.

## Skilly i bez pluginu

Konektor `/mcp` čte skilly z tohoto repa (`main`, složka `plugins/rental-management/skills/`)
za běhu a dává je agentům přes MCP skills extension a přes nástroje `list_skills` /
`read_skill`. Klient jen s konektorem (ChatGPT na webu, holý konektor v claude.ai) tak postup
dostane taky. Merge do `main` se u agentů projeví do pěti minut, bez deploye aplikace.

## Struktura

| Cesta | Co |
|---|---|
| `plugins/rental-management/` | plugin: `.claude-plugin/plugin.json` (Claude), `.codex-plugin/plugin.json` (ChatGPT / Codex), přibalený `.mcp.json`, `skills/`, `commands/`, `CHANGELOG.md` |
| `.claude-plugin/marketplace.json` | marketplace pro Claude |
| `.agents/plugins/marketplace.json` | marketplace pro ChatGPT / Codex |
| `scripts/check-plugin-version.mjs` | obě verze manifestů sedí, `CHANGELOG.md` má záznam, marketplaces plugin uvádějí |
| `scripts/build-plugin.sh` | upload zipy do `dist/` (necommituje se), volitelně s adresou vlastní instance |

## Změny

Každá změna v `plugins/rental-management/` bumpne verzi v **obou** manifestech (semver: patch =
oprava textu, minor = nový skill nebo command, major = rozbití workflow) a přidá záznam do
[`CHANGELOG.md`](plugins/rental-management/CHANGELOG.md). Klienti podle verze poznají update.
CI to hlídá a pouští testy skriptu pro PDF vyúčtování.

## Licence

[PolyForm Noncommercial 1.0.0](LICENSE.md), stejně jako aplikace.
