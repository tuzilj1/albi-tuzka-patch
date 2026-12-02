Vytvořeno: 2026-11-29
Upraveno: 2026-12-02

# Albi tužka 2.0 – úprava chování tlačítek a hlasitosti

Datový patch oficiálního firmwaru Albi tužky 2.0 (USB-C, Sonix SN95302), který:

- vypne tlačítka **+** a **−** (krátký i dlouhý stisk),
- u **vypínače** zruší krátký stisk (MP3), dlouhý stisk dál vypíná,
- volitelně ponechá tlačítko **Opakování** (`--keep-repeat`),
- volitelně ztlumí **zvuk při vypnutí** (`--mute-poweroff`) a **varování při nečinnosti** (`--disable-idle-warning`, příp. jen systémový zvuk `--mute-idle-warning`),
- volitelně zhasne **svítící logo** (`--logo-off`, změna 3 instrukcí mimo PRAM),
- nastaví **výchozí hlasitost** po zapnutí a **zamkne ji** maskou povolených úrovní (ani ikony v knihách ji nezmění).

Mění se jen data v 3.bin (tabulka tlačítek `3.bin+0x30000`, konfigurace `3.bin+0x30202..0x30209`) volitelně položky 1 a 15 tabulky zvuků `3.bin+0x30400` a bajtový součet v hlavičce `0xB0`.
Kód (PRAM) zůstává beze změny, jeho checksum sedí.

## Struktura

| Cesta | Obsah |
|---|---|
| `tools/patch_buttons.py` | patchovací skript (ověřuje md5 vstupu, původní obsah a mění jen povolené bajty) |
| `fw2/updatea.chp` | oficiální firmware ZC-p20115V01,20240530V023 (md5 `8c693d1d05f8865eb413bdb45715a6a3`) – pro návrat k originálu |
| `out/*/updateA.chp` | vyrobené varianty, popis a md5 v [`out/README.md`](out/README.md) |
| `docs/reserse.md` | rešerše možností (oficiální cesta, HW, firmware) |

Nahraná do tužky (2026-11-29): `out/hlasitost_3_opakovani/updateA.chp` – hlasitost 3, Opakování funguje.

## Použití

```bash
python3 -I tools/patch_buttons.py fw2/updatea.chp OUT/updateA.chp \
    --volume 3 --volume-mask 0008 --keep-repeat
```

`--volume L` = úroveň 0 (nejtišší) … 15 (nejhlasitější), továrně 4. `--volume-mask` = 16bitová maska, bit N povoluje úroveň N (pro zámek `1<<L`).

Výsledný `updateA.chp` se zkopíruje do kořene disku tužky (`cp -X`), tužka se odpojí a zapne.

## Zdroje

- Rozbor firmwaru a nástroje: https://github.com/jindroush/albituzka (fw_cutter, disassembler, mapfile)
- Oficiální aktualizace: https://www.kouzelnecteni.cz/co-je-kouzelne-cteni/jak-aktualizovat-albi-tuzku

Disassembly (`dis/`), naklonované cizí repozitáře a pracovní složky analýzy nejsou součástí repa (viz `.gitignore`).
