Vytvořeno: 2026-11-29

# Albi tužka: jak vypnout tlačítka +, − a opakování

## 1) Krátká odpověď

**Oficiálně to nejde.** Návody k verzím 1.0 a 2.0, FAQ, stránky kouzelnecteni.cz a albi.cz ani odpovědi podpory Albi neznají zámek tlačítek, dětský režim, zámek hlasitosti, aplikaci ani konfigurační soubor. Jediný oficiální vstup přes USB jsou soubory `.bnl`, `.mp3` a `UpdateA.chp` (aktualizace firmwaru).
- https://albi.cz/data/files/products/49303/1661866677-navod_k_pouziti_albi_tuzky_2.pdf
- https://www.kouzelnecteni.cz/co-je-kouzelne-cteni/nejcastejsi-dotazy
- https://www.kouzelnecteni.cz/co-je-kouzelne-cteni/albi-tuzka

Jedna recenze to uvádí přímo mezi nevýhodami: „Nelze zamknout hlasitost“ (https://www.arecenze.cz/clanky/albi-tuzka-5-let/).

*Výhrada:* že takové nastavení neexistuje, vyvozuji z toho, že ho žádný zdroj nezmiňuje. Albi to nikde výslovně nevylučuje.

Bez zásahu do tužky zbývá jen mechanické zakrytí tlačítek. S rozebráním tužky jde tlačítka odpájet. Hotový upravený firmware neexistuje, tužka 2.0 ale prokazatelně přijme upravený firmware.

Naplno splnit požadavek „vypínač jen zapíná a vypíná“ jde **jen úpravou firmwaru**. Vypínač má totiž i druhou funkci (MP3, viz níže).

## 2) Verze tužek a hardware

| Verze | Poznávací znaky | Čip (SoC) | Zdroj |
|---|---|---|---|
| 1.0 (E8800), 2014–2017 | „s obličejem“, micro USB | Sonix SNC7003 (autor píše „nejspíš“) | [firmware PDF](https://github.com/jindroush/albituzka/blob/main/docs/albituzka_firmware.pdf) |
| 1.0 (E8800), 2018+ | ve výrobním čísle za pomlčkou 8, 9, A, B nebo C | Sonix SN95302 | tamtéž, [aktualizace](https://www.kouzelnecteni.cz/co-je-kouzelne-cteni/jak-aktualizovat-albi-tuzku) |
| 2.0 (R50), od cca 5/2022 | Bluetooth, USB-C | Sonix SN95302 (na desce SN9503FG) | [HW PDF](https://github.com/jindroush/albituzka/blob/main/docs/albituzka_hw2.pdf) |
| 1.5 („Moje první sada“) | ovládání jen „pomocí tlačítek pro zapnutí a regulaci hlasitosti“, tlačítko opakování tedy zřejmě nemá | neznámý | https://albi.cz/moje-prvni-sada-albi-tuzka-2-knihy/ |

Tužku „3.0“ jsem v oficiálních zdrojích nenašel.

**Deska tužky 2.0** podle komunitního rozboru (https://github.com/jindroush/albituzka/blob/main/docs/albituzka_hw2.pdf):
- U3 je hlavní DSP Sonix SN9503FG.
- U1 je SPI flash Winbond 25Q32JVS10 (32 Mbit, firmware).
- U4 je JieLi AC21BE00716, slouží jen pro Bluetooth audio.
- U7 je EEPROM FT24C02A.
- Paměť je na microSD kartě.
- **Tlačítka jsou samostatné SMD spínače: K1 Zapnutí, K2 Vol+, K3 Opakování, K4 Vol−.** K9 je „? skryté ?“.

Desku verze 1.0 takto podrobně nikdo nezdokumentoval.

**Firmware tužky 2.0** podle mapy disassembleru (https://github.com/jindroush/albituzka/blob/main/tools/firmware_disasm/mapfile.def, firmware ZC-p20115V01) čte tlačítka **Vol+, Vol− a Opakování přes odporový dělič na jednom ADC vstupu (AIN1)**. Má pro ně tabulku mezí `buttons_thresholds`. Vypínač se obsluhuje zvlášť.

**Co dělají tlačítka u tužky 2.0** (oficiální návod, PDF výše):

| Tlačítko | Krátký stisk | Dlouhý stisk |
|---|---|---|
| Vypínač | zapnutí, za chodu **spustí nebo zastaví MP3** | vypnutí |
| + | hlasitost nahoru | další MP3 (asi 2 s) |
| − | hlasitost dolů | předchozí MP3 |
| Opakování | zopakuje poslední zvuk | **párování Bluetooth** |

U verze 1.0 se tužka zapíná i vypíná dlouhým stiskem a krátký stisk ovládá MP3. Má 15 úrovní hlasitosti. Zdroj: kombinovaný návod https://www.kouzelnecteni.cz/file/edee/2024/kouzelne-cteni-albi-tuzka-verze-2-verze-1-web.pdf

**Důležité:** hlasitost a opakování se dají ovládat i ťuknutím na ikony v knize (obvykle na první straně) a na dodané samolepky. Ty fungují dál i při vyřazených tlačítkách. Zdroje: návod 2.0 a https://github.com/jindroush/albituzka/blob/main/docs/albituzka_bnl_format.pdf

## 3) Možnosti od nejjednodušší

### a) Oficiální nastavení
Žádné neexistuje (viz bod 1).

Nejblíž tomu jsou modrá a růžová Bluetooth sluchátka Albi s „KIDs mode“. Ta omezí maximální hlasitost na 85 dB, fungují ale jen s tužkou 2.0 přes Bluetooth. Tlačítka dál fungují. Zdroj: https://albi.cz/modra-sluchatka-k-albi-tuzce/

Skrytá kombinace Zapnutí + Vol+ při zapínání spustí jen testovací režim (diagnostika hrotu, SD karty a mikrofonu). Nic se v něm nenastavuje (firmware PDF).

Definitivní odpověď může dát dotaz na podporu: info@kouzelnecteni.cz, tel. +420 730 800 720 (https://kouzelnecteni.cz/kontakt/). Kontakt jsem neověřoval.

### b) Úprava obsahu
- **Vypínač:** smažte z tužky všechny `.mp3`. Krátký stisk za chodu pak nic nepřehraje. Tužka ale pořád řekne hlášku „Není nahraná žádná hudba“, takže tlačítko úplně neztichne. Soubory `.bnl` musí zůstat, s prázdnou pamětí tužka nejde zapnout (návod 2.0).
- **+, − a opakování:** obsahem změnit nejdou. BNL je jen datová tabulka OID → zvuky bez skriptování a akce tlačítek řídí firmware (BNL formát PDF výše).

### c) Fyzická úprava tlačítek
1. **Bez otevírání:** přelepte tlačítka nebo přes ně nalepte tuhou krytku (tvrdý plast, epoxid). Dá se to vrátit, ale dítě to může strhnout. Je to můj návrh, nenašel jsem ho v žádném zdroji. Obal z https://www.tlamagames.com/en/kouzelne_cteni/obal-na-albi-tuzku/ existuje, jestli zakrývá tlačítka, jsem neověřil.
2. **Uvnitř:** vyjměte nebo zkraťte plastový hmatník tlačítka v krytu.
3. **Elektricky:** odpájejte K2 (Vol+), K4 (Vol−) a K3 (Opakování). Tlačítko **odpojte, nikdy ho nepřemosťujte**. U odporového děliče by přemostění nejspíš fungovalo jako trvale stisknuté tlačítko. *To je inženýrský odhad, nejisté. Zapojení děliče (paralelní nebo sériové) není ověřené.* Po odpájení jednoho tlačítka proto vyzkoušejte, že ostatní fungují.

Co se stane po vyřazení:
- **Vol+ a Vol−:** tlačítka na tužce přestanou měnit hlasitost a zmizí i přeskakování MP3. Hlasitost zůstane na úrovni po zapnutí. *Podle mapy firmwaru 2.0 se hlasitost nejspíš neukládá a po zapnutí naskočí výchozí úroveň 4. Nejisté, vyzkoušejte: změňte hlasitost, tužku vypněte a zapněte.* Ikony v knihách a samolepky budou hlasitost měnit dál.
- **Opakování:** přestane opakovat zvuk a **zmizí i párování Bluetooth** (dlouhý stisk). *Že už spárovaná sluchátka se budou dál připojovat, je odhad, nejisté.* Ikona opakování v knize funguje dál.
- **Vypínač:** nevyřazujte ho. Zbylo by jen automatické vypnutí po nečinnosti (podle návodu 3 minuty) a reset jehlou. Jeho druhou funkci (MP3) hardwarově oddělit nejde, protože jde přes stejný spínač. Pomůže jen smazání MP3, viz b).

Rizika:
- Rozebrání ruší záruku. Návod: „Rozebrání tužky je důvodem ke zrušení platnosti záruky.“
- Kryt drží asi 3 šroubky a západky.
- Uvnitř je Li-Pol baterie 3,7 V 365 mAh.
- Optický snímač je na flexibilním kabelu, ten nesmíte přehnout.

Zdroj k rozebírání: https://tatageek.blog/2021/01/28/jak-funguje-albi-tuzka/ a komentáře pod článkem.

### d) Úprava firmwaru (patch)
**Ověřeno** (https://github.com/jindroush/albituzka/blob/main/docs/albituzka_firmware.pdf):
- Firmware se nahrává souborem `updateA.chp` v kořeni disku.
- Tužka 2.0 **nekontroluje integritu ani verzi firmwaru**. Autor nahrál firmware s vyměněnými MP3 a úspěšně do něj vložil i vlastní kód (ROM dumper).
- Bootloader ale kontroluje součet PRAM (kódu) a změněnou PRAM nenačte.
- Autor výslovně varuje, že vadný kód může tužku „zaseknout tak, že už nepůjde ani aktualizovat“.

**Co je k dispozici:**
- Repo https://github.com/jindroush/albituzka: dokumentace, `fw_cutter` pro rozbalení CHP, disassembler, mapfile.
- Python port https://github.com/JanValiVales/Albi_tuzka: Firmware Cutter, vypisuje i „Button assignment tables“.
- Toolchain https://github.com/marian-m12l/s9ke-toolchain pro jádro Sonix S9KE (assembler, disassembler, emulátor). README ho označuje za „very early stage“.

**Teoretický postup (nejisté, nikdo ho veřejně nezkusil):**
1. V 3.bin na offsetu 0x30000 je tabulka, která převádí tlačítko + krátký/dlouhý stisk + mód na akci (fwcode). Přepsáním položek pro +, − a opakování na 0xFF by se tlačítka možná vyřadila, a to jen změnou dat mimo PRAM, bez přepočtu součtu.
   - Není jisté, že 0xFF znamená „nic“.
   - Opakování mezi známými fwcodes chybí, může být zadrátované přímo v kódu.
   - Stejnou tabulkou by šlo vypnout i MP3 funkci vypínače.
2. Druhá možnost: změnit meze v `buttons_thresholds` na nedosažitelné hodnoty. Ty jsou ale v 1.bin a nejspíš by bylo nutné přepočítat součet PRAM. Je to prostý součet wordů na offsetu 0x116 a dá se přepočítat (inference).

**Co by bylo potřeba:**
- přesná verze tužky (patch platí jen pro konkrétní generaci a verzi firmwaru),
- oficiální `UpdateA.chp` pro danou verzi (https://www.kouzelnecteni.cz/co-je-kouzelne-cteni/jak-aktualizovat-albi-tuzku),
- rozbalení přes fw_cutter, úprava tabulky a **vlastní nástroj na zpětné složení CHP** (veřejně není),
- **před pokusem záloha celé SPI flash Winbond 25Q32** (SOIC-8) přes programátor typu CH341A s klipem. Je to pojistka proti bricku. Že obnova touto cestou funguje, je inference, nejisté.

**Rizika:**
- zablokování tužky (brick),
- ztráta záruky (u firmwaru neověřené, u rozebrání kvůli dumpu flash jisté),
- přepsání patche každou oficiální aktualizací.

Náročnost je vysoká: reverse engineering DSP firmwaru bez veřejných návodů. Mapfile existuje jen pro firmware 2.0. U verze 1.0 (2018+) je jiný firmware (ZC-p17264) a u nejstarší 1.0 jiný čip.

## 4) Co potřebuji vědět od vás
1. **Přesnou verzi tužky.** Má Bluetooth a USB-C (2.0), nebo micro USB (1.0)? Jaké je výrobní číslo, hlavně znak za pomlčkou?
2. **Co přesně vadí.** Jde hlavně o hlasitost? Pak stačí a) sluchátka s KIDs mode nebo c1) zakrytí. Nebo vadí i opakování a MP3 na vypínači?
3. **Jestli používáte Bluetooth sluchátka.** Po vyřazení tlačítka opakování nepůjde znovu párovat.
4. **Jestli vám nevadí ztráta záruky** a jestli máte pájku, případně programátor SPI flash.
5. **Až budete otevírat:** fotku desky z obou stran a výpis kořenového adresáře tužky po připojení přes USB (ověří, že tam opravdu není žádný konfigurační soubor).
6. **Výsledek testu hlasitosti:** zůstane po vypnutí a zapnutí nastavená, nebo se vrátí na výchozí?