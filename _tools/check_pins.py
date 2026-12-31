#!/usr/bin/env python3
"""
Check _data/pins.yml (the pin reference behind docs/appendix/pins.md) against the Marlin source.

  python3 _tools/check_pins.py --marlin ../MarlinFirmware [--ref upstream/bugfix-2.1.x] [--list]

The firmware inventory is the union of
  - every pin the firmware's own pin report list (src/pins/pinsDebug_list.h) names,
  - every *_PIN that a board pins file defines and code outside src/pins/ reads, and
  - every *_PIN that Configuration.h / Configuration_adv.h lists.
Names the data file does not cover, and names the data file lists that the firmware never mentions, are
reported. Exit status is 1 if either list is non-empty.
"""
import argparse, io, itertools, os, re, subprocess, sys, tarfile
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parent.parent / '_data' / 'pins.yml'

# Board-file connector and bus names that are not functions: expansion headers, FSMC data lines, port names.
JUNK = re.compile(r'^(EXP\d|FPC\d|FSMC_\d|SPI\d_\d|H2_|LCD_[RGB]\d|DIO\d|AIO\d|PL\d|P[A-K]\d|D\d+$|__|ENET_|'
                  r'EXT_AUX|BOARD_SPI|BOARD_USART|MOSFET_[A-F]|UI\d|TC\d|PWM_\d|TOOL_\d|UART\d|SPARE_IO|UNUSED_PWM|REF_CLK|'
                  r'AVR_|MISO$|MOSI$|SCK$|SCL$|SDA$|MOSI_PIN|MISO_PIN|SCK_PIN|SS_PIN|SPI_|YHCB|INT_|EEPROM_|X_ATT|[A-Z]_ATT|E\d_ATT)')


def expand(s):
    m = re.search(r'\{([^{}]*)\}', s)
    if not m:
        return [s]
    out = []
    for alt in m.group(1).split(','):
        r = re.fullmatch(r'([A-Za-z_]*)(\d+)\.\.([A-Za-z_]*)(\d+)', alt)
        alts = [f'{r.group(1)}{i}' for i in range(int(r.group(2)), int(r.group(4)) + 1)] if r else [alt]
        for a in alts:
            out += expand(s[:m.start()] + a + s[m.end():])
    return out


def load_tree(marlin, ref):
    raw = subprocess.run(['git', '-C', marlin, 'archive', ref, 'Marlin/src', 'Marlin/Configuration.h',
                          'Marlin/Configuration_adv.h'], check=True, capture_output=True).stdout
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
        for m in tf:
            if m.isfile() and m.name.endswith(('.h', '.cpp', '.c', '.ino')):
                files[m.name[len('Marlin/'):]] = (tf.extractfile(m) or io.BytesIO()).read().decode('utf-8', 'replace')
    return files


def inventory(files):
    dbg = files['src/pins/pinsDebug_list.h']
    listed = set(re.findall(r'REPORT_NAME_(?:DIGITAL|ANALOG)\(\s*__LINE__\s*,\s*(\w+)\s*\)', dbg))
    defined, used = set(), set()
    cfg = set()
    for path, text in files.items():
        if path.startswith('src/pins/') and not path.endswith('pinsDebug_list.h'):
            defined |= set(re.findall(r'^\s*#\s*(?:define|undef)\s+(\w+_PIN)\b', text, re.M))
        elif path.startswith('Configuration'):
            cfg |= set(re.findall(r'^\s*(?://\s*)?#\s*define\s+(\w+_PIN)\b', text, re.M))
        elif not path.startswith('src/pins/'):
            used |= set(re.findall(r'\b([A-Z][A-Z0-9_]*_PIN)\b', text))
            used |= {n + '_PIN' for n in re.findall(r'PIN_EXISTS\((\w+?)[,)]', text)}
    # The report list names pins both with and without the _PIN suffix; use the form the firmware defines.
    everything = defined | cfg | used
    listed = {n if n.endswith('_PIN') or n + '_PIN' not in everything else n + '_PIN' for n in listed}
    inv = (defined & used) | cfg | listed
    return {n for n in inv if not JUNK.match(n)}, defined | cfg | {n for n in used}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--marlin', default='../MarlinFirmware')
    ap.add_argument('--ref', default='upstream/bugfix-2.1.x')
    ap.add_argument('--list', action='store_true', help='print the uncovered names')
    a = ap.parse_args()

    spec = yaml.safe_load(DATA.read_text())
    documented, entries = {}, []
    for g in spec['groups']:
        for p in g['pins']:
            names = expand(p['names'])
            entries.append(names)
            for n in names:
                documented.setdefault(n, g['id'])
    ignore = set(spec.get('ignore') or [])
    ignore |= {i + '_PIN' for i in ignore}

    files = load_tree(a.marlin, a.ref)
    inv, known = inventory(files)
    mentioned = known | {m for t in files.values() for m in re.findall(r'\b([A-Z][A-Z0-9_]+)\b', t)}

    missing = sorted(n for n in inv if n not in documented and n not in ignore)
    # Some names are built by macros (FIL_MOTION##n##_PIN), so an entry only fails if none of its names appear.
    unknown = sorted(n for names in entries if not any(n in mentioned for n in names) for n in names)
    print(f'{len(inv)} pins in the firmware inventory; {len(documented)} documented names in {len(spec["groups"])} groups')
    if missing:
        print(f'\n{len(missing)} pins not in _data/pins.yml:')
        print(' '.join(missing) if a.list else ' '.join(missing[:40]) + (' ...' if len(missing) > 40 else ''))
    if unknown:
        print(f'\n{len(unknown)} documented names the firmware never mentions:')
        print(' '.join(unknown))
    print('\nok' if not (missing or unknown) else '\nFAILED')
    return 1 if (missing or unknown) else 0


if __name__ == '__main__':
    sys.exit(main())
