Vytvořeno: 2026-11-29
Upraveno: 2026-11-29
Upraveno: 2026-12-02

# Upravený firmware Albi tužky 2.0 (USB-C)

Základ: oficiální `updateA.chp`, verze ZC-p20115V01,20240530V023, md5 8c693d1d05f8865eb413bdb45715a6a3
(záloha originálu: `~/albi/fw2/updatea.chp`).

## Co úprava dělá
- Vol+, Vol−, Opakování: krátký i dlouhý stisk nedělá nic (tabulka tlačítek 3.bin+0x30000 = 0xFF).
- Vypínač: krátký stisk nic (dřív MP3), dlouhý stisk vypíná (beze změny). Zapnutí je hardwarové.
- Hlasitost po zapnutí = úroveň L (0 nejtišší … 15 nejhlasitější, továrně 4), maska povolených úrovní = jen L,
  takže ani ikony hlasitosti v knihách ji nezmění.
- Mění se jen data v 3.bin (57 bajtů) a součet v hlavičce 0xB0. Kód (PRAM) beze změny, checksum PRAM ok.

## Varianty
| Složka | Úroveň | md5 |
|---|---|---|
| hlasitost_1 | 1 | 73cac84043a90ae7ea8b52b29e9cbe8d |
| hlasitost_2 | 2 | 3b0dcc73309afa295fc9ee8ff53ed1a6 |
| hlasitost_3 | 3 | 1c463f36ba69efd66d8394191024809c |
| hlasitost_3_opakovani | 3, tlačítko Opakování funguje | abe53d82c397e3b2d6ddf295204064e4 |
| hlasitost_3_opakovani_bez_zvuku_vypnuti | jako výše + bez zvuku při vypnutí | 6c4f2e320193d401d07c8d69e3d6d3ca |
| **hlasitost_3_opakovani_tichy** | jako výše + bez zvuku při vypnutí, varování při nečinnosti vůbec nenastane | a5208a5f1600e07e2ccf7ce576b9cd56 |
| hlasitost_3_opakovani_tichy_bez_loga | jako `tichy` + nesvítí logo | 2c4e5045e05f3787e841ffb0b0dd9fe9 |

Ztlumení zvuků (`--mute-poweroff`, `--mute-idle-warning`): položka tabulky zvuků mp3tbl1 (3.bin+0x30400)
se přepíše na FFFFFFFF/FFFFFFFF (= „zvuk neexistuje“, firmware ho nepřehraje, @0x424a68).
- `--mute-poweroff`: položka 1 (systémový zvuk 0x01), hraje se při vypnutí tlačítkem i automatickém vypnutí.
  Tužka se pak vypne hned, bez zvuku.
- `--mute-idle-warning`: položka 15 (systémový zvuk 0x10), varování při nečinnosti před automatickým vypnutím.
  Samo nestačí: v kvízu/hře kniha přehraje vlastní hlášku nečinnosti z BNL (ověřeno na tužce 2026-12-02).
- `--disable-idle-warning`: čas varování 3.bin+0x30202 = 0x7FFF s (továrně 120 s), tedy víc než
  automatické vypnutí (0x30200 = 360 s). Stav varování (runlevel 1) nikdy nenastane, takže nezazní
  ani systémový zvuk, ani hláška z knihy. Automatické vypnutí po 360 s nečinnosti funguje dál.
- Předchozí verze varianty `tichy` (md5 dbf9a12a2239a15f3be874576cb1af4b) měla jen `--mute-idle-warning`.

Varianta `hlasitost_3_opakovani` (`--keep-repeat`): krátký stisk Opakování = původní 0x81 (zopakuje poslední zvuk);
dlouhý stisk = nic, kromě sloupce 5 (stav kvízu/hry v knize), kde zůstává původní 0xE6 = únik z kvízu
(firmware ho tam zachytí na 0x40fd8d dřív, než by šlo o párování BT). Párování Bluetooth tím zůstává vypnuté.

Vyrobeno skriptem `tools/patch_buttons.py`:
`python3 -I patch_buttons.py ~/albi/fw2/updatea.chp OUT/updateA.chp --volume L --volume-mask <1<<L hex>`

Logo (`--logo-off`, první změna kódu, ne jen dat): logo svítí z pinu P3.13 (zapne se při startu,
při slabé baterii bliká, při vypnutí zhasne). Na 3 místech v kódu (0x427DDC, 0x42831A, 0x4272DB)
se „zapni P3.13“ (BSET.13) změní na „vypni“ (BCLR.13). Místa leží mimo PRAM, takže kontrolní součet
PRAM (hlavička 0x116), který bootloader ověřuje, zůstává stejný.
- Že P3.13 je logo, je odvozeno z kódu a poznámek k HW, na tužce neověřeno.
- Neupraveno: místo v PRAM 0x005CA9 (odchod z režimu USB). Po odpojení USB může logo znovu
  svítit až do vypnutí tužky.
- Bez loga nejde poznat, že je tužka zapnutá; slabá baterie se už neohlásí blikáním.

## Nahrání
1. Tužku nabít. (Doporučeno: předem zálohovat SPI flash Winbond 25Q32 programátorem CH341A + klip SOIC-8.)
2. Připojit k PC, `updateA.chp` z vybrané složky zkopírovat do kořene disku tužky, bezpečně odpojit.
3. Zapnout – proběhne aktualizace („Probíhá aktualizace“ / „Aktualizace je hotová“).
4. Návrat: stejně nahrát originální `updateA.chp`.

## Co zůstává / mění se
- Zůstává: testovací mód (při zapínání držet Vypínač + Vol+) – jde mimo tabulku a hraje na max. hlasitost.
- Zůstává: chybové hlášky SD karty a hláška slabé baterie při startu mají vlastní (hlasitější) úroveň.
- Mizí: párování Bluetooth, ovládání MP3 tlačítky, zastavení přehrávání tlačítkem, únik z kvízu tlačítkem.
- Netestováno na reálné tužce; skutečná hlasitost úrovní 1–3 je třeba vyzkoušet poslechem.
