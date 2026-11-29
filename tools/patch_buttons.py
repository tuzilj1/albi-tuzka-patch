#!/usr/bin/env python3
# Vytvořeno: 2026-11-29
"""
Patch button table + power-on volume in Albi tuzka 2.0 firmware
(updateA.chp, ZC-p20115V01,20240530V023, md5 8c693d1d05f8865eb413bdb45715a6a3).

Layout (file offsets; 3.bin starts at word ptr hdr[0xA8] -> file 0x2DCA00):
  3.bin+0x30000 (0x30CA00): button table, 8 rows x 32 bytes
      row: 0 power, 1 vol+, 2 vol-, 3 repeat, 4..7 unused
      bytes 0..15 short press per mode 0..15, bytes 16..31 long press
      read plain by button_to_fwcode() @0x4256ae via ReadWordFrom3bin @0x427005
  3.bin+0x30207 (0x30CC07): power-on volume byte (0..15, >=16 -> 8)
      read_fw_configuration() @0x420207..0x420215 (high byte of LE word 0x30206)
      used by set_power_on_volume() @0x426977/@0x42698f (flash restore is
      disabled because fw_config_30204 = 0x97 has bit 0x40 clear, @0x426954)
  3.bin+0x30208/9 (0x30CC08): 16-bit LE mask of allowed volume levels
      read_fw_configuration() @0x420216..0x420221 (full LE word)
      bit N allows level N for: OID "set volume N" codes 0x20..0x2F (@0x40c121..),
      volume_increase @0x4268ab, volume_decrease @0x426aa8,
      volume_cycle_up/down @0x426e70/@0x426eb9
  header dword 0xB0: 32-bit sum of all file bytes except 0xB0..0xB3
      (matches original exactly; no consumer found in firmware code,
       recomputed anyway unless --no-fix-header)

Volume semantics: Set_user_volume_to_DAC_volume_stk @0x427727 uses
tbl_dac_volume_values[15 - level]; volume_increase treats 15 as max, so
level 0 = quietest, 15 = loudest. Factory default = 4.

Usage: python3 -I patch_buttons.py IN.chp OUT.chp [--volume N]
       [--volume-mask HEX] [--keep-power-mp3] [--no-fix-header] [--force]
"""
import argparse
import hashlib
import struct
import sys

EXPECTED_MD5 = "8c693d1d05f8865eb413bdb45715a6a3"
FW_BASE = 0x400000
HDR_3BIN_PTR = 0xA8
HDR_SUM = 0xB0
TABLE_REL = 0x30000
CFG_VOL_REL = 0x30207
CFG_MASK_REL = 0x30208
ROWS, ROWLEN = 8, 32
PRAM_HDR = 0x10A  # prjid,len,fwaddr,pramaddr,checksum ("<HHIII")
DEFAULT_VOLUME = 0

FF16 = [0xFF] * 16
EXPECTED = [
    ([0x40, 0xff, 0x43, 0x40, 0x40, 0x40, 0x40, 0xff, 0x40, 0x40, 0x40, 0x40, 0x43, 0x40, 0x40, 0x40],
     [0x20] * 16),
    ([0x30, 0xff, 0x30, 0x30, 0x30, 0x30, 0x30, 0xff, 0x30, 0x30] + [0xff] * 6,
     [0x00, 0xff, 0x45] + [0xff] * 13),
    ([0x31, 0xff, 0x31, 0x31, 0x31, 0x31, 0x31, 0xff, 0x31, 0x31] + [0xff] * 6,
     [0x00, 0xff, 0x46] + [0xff] * 13),
    ([0x81, 0xff, 0x81, 0x81, 0x81, 0x81, 0x81, 0xff, 0x81, 0x81] + [0xff] * 6,
     [0xe6, 0xff, 0xe6, 0xe6, 0xe6, 0xe6, 0xe6, 0xff, 0xe6, 0xe6, 0xff, 0xff, 0xff, 0xff, 0xe6, 0xe6]),
] + [(FF16, FF16)] * 4
# 3.bin+0x30200..0x3020F as found in the original
EXPECTED_CFG = bytes.fromhex("68017800970000 04 ffff 0000 0403 0005".replace(" ", ""))
NAMES = ["power", "vol+", "vol-", "repeat", "-", "-", "-", "-"]


def byte_sum_excl_hdr(buf):
    return (sum(buf) - sum(buf[HDR_SUM:HDR_SUM + 4])) & 0xFFFFFFFF


def pram_checksum_ok(buf):
    _prj, plen, fwaddr, _paddr, chk = struct.unpack_from("<HHIII", buf, PRAM_HDR)
    off = (fwaddr - FW_BASE) * 2
    s = sum(struct.unpack_from("<%dH" % plen, buf, off))
    return s == chk, off, off + plen * 2


def dump(buf, tbl, cfg, title):
    print(title)
    print("  bt  type  " + " ".join("%02x" % j for j in range(16)))
    for i in range(ROWS):
        for k, lbl in ((0, "short"), (16, "long ")):
            row = buf[tbl + i * ROWLEN + k: tbl + i * ROWLEN + k + 16]
            print("  %02x  %s " % (i, lbl) + " ".join("%02x" % x for x in row)
                  + ("   " + NAMES[i] if k == 0 else ""))
    print("  config 3bin/30200: " + buf[cfg:cfg + 16].hex(" "))
    print("  power-on volume (30207) = %d, volume mask (30208 LE) = 0x%04X"
          % (buf[cfg + 7], struct.unpack_from("<H", buf, cfg + 8)[0]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--volume", type=int, default=DEFAULT_VOLUME,
                    help="power-on volume level 0..15 (0 = quietest, factory 4; default %d)"
                    % DEFAULT_VOLUME)
    ap.add_argument("--volume-mask", type=lambda s: int(s, 16), default=None,
                    help="16-bit hex mask of allowed volume levels (bit N = level N), "
                         "written little-endian to 3bin/30208; e.g. 0001 locks level 0")
    ap.add_argument("--keep-power-mp3", action="store_true",
                    help="leave row 0 short (power short press) unchanged")
    ap.add_argument("--keep-repeat", action="store_true",
                    help="keep repeat button: row 3 short = original (0x81 replay); row 3 long = 0xFF "
                         "except mode column 5 = 0xE6 (quiz escape @0x40fd8d, not BT pairing)")
    ap.add_argument("--no-fix-header", action="store_true",
                    help="do not recompute header dword 0xB0 (byte sum)")
    ap.add_argument("--force", action="store_true",
                    help="skip md5 / original-content checks")
    a = ap.parse_args()

    if not 0 <= a.volume <= 15:
        sys.exit("ERROR: --volume must be 0..15")
    if a.volume_mask is not None:
        if not 0 < a.volume_mask <= 0xFFFF:
            sys.exit("ERROR: --volume-mask must be 0001..FFFF")
        if not (a.volume_mask >> a.volume) & 1:
            print("WARNING: mask 0x%04X does not include power-on level %d "
                  "(power-on ignores the mask; OID volume codes then jump to other levels)"
                  % (a.volume_mask, a.volume))

    if a.input == a.output:
        sys.exit("refusing to overwrite input")
    orig = open(a.input, "rb").read()
    md5 = hashlib.md5(orig).hexdigest()
    print("input : %s\nmd5   : %s" % (a.input, md5))
    if md5 != EXPECTED_MD5:
        if not a.force:
            sys.exit("ERROR: md5 mismatch (expected %s); use --force to override" % EXPECTED_MD5)
        print("WARNING: md5 mismatch, continuing because of --force")

    b3 = struct.unpack_from("<I", orig, HDR_3BIN_PTR)[0]
    base3 = (b3 - FW_BASE) * 2
    tbl = base3 + TABLE_REL
    cfg = base3 + 0x30200
    print("3.bin @ word 0x%06x (file 0x%06X); table @ 0x%06X, config @ 0x%06X"
          % (b3, base3, tbl, cfg))
    if tbl != 0x30CA00 and not a.force:
        sys.exit("ERROR: unexpected table offset")
    # one-time pad 3bin 0..0x10000, xored oid2fw table 0x10000..0x30000
    assert tbl >= base3 + 0x30000, "table inside xored region"

    hdr_old = struct.unpack_from("<I", orig, HDR_SUM)[0]
    hdr_calc = byte_sum_excl_hdr(orig)
    print("hdr 0xB0 = 0x%08X, byte-sum(file excl. 0xB0..B3) = 0x%08X -> %s"
          % (hdr_old, hdr_calc, "match" if hdr_old == hdr_calc else "MISMATCH"))

    ok, poff, pend = pram_checksum_ok(orig)
    print("PRAM image file 0x%06X..0x%06X checksum: %s" % (poff, pend, "ok" if ok else "MISMATCH"))
    if not (pend <= tbl or poff >= cfg + 16):
        sys.exit("ERROR: patched area overlaps PRAM image")

    for i, (s, l) in enumerate(EXPECTED):
        cur = list(orig[tbl + i * ROWLEN: tbl + (i + 1) * ROWLEN])
        if cur != s + l:
            msg = "row %d differs from expected original" % i
            if not a.force:
                sys.exit("ERROR: " + msg + " (use --force)")
            print("WARNING: " + msg)
    if orig[cfg:cfg + 16] != EXPECTED_CFG:
        msg = "config 3bin/30200 differs from expected original"
        if not a.force:
            sys.exit("ERROR: " + msg + " (use --force)")
        print("WARNING: " + msg)

    dump(orig, tbl, cfg, "\nBEFORE:")

    buf = bytearray(orig)
    for i in (1, 2, 3):
        buf[tbl + i * ROWLEN: tbl + (i + 1) * ROWLEN] = b"\xff" * ROWLEN
    if a.keep_repeat:
        r3 = tbl + 3 * ROWLEN
        buf[r3: r3 + 16] = orig[r3: r3 + 16]          # short: original 0x81 replay
        buf[r3 + 16 + 5] = 0xE6                       # long, column 5: quiz escape
    if not a.keep_power_mp3:
        buf[tbl: tbl + 16] = b"\xff" * 16
    # row 0 long (tbl+16..tbl+32) intentionally untouched (0x20 = power off)
    buf[cfg + 7] = a.volume
    if a.volume_mask is not None:
        struct.pack_into("<H", buf, cfg + 8, a.volume_mask)

    if not a.no_fix_header:
        struct.pack_into("<I", buf, HDR_SUM, byte_sum_excl_hdr(buf))

    dump(buf, tbl, cfg, "\nAFTER:")

    changed = [i for i in range(len(orig)) if orig[i] != buf[i]]
    allowed_tbl = range(tbl, tbl + ROWS * ROWLEN)
    allowed_cfg = range(cfg + 7, cfg + 10)
    allowed_hdr = range(HDR_SUM, HDR_SUM + 4)
    bad = [i for i in changed
           if i not in allowed_tbl and i not in allowed_cfg and i not in allowed_hdr]
    assert not bad, "unexpected changes at %s" % [hex(x) for x in bad]
    assert len(buf) == len(orig)
    assert buf[tbl + 16: tbl + 32] == orig[tbl + 16: tbl + 32], "power long changed!"
    assert buf[tbl + 4 * ROWLEN: tbl + 8 * ROWLEN] == orig[tbl + 4 * ROWLEN: tbl + 8 * ROWLEN]
    for i in ((1, 2) if a.keep_repeat else (1, 2, 3)):
        assert buf[tbl + i * ROWLEN: tbl + (i + 1) * ROWLEN] == b"\xff" * ROWLEN
    if a.keep_repeat:
        r3 = tbl + 3 * ROWLEN
        assert buf[r3: r3 + 16] == orig[r3: r3 + 16]
        exp_long = bytearray(b"\xff" * 16); exp_long[5] = 0xE6
        assert buf[r3 + 16: r3 + 32] == exp_long
    assert buf[cfg + 7] == a.volume
    if a.volume_mask is None:
        assert buf[cfg + 8:cfg + 10] == orig[cfg + 8:cfg + 10]
    ok2, _, _ = pram_checksum_ok(buf)
    assert ok2 == ok, "PRAM checksum state changed"
    if not a.no_fix_header:
        assert struct.unpack_from("<I", buf, HDR_SUM)[0] == byte_sum_excl_hdr(buf)

    print("\nchanged bytes: %d" % len(changed))
    for i in changed:
        if i in allowed_tbl:
            r = (i - tbl) // ROWLEN
            c = (i - tbl) % ROWLEN
            where = "row %d (%s) %s mode %d" % (r, NAMES[r], "short" if c < 16 else "long", c % 16)
        elif i in allowed_cfg:
            where = {7: "3bin/30207 power-on volume", 8: "3bin/30208 volume mask lo",
                     9: "3bin/30209 volume mask hi"}[i - cfg]
        else:
            where = "header dword 0xB0 (byte sum) byte %d" % (i - HDR_SUM)
        print("  0x%06X: %02x -> %02x   %s" % (i, orig[i], buf[i], where))
    print("hdr 0xB0: 0x%08X -> 0x%08X" % (hdr_old, struct.unpack_from("<I", buf, HDR_SUM)[0]))

    with open(a.output, "wb") as f:
        f.write(buf)
    print("\nwritten: %s  md5 %s" % (a.output, hashlib.md5(buf).hexdigest()))


if __name__ == "__main__":
    main()
