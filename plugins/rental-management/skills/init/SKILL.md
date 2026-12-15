---
name: init
description: Založ nebo přerovnej pracovní složku pro správu nemovitostí — AGENTS.md, kostra složek per byt, ověří napojení na MCP backend a volitelně nastaví sběr plateb z e-mailu. Aktivuj když user řekne "založ složku na byty", "nastav rental management", "přerovnej mi tyhle dokumenty" apod.
---

# Init: pracovní složka pro správu nemovitostí

Připraví složku, ve které uživatel drží dokumenty ke svým nemovitostem. Skilly `rocni-vyuctovani` a `smlouvy` pak nad touhle strukturou pracují.

## Dva režimy

Zeptej se hned na začátku, který to je:

- **A — nová složka.** Založíš kostru na zelené louce.
- **B — přerovnání existující.** Uživatel už má dokumenty naházené a chce je dostat do téhle struktury.

## Cílová struktura

```
<workspace>/
  AGENTS.md                    vstupní bod pro agenta
  README.md                    lidský rozcestník
  _agent/
    smlouvy/
      INDEX.md                 katalog naučených Typst šablon
  <slug>/                      jedna složka na nemovitost
    _agent/
      README.md                metodika vyúčtování pro tenhle byt
      <zdroj>_parser.py
      pdf-<rok>.json
      fixtures/
    nemovitost/  hypoteka/  pojisteni/
    najem/<rok>-<najemce>/
    svj/<rok>/  energie/  banka/  naklady/<rok>/
    vyuctovani/<rok>/
```

Konvence: **česky, lowercase-kebab, bez diakritiky**, kategorie první, rok jako podadresář, rok = **ten, který se vyúčtovává**.

Prefix `_` znamená „meta, ne dokumenty" a řadí složku nahoru. `_agent/` má stejný význam na obou úrovních: v kořeni sdílené, v bytě specifické pro ten byt.

## Režim A — nová složka

1. **Zeptej se na cestu.** Doporuč `~/Documents/<něco>`, ale respektuj volbu.
2. **Zeptej se na nemovitosti** — název + adresa. Slug odvoď kebab-casem; ukaž ho a nech potvrdit.
3. **Založ** kostru výše. Prázdné adresáře nechávej prázdné — negeneruj placeholder soubory kromě `AGENTS.md`, `README.md` a `_agent/smlouvy/INDEX.md`.

   `README.md` je krátký lidský rozcestník; seznam nemovitostí **needubluj**, odkaž na `AGENTS.md`, ať se ty dvě kopie nerozejdou:

   ```markdown
   # <název workspace>

   Dokumenty k nemovitostem. Jedna složka na nemovitost — seznam a mapování
   názvů na složky je v `AGENTS.md`, konvence pojmenování taky.

   Zdroj pravdy pro částky a historii vyúčtování je MCP, ne tyhle adresáře.
   ```

   `_agent/smlouvy/INDEX.md` založ jen s hlavičkou, řádky přidává skill `smlouvy`:

   ```markdown
   # Katalog šablon

   Mapování jméno → kind/jazyk/path. Skill `smlouvy` sem přidá řádek po každém
   naučení nové šablony (Workflow A).

   | name | kind | language | description | path |
   |------|------|----------|-------------|------|

   - **kind**: `lease` (smlouva) | `amendment` (dodatek) | `protocol` | jiné
   - **language**: `cs` | `en` | dvojjazyčné jako `cs-en`
   - **path**: relativní k tomuto souboru
   ```

4. **Napiš `AGENTS.md`** podle šablony níže.
5. **Ověř napojení na MCP** (viz níže).
6. **Nabídni sběr plateb z e-mailu** (viz níže). Je volitelný.

## Režim B — přerovnání existující složky

1. **Projdi, co tam je** — `find <cesta> -maxdepth 3 -type d` a vzorek souborů.
2. **Navrhni mapování** starých cest na cílovou strukturu. Ukaž ho jako tabulku `odkud → kam` a **počkej na potvrzení**.
3. **Přesouvej, nikdy nemaž.** Použij `git mv` pokud je složka ve verzovacím systému, jinak `mv`. Co nezařadíš, nech na místě a vypiš to na konci.
4. **Nepřejmenovávej identifikátory od zdroje** — faktury a výpisy si nechávají jméno, které jim dal vystavovatel; parsery na ně můžou globovat. Popisně přejmenovávej jen neprůhledné názvy (`scan001.pdf`).
5. **Napiš `AGENTS.md`.** Pokud se složky nejmenují jako slugy (běžné u existujícího archivu), zapiš do něj explicitní mapping — přejmenovávat není potřeba.
6. **Ověř napojení na MCP** (viz níže).
7. **Nabídni sběr plateb z e-mailu** (viz níže). Je volitelný.
8. Na konci ukaž souhrn: co se přesunulo, co zůstalo nezařazené.

## Šablona `AGENTS.md`

````markdown
# <název workspace> — pracovní složka

Jedna složka na nemovitost. Dokumenty jsou tady, **zdroj pravdy pro částky
a historii vyúčtování je MCP** (`rental-management`), ne tyhle adresáře.

Postup vyúčtování a generování smluv dodává plugin `rental-management`
(skilly `rocni-vyuctovani` a `smlouvy`). Tenhle soubor popisuje jen to,
kde co leží.

## Nemovitosti

| Nemovitost | Složka | Stav |
|---|---|---|
| <Název A> | `<slug-a>/` | pronájem |
| <Název B> | `<slug-b>/` | pronájem |

Default konvence je, že se složka jmenuje jako slug nemovitosti. Tabulka výše
je závazná — když se od konvence liší, platí tabulka.

## Konvence

- česky, lowercase-kebab, bez diakritiky
- kategorie první, rok jako podadresář
- rok = ten, který se vyúčtovává
- `_` prefix = meta, ne dokumenty

## Kostra složky nemovitosti

```
<slug>/
  _agent/          metodika, parsery, fixtures, pdf-<rok>.json
  nemovitost/      LV, kupní smlouva, půdorys, vklad
  hypoteka/        zástavní právo, podklady k úvěru
  pojisteni/       smlouva, výroční dopisy
  najem/<rok>-<najemce>/   smlouva + dodatky
  energie/         faktury dodavatelů
  svj/<rok>/       co přišlo od správce
  banka/           výpisy
  naklady/<rok>/   jednorázové náklady vlastníka
  vyuctovani/<rok>/  výstup nájemci
```

## Dvě pravidla, která se nesmí porušit

1. **Nepřejmenovávat identifikátory od zdroje.** Faktury a výpisy si drží
   jméno od vystavovatele — parsery na ně globují.
2. **Podklady odděleně od výstupů.** `svj/`, `energie/`, `banka/` jsou
   vstupy, `vyuctovani/` je to, co dostane nájemce.
````

Konkrétní nemovitosti a stavy doplň podle toho, co ti user řekl. Neuváděj jména nájemců ani částky — ty patří do MCP.

## Napojení na MCP backend

Bez backendu `rental-management` skilly `rocni-vyuctovani` a `smlouvy` nemají odkud
číst částky ani kam je zapsat.

**Nejdřív ověř, jestli už je připojený.** Plugin konektor nese sám (remote MCP
`rental-management`), takže po instalaci pluginu obvykle stačí zavolat třeba
`properties_list`. Když klient hlásí, že je potřeba přihlášení, řekni userovi, ať
ho dokončí (Claude Code: `/mcp`; Claude: v pluginu záložka Connectors → připojit; ChatGPT nabídne přihlášení sám): přihlásí
se e-mailem a heslem do aplikace a na souhlasové obrazovce klikne **Povolit**.

Ruční napojení řeš jen když tooly nejsou k dispozici (skill běží mimo plugin, nebo
user má vlastní nasazení aplikace):

- **URL**: `https://<adresa aplikace>/mcp` (streamable HTTP), autentizace OAuth:
  klient se sám zaregistruje, client id ani secret nevyplňuj.
- **Claude Code**: `claude mcp add --transport http --scope user rental-management https://<adresa>/mcp`,
  pak `/mcp` a přihlášení v prohlížeči.
- **Claude (claude.ai / Desktop / Cowork)**: Settings → Connectors → Add custom
  connector, URL výše.
- **ChatGPT**: Settings → Apps and Connectors → Developer mode → Create, URL výše,
  OAuth s dynamickou registrací.
- **jiný klient**: zapiš remote HTTP server s URL výše v jeho nativním tvaru;
  OAuth si vyjedná sám.

Jen když klient remote MCP neumí, použij legacy stdio balíček:

- **command**: `npx`, argumenty `-y @esnerda/cz-rental-management-mcp@latest`
- **env**: `RENTAL_API_URL` (adresa backendu) a `RENTAL_API_TOKEN`
  (token si user vygeneruje v aplikaci na `/settings/api-tokens`)

**Konfigurace nepatří do workspace.** Workspace bývá na Google Drivu nebo jiném
sdíleném disku a token do něj nepatří. Navíc konfigurace vázaná na složku
znamená, že server naběhne jen tehdy, když je klient spuštěný přesně odtud.
Vyber scope platný pro uživatele, ne pro složku.

Po ručním napojení nech user klienta restartovat a ověř, že tooly odpovídají,
třeba `properties_list`.

## Sběr plateb z e-mailu (volitelné)

Aplikace umí sama číst schránku, do které banka posílá oznámení o příchozích
platbách. Z každého oznámení udělá transakci a podle párovacího pravidla smlouvy
z ní rovnou udělá přijatou platbu. Uživatel pak platby nájemníků nemusí zadávat
ručně ani nahrávat výpisy.

Nabídni to až po ověření MCP. Když nechce, přeskoč to bez dalšího přemlouvání.

### Jak to funguje

- Integrace je IMAP přístup ke schránce plus filtr na odesílatele a předmět
  oznámení. Aplikace se do schránky přihlašuje sama, jednou denně, a jde to
  spustit i ručně.
- Parser teď umí jen oznámení **Komerční banky** („Přijali jsme platbu").
  Zeptej se, u které banky má uživatel účet, na který chodí nájem. U jiné banky
  řekni na rovinu, že to zatím nepůjde, a krok přeskoč.
- Banka musí oznámení o příchozích platbách posílat. Často se zapínají
  v internetovém bankovnictví, a když je uživatel nemá, má je zapnout nejdřív.
- Schránka nemusí být Gmail. Stačí jakákoli, která umí IMAP. Poskytovatelé
  dnes běžně nepustí IMAP s běžným heslem a chtějí heslo pro aplikaci nebo
  zapnutý IMAP v nastavení schránky. Jak to udělat u jeho poskytovatele, víš
  nebo si dohledej, a uživatele tím proveď krok po kroku. Ideálně pomoz sám
  v prohlížeči, pokud ho máš k dispozici: otevři nastavení schránky nebo
  internetového bankovnictví, najdi správnou stránku a zapni, co jde. Přihlášení,
  vygenerování hesla a jeho vložení do formuláře nech na uživateli, heslo nikdy
  nečti ani nepiš ty.
- Aplikace čte jednu složku schránky (výchozí `INBOX`). Vlastní složka jen pro
  oznámení banky zrychlí sync, ale pak musí být ve formuláři nastavená právě ona.
  Když filtr ve schránce zprávy přesouvá jinam, aplikace je nenajde. Ověř taky,
  že je ta složka přes IMAP vůbec vidět, někteří poskytovatelé to umí vypnout.
- Integraci smí spravovat jen vlastník organizace. Když tool vrátí `forbidden`,
  řekni, že to musí nastavit vlastník.

### Postup

1. **Heslo nikdy nechtěj do chatu.** IMAP heslo se zadává jen ve webové
   aplikaci, MCP ho záměrně nepřijímá. Když ho uživatel napíše do chatu sám,
   nepoužij ho a doporuč mu ho u poskytovatele vyměnit.
2. Pomoz uživateli zjistit IMAP server, port a přihlašovací jméno jeho
   schránky a připravit heslo podle pravidel poskytovatele.
3. Zavolej `bank_integrations_setup_url`. Odkaz vede rovnou na dialog nové
   integrace v nastavení aplikace. Máš-li prohlížeč, otevři ho sám. Když narazíš
   na přihlášení do aplikace, nech uživatele přihlásit se. Pak můžeš vyplnit
   netajná pole (název, IMAP server, port, uživatel, složka), heslo do formuláře
   vloží uživatel a uloží to on. Bez prohlížeče mu odkaz jen dej. Filtry
   odesílatele a předmětu mají výchozí hodnoty pro KB a měnit je nemusí.
4. Až řekne, že je hotovo, ověř to přes `bank_integrations_list` a spusť
   `bank_integrations_sync`. První sync stáhne oznámení až 90 dní zpětně.
5. Když sync selže, přečti `lastSyncError` a vysvětli, co znamená. Chyba
   přihlášení skoro vždy znamená běžné heslo místo hesla pro aplikaci nebo
   vypnutý IMAP. Chybu dešifrování hesla nebo změněné šablony e-mailu uživatel
   sám nevyřeší, ta patří provozovateli aplikace.
6. **Párovací pravidla.** Bez nich zůstanou transakce nespárované. Pro každou
   aktivní smlouvu zkontroluj `payment_rule_get`. Kde pravidlo chybí, navrhni
   ho podle toho, co o platbách víš (variabilní symbol, účet nájemce, rozsah
   částky). Před `payment_rule_set` ho ukaž uživateli a počkej na potvrzení.
7. Ukaž, co skončilo v `bank_transactions_list` s `pending: true`, a vysvětli,
   že tam bude chodit to, co se samo nespárovalo.

## Na závěr

Řekni user:

- kde složka je a co v ní vzniklo
- jestli běží sběr plateb z e-mailu, a pokud ne, že ho jde nastavit později
- že vyúčtování spustí přes „spočítej vyúčtování <nemovitost>", smlouvy přes „vyrob dodatek" / „udělej smlouvu"
- doporuč `brew install typst pandoc poppler`, pokud chce používat skill `smlouvy` (typst kompiluje, pandoc dělá DOCX→MD, poppler PDF preview)

## Safety

- **Nikdy** nemaž uživatelská data. Přerovnání je posloupnost přesunů.
- **Vždy** ukaž plán (co kam) a počkej na potvrzení, než sáhneš na disk.
- Prázdné adresáře neplň placeholder soubory.
