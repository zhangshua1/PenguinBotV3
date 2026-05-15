#!/usr/bin/env python3
"""
PenguinBot V3 — KiCad 10 Schematic Generator (v2)

Generates a complete schematic in KiCad 10 format (version 20250114).
Parses KiCad symbol libraries to extract pin/geometry data, then builds
clean lib_symbols entries and places all components with wiring.

Usage:
    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_sch.py
"""

import re, os, uuid as _uuid

SYMBOL_LIB_DIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

_uuid_ns = _uuid.uuid4()

def uid(tag):
    return str(_uuid.uuid5(_uuid_ns, tag))

PROJECT_UUID = "e7a3b1c2-d4e5-f6a7-b8c9-d0e1f2a3b4c5"

# ═══════════════════════════════════════════════════════════════
# LIBRARY PARSER — extract symbols from .kicad_sym files
# ═══════════════════════════════════════════════════════════════

def parse_symbols(filepath):
    """Parse a .kicad_sym file and return {name: raw_body}."""
    with open(filepath) as f:
        text = f.read()
    syms = {}
    pos = 0
    while True:
        m = re.search(r'^\s*\(symbol\s+"([^"]+)"', text[pos:], re.MULTILINE)
        if not m: break
        name = m.group(1)
        start = pos + m.start()
        i, d = start, 0
        while i < len(text):
            if text[i] == '(': d += 1
            elif text[i] == ')':
                d -= 1
                if d == 0:
                    syms[name] = text[start:i+1]
                    pos = i + 1
                    break
            i += 1
        else:
            break
    return syms

# Cache
_lib_cache = {}

def get_symbol(lib_file, sym_name):
    k = (lib_file, sym_name)
    if k not in _lib_cache:
        if lib_file not in _lib_cache:
            _lib_cache[lib_file] = parse_symbols(os.path.join(SYMBOL_LIB_DIR, lib_file))
        _lib_cache[k] = _lib_cache[lib_file].get(sym_name, "")
    return _lib_cache[k]

def strip_lib_props(body):
    """Remove library-only properties from a symbol body for use in schematic lib_symbols."""
    # Remove (show_name ...), (do_not_autoplace ...), (in_pos_files ...),
    # (duplicate_pin_numbers_are_jumpers ...), (pin_numbers (hide ...))
    body = re.sub(r'\s*\(show_name\s+(yes|no)\)', '', body)
    body = re.sub(r'\s*\(do_not_autoplace\s+(yes|no)\)', '', body)
    body = re.sub(r'\s*\(in_pos_files\s+(yes|no)\)', '', body)
    body = re.sub(r'\s*\(duplicate_pin_numbers_are_jumpers\s+(yes|no)\)', '', body)
    body = re.sub(r'\s*\(pin_numbers\s*\(hide\s+(yes|no)\)\s*\)', '', body)
    return body

# ═══════════════════════════════════════════════════════════════
# SIMPLE BUILT-IN SYMBOLS (don't need library files)
# ═══════════════════════════════════════════════════════════════

def sym_r():
    return '''    (symbol "Device:R"
      (pin_names (offset 1.016) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "R" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "R" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "R_1_1"
        (rectangle (start -2.54 0.635) (end 2.54 -0.635) (stroke (width 0.254) (type default)) (fill (type none)))
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_c():
    return '''    (symbol "Device:C"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "C" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
      (property "Value" "C" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "C_1_1"
        (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))
        (polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))
        (pin passive line (at 0 5.08 270) (length 1.27) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 0 -5.08 90) (length 1.27) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_l():
    return '''    (symbol "Device:L"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "L" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
      (property "Value" "L" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "L_1_1"
        (polyline (pts (xy -2.54 0) (xy -1.778 0)) (stroke (width 0) (type default)) (fill (type none)))
        (arc (start -1.778 0) (mid -0.842 -0.932) (end -0.842 -0.932) (stroke (width 0) (type default)) (fill (type none)))
        (arc (start -0.842 -0.932) (mid 0.1016 -1.27) (end 0.1016 -1.27) (stroke (width 0) (type default)) (fill (type none)))
        (arc (start 0.1016 -1.27) (mid 1.016 -0.932) (end 1.016 -0.932) (stroke (width 0) (type default)) (fill (type none)))
        (arc (start 1.016 -0.932) (mid 2.032 0) (end 2.032 0) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 2.032 0) (xy 2.54 0)) (stroke (width 0) (type default)) (fill (type none)))
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_diode():
    return '''    (symbol "Device:D"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "D" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "D" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "D_1_1"
        (polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 1.016 -1.778) (xy 1.016 1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.016 -1.778) (xy -1.016 1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 1.016 0) (xy -1.524 -1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.524 1.778) (xy 1.016 0)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.016 0) (xy -1.524 -1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.524 1.778) (xy -1.016 0)) (stroke (width 0) (type default)) (fill (type none)))
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_schottky():
    return '''    (symbol "Device:D_Schottky"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "D" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "D_Schottky" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "D_Schottky_1_1"
        (polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 1.016 -1.778) (xy 1.016 1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.016 -1.778) (xy -1.016 1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 1.016 0) (xy -1.524 -1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.524 1.778) (xy 1.016 0)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.016 0) (xy -1.524 -1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.524 1.778) (xy -1.016 0)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 1.524 -1.016) (xy 1.524 -1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 2.286 -1.016) (xy 2.286 -1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_led():
    return '''    (symbol "Device:LED"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "D" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "LED" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "LED_1_1"
        (polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy 1.016 -1.778) (xy 1.016 1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.016 1.778) (xy 1.016 0) (xy -1.016 -1.778) (xy -1.016 1.778)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -2.032 -2.286) (xy -0.889 -3.048)) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -1.397 -2.286) (xy -0.254 -3.048)) (stroke (width 0) (type default)) (fill (type none)))
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_fuse():
    return '''    (symbol "Device:Fuse"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "F" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Fuse" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "Fuse_1_1"
        (rectangle (start -2.54 1.27) (end 2.54 -1.27) (stroke (width 0.254) (type default)) (fill (type background)))
        (polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0) (type default)) (fill (type none)))
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_crystal():
    return '''    (symbol "Device:Crystal"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "Y" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Crystal" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "Crystal_1_1"
        (rectangle (start -3.048 1.27) (end -1.524 -1.27) (stroke (width 0.254) (type default)) (fill (type background)))
        (rectangle (start 1.524 1.27) (end 3.048 -1.27) (stroke (width 0.254) (type default)) (fill (type background)))
        (rectangle (start -1.524 1.905) (end 1.524 -1.905) (stroke (width 0.254) (type default)) (fill (type background)))
        (pin passive line (at -5.08 0 0) (length 2.032) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 2.032) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_conn_2p():
    return '''    (symbol "Connector_Generic:Conn_01x02"
      (pin_names (offset 1.016) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "J" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Conn_01x02" (at 0 -5.08 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "Conn_01x02_1_1"
        (rectangle (start -1.27 1.27) (end 1.27 -3.81) (stroke (width 0.254) (type default)) (fill (type background)))
        (pin passive line (at -5.08 0 0) (length 3.81) (name "Pin_1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -5.08 -2.54 0) (length 3.81) (name "Pin_2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_conn_4p():
    return '''    (symbol "Connector_Generic:Conn_01x04"
      (pin_names (offset 1.016) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "J" (at 0 5.08 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Conn_01x04" (at 0 -7.62 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "Conn_01x04_1_1"
        (rectangle (start -1.27 3.81) (end 1.27 -6.35) (stroke (width 0.254) (type default)) (fill (type background)))
        (pin passive line (at -5.08 2.54 0) (length 3.81) (name "Pin_1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -5.08 0 0) (length 3.81) (name "Pin_2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -5.08 -2.54 0) (length 3.81) (name "Pin_3" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -5.08 -5.08 0) (length 3.81) (name "Pin_4" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_gnd():
    return '''    (symbol "power:GND"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "#PWR" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (property "Value" "GND" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (symbol "GND_1_1"
        (pin power_in line (at 0 0 270) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_pwr(name):
    return f'''    (symbol "power:{name}"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "#PWR" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (property "Value" "{name}" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (symbol "{name}_1_1"
        (pin power_in line (at 0 0 270) (length 2.54) (name "{name}" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      )
    )'''

def sym_sw_spst():
    return '''    (symbol "Switch:SW_SPST"
      (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "SW" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "SW_SPST" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol "SW_SPST_1_1"
        (circle (center -3.556 0) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))
        (polyline (pts (xy -3.048 0) (xy 3.048 -1.524)) (stroke (width 0) (type default)) (fill (type none)))
        (circle (center 3.556 0) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))
        (pin passive line (at -5.08 0 0) (length 1.524) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 1.524) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )'''

# ═══════════════════════════════════════════════════════════════
# PLACEMENT HELPERS
# ═══════════════════════════════════════════════════════════════

out_lines = []
_pwr_cnt = [0]
_junctions = []
_wires = []
_labels = []

def next_pwr():
    _pwr_cnt[0] += 1
    return f"#PWR{_pwr_cnt[0]:04d}"

def place(lib_id, ref, val, x, y, rot, unit, footp, pins, tag="", dnp="no"):
    """Place a symbol. pins is {pin_num: uuid_or_none}. Auto-generates UUIDs if None."""
    u = uid(f"s_{tag}_{ref}")
    out_lines.append(f'  (symbol (lib_id "{lib_id}") (at {x} {y} {rot})')
    out_lines.append(f'    (unit {unit})')
    out_lines.append(f'    (exclude_from_sim no)')
    out_lines.append(f'    (in_bom yes) (on_board yes) (dnp {dnp})')
    out_lines.append(f'    (uuid "{u}")')
    out_lines.append(f'    (property "Reference" "{ref}" (at {x} {y-2.54} 0) (effects (font (size 1.27 1.27))))')
    out_lines.append(f'    (property "Value" "{val}" (at {x} {y+2.54} 0) (effects (font (size 1.27 1.27))))')
    if footp:
        out_lines.append(f'    (property "Footprint" "{footp}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    else:
        out_lines.append(f'    (property "Footprint" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    for pn, pu in pins.items():
        out_lines.append(f'    (pin "{pn}" (uuid "{pu}"))')
    out_lines.append(f'    (instances (project "penguinbot_v3" (path "/{PROJECT_UUID}" (reference "{ref}") (unit {unit}))))')
    out_lines.append(f'  )')

def place_pwr(lib_id, x, y, rot=0, tag=""):
    ref = next_pwr()
    val_map = {"power:GND": "GND", "power:+3.3V": "+3.3V", "power:+5V": "+5V",
               "power:+BATT": "+BATT", "power:VCC": "VCC"}
    val = val_map.get(lib_id, "PWR")
    u = uid(f"s_pwr_{ref}")
    out_lines.append(f'  (symbol (lib_id "{lib_id}") (at {x} {y} {rot})')
    out_lines.append(f'    (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
    out_lines.append(f'    (uuid "{u}")')
    out_lines.append(f'    (property "Reference" "{ref}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out_lines.append(f'    (property "Value" "{val}" (at {x} {y-2.54} 0) (effects (font (size 1.27 1.27))))')
    out_lines.append(f'    (property "Footprint" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    out_lines.append(f'    (pin "1" (uuid "{uid(f"p_{ref}")}"))')
    out_lines.append(f'    (instances (project "penguinbot_v3" (path "/{PROJECT_UUID}" (reference "{ref}") (unit 1))))')
    out_lines.append(f'  )')

def W(x1, y1, x2, y2, t=""):
    _wires.append(f'  (wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) (type solid)) (uuid "{uid(f"w_{t}")}"))')

def J(x, y, t=""):
    _junctions.append(f'  (junction (at {x} {y}) (diameter 1.016) (color 0 0 0 0) (uuid "{uid(f"j_{t}")}"))')

def L(text, x, y, rot=0, t=""):
    j = "left bottom" if rot == 0 else "right bottom"
    _labels.append(f'  (label "{text}" (at {x} {y} {rot}) (effects (font (size 1.27 1.27)) (justify {j})) (uuid "{uid(f"l_{t}")}"))')

# ═══════════════════════════════════════════════════════════════
# MAIN GENERATOR
# ═══════════════════════════════════════════════════════════════

def generate():
    global out_lines, _wires, _junctions, _labels
    out_lines = []
    _wires = []
    _junctions = []
    _labels = []
    _pwr_cnt[0] = 0

    # ── HEADER ──
    out_lines.append(f'''(kicad_sch
  (version 20250114)
  (generator "eeschema")
  (generator_version "10.0")
  (uuid "{PROJECT_UUID}")
  (paper "A3")
  (title_block
    (title "PenguinBot V3 - Custom PCB")
    (date "2026-05-15")
    (rev "1.0")
    (company "PenguinBot Project")
    (comment 1 "ESP32-S3 + TB6612FNG + PCA9685 + ICM-42688-P")
    (comment 2 "VL53L4CD TOF x2 + OV2640 Camera + USB-C + BLE")
  )''')

    # ── LIB_SYMBOLS ──
    out_lines.append('  (lib_symbols')

    # Simple symbols
    out_lines.append(sym_r())
    out_lines.append(sym_c())
    out_lines.append(sym_l())
    out_lines.append(sym_diode())
    out_lines.append(sym_schottky())
    out_lines.append(sym_led())
    out_lines.append(sym_fuse())
    out_lines.append(sym_crystal())
    out_lines.append(sym_conn_2p())
    out_lines.append(sym_conn_4p())
    out_lines.append(sym_gnd())
    out_lines.append(sym_pwr("+3.3V"))
    out_lines.append(sym_pwr("+5V"))
    out_lines.append(sym_pwr("+BATT"))
    out_lines.append(sym_sw_spst())

    # Complex symbols from libraries (cleaned)
    complex_syms = [
        ("MCU_Espressif.kicad_sym", "ESP32-S3"),
        ("Driver_Motor.kicad_sym", "TB6612FNG"),
        ("Driver_LED.kicad_sym", "PCA9685PW"),
        ("Regulator_Switching.kicad_sym", "LMR10510XMF"),
        ("Regulator_Linear.kicad_sym", "AMS1117-3.3"),
        ("Connector.kicad_sym", "USB_C_Receptacle"),
        ("Connector_Generic.kicad_sym", "Conn_01x24"),
        ("LED.kicad_sym", "WS2812B"),
        ("Sensor_Distance.kicad_sym", "VL53L0CXV0DH1"),
        ("Sensor_Motion.kicad_sym", "BMI160"),
        ("Switch.kicad_sym", "SW_SPDT"),
    ]
    for lib, name in complex_syms:
        body = get_symbol(lib, name)
        if body:
            out_lines.append("    " + strip_lib_props(body).strip())
        else:
            print(f"  WARNING: {lib}:{name} not found!")

    out_lines.append('  )')

    # ── SYMBOLS PLACEMENT ──
    # Layout coordinates on A3 landscape (420x297 mm):
    # Power section:     x 15-80,   y 200-280
    # MCU:               x 90-180,  y 100-250
    # Motor Driver:      x 220-290, y 200-280
    # PWM/Servo:         x 220-290, y 100-180
    # USB/Connectors:    x 15-80,   y 150-200
    # Sensors (IMU/TOF): x 15-80,   y 40-140
    # Camera:            x 100-180, y 40-90
    # Misc (LEDs/Crystals): scattered

    pin = lambda ref, n: uid(f"p_{ref}_{n}")

    # ═══ POWER SECTION ═══
    # BT1: Battery
    place("power:+BATT", "BT1", "2S LiPo 7.4V 1500mAh", 20, 270, 0, 1, "",
          {"1": pin("BT1",1), "2": pin("BT1",2)}, "BT1")
    place_pwr("power:GND", 20, 280)

    # F1: PTC Fuse
    place("Device:Fuse", "F1", "2A PTC 1812", 35, 270, 0, 1, "Resistor_SMD:R_1812",
          {"1": pin("F1",1), "2": pin("F1",2)}, "F1")

    # D1: Schottky reverse protection
    place("Device:D_Schottky", "D1", "SS34 3A/40V", 50, 270, 0, 1, "Diode_SMD:D_SMA",
          {"1": pin("D1",1), "2": pin("D1",2)}, "D1")

    # SW2: Power switch
    place("Switch:SW_SPDT", "SW2", "Power ON/OFF", 65, 270, 0, 1, "",
          {"1": pin("SW2",1), "2": pin("SW2",2), "3": pin("SW2",3)}, "SW2")

    # U5A: 5V Buck SY8089
    place("Regulator_Switching:LMR10510XMF", "U5A", "SY8089 5V 2A", 80, 275, 0, 1,
          "Package_TO_SOT_SMD:SOT-23-5",
          {"1": pin("U5A",1),"2": pin("U5A",2),"3": pin("U5A",3),"4": pin("U5A",4),"5": pin("U5A",5)}, "U5A")

    # U5B: 3.3V Buck SY8089
    place("Regulator_Switching:LMR10510XMF", "U5B", "SY8089 3.3V 2A", 80, 245, 0, 1,
          "Package_TO_SOT_SMD:SOT-23-5",
          {"1": pin("U5B",1),"2": pin("U5B",2),"3": pin("U5B",3),"4": pin("U5B",4),"5": pin("U5B",5)}, "U5B")

    # U6: AMS1117-3.3 LDO for camera
    place("Regulator_Linear:AMS1117-3.3", "U6", "AMS1117-3.3 LDO Cam", 100, 230, 0, 1,
          "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
          {"1": pin("U6",1), "2": pin("U6",2), "3": pin("U6",3)}, "U6")

    # L1, L2: Inductors for bucks
    place("Device:L", "L1", "4.7uH 2.5A CD54", 87, 285, 90, 1,
          "Inductor_SMD:L_CD54_5.2x5.8mm", {"1": pin("L1",1), "2": pin("L1",2)}, "L1")
    place("Device:L", "L2", "4.7uH 2.5A CD54", 87, 255, 90, 1,
          "Inductor_SMD:L_CD54_5.2x5.8mm", {"1": pin("L2",1), "2": pin("L2",2)}, "L2")

    # Power capacitors
    caps_pwr = [
        ("C1", "10uF", 33, 283, "Capacitor_SMD:C_0805_2012Metric"),
        ("C2", "10uF", 40, 283, "Capacitor_SMD:C_0805_2012Metric"),
        ("C3", "10uF", 75, 285, "Capacitor_SMD:C_0805_2012Metric"),
        ("C4", "10uF", 75, 255, "Capacitor_SMD:C_0805_2012Metric"),
        ("C5", "10uF", 95, 235, "Capacitor_SMD:C_0805_2012Metric"),
        ("C6", "100nF", 70, 288, "Capacitor_SMD:C_0603_1608Metric"),
        ("C7", "100nF", 70, 248, "Capacitor_SMD:C_0603_1608Metric"),
        ("C8", "100nF", 105, 242, "Capacitor_SMD:C_0603_1608Metric"),
        ("C9", "100nF", 105, 235, "Capacitor_SMD:C_0603_1608Metric"),
        ("C12", "4.7uF", 78, 290, "Capacitor_SMD:C_0603_1608Metric"),
        ("C13", "4.7uF", 78, 250, "Capacitor_SMD:C_0603_1608Metric"),
        ("C14", "1uF", 108, 242, "Capacitor_SMD:C_0402_1005Metric"),
        ("C15", "1uF", 108, 235, "Capacitor_SMD:C_0402_1005Metric"),
    ]
    for ref, val, cx, cy, fp in caps_pwr:
        place("Device:C", ref, val, cx, cy, 0, 1, fp, {"1": pin(ref,1), "2": pin(ref,2)}, ref)

    # LED2: Green power good, LED3: Red charging
    place("Device:LED", "LED2", "Green PWR OK", 62, 280, 0, 1, "LED_SMD:LED_0603_1608Metric",
          {"1": pin("LED2",1), "2": pin("LED2",2)}, "LED2")
    place("Device:LED", "LED3", "Red CHG", 62, 248, 0, 1, "LED_SMD:LED_0603_1608Metric",
          {"1": pin("LED3",1), "2": pin("LED3",2)}, "LED3")

    # R8, R9: LED current limiting
    place("Device:R", "R8", "1k", 56, 280, 0, 1, "Resistor_SMD:R_0603_1608Metric",
          {"1": pin("R8",1), "2": pin("R8",2)}, "R8")
    place("Device:R", "R9", "1k", 56, 248, 0, 1, "Resistor_SMD:R_0603_1608Metric",
          {"1": pin("R9",1), "2": pin("R9",2)}, "R9")

    # Power GNDs
    for (gx, gy, gt) in [(60, 288,"g1"),(70, 290,"g2"),(80, 290,"g3"),(80, 242,"g4"),
                          (95, 240,"g5"),(110, 242,"g6"),(110, 232,"g7"),(33, 290,"g8")]:
        place_pwr("power:GND", gx, gy, 0, gt)

    # ═══ MCU (ESP32-S3) ═══
    mcu_x, mcu_y = 140, 200
    esp32_pins = {str(i): pin("U1",i) for i in range(1, 40)}
    place("MCU_Espressif:ESP32-S3", "U1", "ESP32-S3-WROOM-1-N16R8", mcu_x, mcu_y, 0, 1,
          "RF_Module:ESP32-S3-WROOM-1", esp32_pins, "U1")

    # X1, X2: Crystals
    place("Device:Crystal", "X1", "40MHz", mcu_x-16, mcu_y+35, 0, 1,
          "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", {"1": pin("X1",1), "2": pin("X1",2)}, "X1")
    place("Device:Crystal", "X2", "32.768kHz", mcu_x-16, mcu_y+28, 0, 1,
          "Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm", {"1": pin("X2",1), "2": pin("X2",2)}, "X2")

    # C10, C11: Crystal load caps
    place("Device:C", "C10", "22pF", mcu_x-10, mcu_y+40, 0, 1, "Capacitor_SMD:C_0402_1005Metric",
          {"1": pin("C10",1), "2": pin("C10",2)}, "C10")
    place("Device:C", "C11", "22pF", mcu_x-10, mcu_y+28, 0, 1, "Capacitor_SMD:C_0402_1005Metric",
          {"1": pin("C11",1), "2": pin("C11",2)}, "C11")

    # SW1: BOOT button
    place("Switch:SW_SPST", "SW1", "BOOT", mcu_x+22, mcu_y+32, 0, 1, "",
          {"1": pin("SW1",1), "2": pin("SW1",2)}, "SW1")

    # R15, R16: I2C pull-ups
    place("Device:R", "R15", "1k I2C SDA", mcu_x-26, mcu_y-10, 0, 1, "Resistor_SMD:R_0603_1608Metric",
          {"1": pin("R15",1), "2": pin("R15",2)}, "R15")
    place("Device:R", "R16", "1k I2C SCL", mcu_x-26, mcu_y-15, 0, 1, "Resistor_SMD:R_0603_1608Metric",
          {"1": pin("R16",1), "2": pin("R16",2)}, "R16")

    # MCU decoupling
    place("Device:C", "C_MCU1", "100nF", mcu_x+20, mcu_y+20, 0, 1, "Capacitor_SMD:C_0603_1608Metric",
          {"1": pin("CMCU1",1), "2": pin("CMCU1",2)}, "CMCU1")
    place("Device:C", "C_MCU2", "10uF", mcu_x+20, mcu_y+15, 0, 1, "Capacitor_SMD:C_0805_2012Metric",
          {"1": pin("CMCU2",1), "2": pin("CMCU2",2)}, "CMCU2")

    place_pwr("power:GND", mcu_x-16, mcu_y+44, 0, "g_xtal")
    place_pwr("power:GND", mcu_x+20, mcu_y+24, 0, "g_mcucap")
    place_pwr("power:GND", mcu_x-10, mcu_y+44, 0, "g_cload")
    place_pwr("power:+3.3V", mcu_x-24, mcu_y-6, 0, "v33_i2c")

    # ═══ MOTOR DRIVER (TB6612FNG) ═══
    mot_x, mot_y = 250, 265
    tb_pins = {str(i): pin("U2",i) for i in range(1, 25)}
    place("Driver_Motor:TB6612FNG", "U2", "TB6612FNG", mot_x, mot_y, 0, 1,
          "Package_SO:SSOP-24_5.3x8.2mm_P0.65mm", tb_pins, "U2")

    # Motor connectors
    for ji, (ref, jv, dy) in enumerate([("J2","Motor L",20),("J3","Motor R",13),
                                         ("J4","Encoder L",6),("J5","Encoder R",-1)]):
        place("Connector_Generic:Conn_01x02", ref, jv, mot_x-28, mot_y+dy, 0, 1,
              "Connector_JST:JST_XH_B2B-XH-A_02XH", {"1":pin(ref,1),"2":pin(ref,2)}, ref)

    # Motor bypass caps
    place("Device:C", "C_MOT1", "100nF", mot_x+22, mot_y+18, 0, 1, "Capacitor_SMD:C_0603_1608Metric",
          {"1": pin("CMOT1",1), "2": pin("CMOT1",2)}, "CMOT1")
    place("Device:C", "C_MOT2", "10uF", mot_x+22, mot_y+13, 0, 1, "Capacitor_SMD:C_0805_2012Metric",
          {"1": pin("CMOT2",1), "2": pin("CMOT2",2)}, "CMOT2")

    # D2: flyback diode
    place("Device:D", "D2", "1N4148WS", mot_x+14, mot_y+18, 0, 1, "Diode_SMD:D_SOD-323",
          {"1": pin("D2",1), "2": pin("D2",2)}, "D2")

    place_pwr("power:GND", mot_x+22, mot_y+22, 0, "g_mot")
    place_pwr("power:GND", mot_x-28, mot_y+22, 0, "g_mcon")
    place_pwr("power:+5V", mot_x+12, mot_y+24, 0, "v5_motlog")

    # ═══ PWM/SERVO (PCA9685) ═══
    pwm_x, pwm_y = 250, 150
    pca_pins = {str(i): pin("U3",i) for i in range(1, 29)}
    place("Driver_LED:PCA9685PW", "U3", "PCA9685PW", pwm_x, pwm_y, 0, 1,
          "Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm", pca_pins, "U3")

    for ji, (ref, jv, dy) in enumerate([("J6","Servo 1",18),("J7","Servo 2",13),
                                         ("J8","Servo 3",8),("J9","Servo 4",3),
                                         ("J10","Servo 5",-2)]):
        place("Connector_Generic:Conn_01x02", ref, jv, pwm_x-28, pwm_y+dy, 0, 1,
              "Connector_JST:JST_XH_B2B-XH-A_02XH", {"1":pin(ref,1),"2":pin(ref,2)}, ref)

    place("Device:C", "C_PWM1", "100nF", pwm_x+22, pwm_y+18, 0, 1, "Capacitor_SMD:C_0603_1608Metric",
          {"1": pin("CPWM1",1), "2": pin("CPWM1",2)}, "CPWM1")
    place_pwr("power:GND", pwm_x+22, pwm_y+22, 0, "g_pwm")
    place_pwr("power:+3.3V", pwm_x+12, pwm_y+22, 0, "v33_pwm")

    # ═══ USB-C CONNECTOR ═══
    usb_x, usb_y = 20, 195
    usb_pins = {str(i): pin("J1",i) for i in range(1, 25)}
    place("Connector:USB_C_Receptacle", "J1", "USB-C 16P SMT", usb_x, usb_y, 0, 1,
          "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P", usb_pins, "J1")

    # R21, R22: USB series resistors
    place("Device:R", "R21", "10Ω USB D+", usb_x+18, usb_y+8, 0, 1, "Resistor_SMD:R_0603_1608Metric",
          {"1": pin("R21",1), "2": pin("R21",2)}, "R21")
    place("Device:R", "R22", "10Ω USB D-", usb_x+18, usb_y+3, 0, 1, "Resistor_SMD:R_0603_1608Metric",
          {"1": pin("R22",1), "2": pin("R22",2)}, "R22")
    place_pwr("power:GND", usb_x, usb_y-18, 0, "g_usb")

    # ═══ POGO PIN CHARGING ═══
    place("Connector_Generic:Conn_01x02", "J13", "Pogo Charge L", 20, 165, 0, 1, "",
          {"1": pin("J13",1), "2": pin("J13",2)}, "J13")
    place("Connector_Generic:Conn_01x02", "J14", "Pogo Charge R", 20, 155, 0, 1, "",
          {"1": pin("J14",1), "2": pin("J14",2)}, "J14")

    # ═══ AUDIO ═══
    place("Connector_Generic:Conn_01x02", "J_SPK", "Speaker", 20, 125, 0, 1,
          "Connector_JST:JST_XH_B2B-XH-A_02XH", {"1":pin("JSPK",1),"2":pin("JSPK",2)}, "JSPK")
    place("Connector_Generic:Conn_01x02", "J_MIC", "Mic", 20, 115, 0, 1,
          "Connector_JST:JST_XH_B2B-XH-A_02XH", {"1":pin("JMIC",1),"2":pin("JMIC",2)}, "JMIC")

    # ═══ SENSORS ═══
    # IMU (ICM-42688-P via BMI160)
    imu_x, imu_y = 20, 75
    imu_pins = {str(i): pin("U4",i) for i in range(1, 15)}
    place("Sensor_Motion:BMI160", "U4", "ICM-42688-P", imu_x, imu_y, 0, 1,
          "Package_LGA:LGA-14_2.5x3mm_P0.5mm", imu_pins, "U4")

    # IMU caps
    place("Device:C", "C_IMU1", "100nF", imu_x+14, imu_y+8, 0, 1, "Capacitor_SMD:C_0603_1608Metric",
          {"1": pin("CIMU1",1), "2": pin("CIMU1",2)}, "CIMU1")
    place("Device:C", "C_IMU2", "1uF", imu_x+14, imu_y+3, 0, 1, "Capacitor_SMD:C_0402_1005Metric",
          {"1": pin("CIMU2",1), "2": pin("CIMU2",2)}, "CIMU2")
    place_pwr("power:GND", imu_x+14, imu_y+12, 0, "g_imu")
    place_pwr("power:+3.3V", imu_x+8, imu_y+12, 0, "v33_imu")

    # TOF sensors (2x VL53L4CD)
    tof_x, tof_y = 20, 135
    for i, (tag, ref, yoff) in enumerate([("TOF1","U_TOF1",0), ("TOF2","U_TOF2",-18)]):
        tof_pins = {str(p): pin(ref,p) for p in range(1, 13)}
        place("Sensor_Distance:VL53L0CXV0DH1", ref, f"VL53L4CD {'Left' if i==0 else 'Right'}",
              tof_x, tof_y+yoff, 0, 1, "", tof_pins, tag)

    # TOF connectors J11, J12
    place("Connector_Generic:Conn_01x04", "J11", "TOF Left", tof_x+22, tof_y+5, 0, 1,
          "Connector_JST:JST_XH_B4B-XH-A_04XH", {str(i):pin("J11",i) for i in range(1,5)}, "J11")
    place("Connector_Generic:Conn_01x04", "J12", "TOF Right", tof_x+22, tof_y-13, 0, 1,
          "Connector_JST:JST_XH_B4B-XH-A_04XH", {str(i):pin("J12",i) for i in range(1,5)}, "J12")

    # ═══ CAMERA FPC ═══
    cam_x, cam_y = 100, 40
    cam_pins = {str(i): pin("J15",i) for i in range(1, 25)}
    place("Connector_Generic:Conn_01x24", "J15", "OV2640 Camera FPC-24", cam_x, cam_y, 0, 1,
          "Connector_FFC-FPC:Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal", cam_pins, "J15")

    # ═══ NEOPIXEL / RGB LED ═══
    neo_x, neo_y = 270, 80
    place("LED:WS2812B", "LED1", "RGB NeoPixel", neo_x, neo_y, 0, 1, "LED_SMD:LED_WS2812B-3535",
          {"1":pin("LED1",1),"2":pin("LED1",2),"3":pin("LED1",3),"4":pin("LED1",4)}, "LED1")
    place("Device:C", "C_NEO", "100nF", neo_x+10, neo_y+4, 0, 1, "Capacitor_SMD:C_0603_1608Metric",
          {"1": pin("CNEO",1), "2": pin("CNEO",2)}, "CNEO")
    place_pwr("power:GND", neo_x+10, neo_y+8, 0, "g_neo")
    place_pwr("power:+5V", neo_x, neo_y+6, 0, "v5_neo")

    # ═══ VBAT SENSE DIVIDER ═══
    place("Device:R", "R17", "100k VBAT SENSE", 255, 125, 0, 1, "Resistor_SMD:R_0603_1608Metric",
          {"1": pin("R17",1), "2": pin("R17",2)}, "R17")
    place("Device:R", "R18", "100k BAT Div", 255, 118, 0, 1, "Resistor_SMD:R_0603_1608Metric",
          {"1": pin("R18",1), "2": pin("R18",2)}, "R18")
    place_pwr("power:GND", 255, 112, 0, "g_vbatdiv")

    # ═══ OTHER RESISTORS (Series termination) ═══
    term_resistors = [
        ("R19", "100Ω TFT", 180, 80), ("R20", "100Ω SPI", 180, 74),
        ("R1", "10k", 90, 180), ("R2", "10k", 90, 175),
        ("R3", "10k", 90, 170), ("R4", "10k", 90, 165),
        ("R5", "10k", 90, 160), ("R6", "10k", 90, 155),
        ("R7", "10k", 90, 150),
        ("R10", "100k", 90, 140), ("R11", "100k", 90, 135),
        ("R12", "100k", 90, 130), ("R13", "100k", 90, 125),
        ("R14", "100k", 90, 120),
    ]
    for ref, val, rx, ry in term_resistors:
        place("Device:R", ref, val, rx, ry, 0, 1, "Resistor_SMD:R_0603_1608Metric",
              {"1": pin(ref,1), "2": pin(ref,2)}, ref)

    # ═══ NET LABELS ═══
    # Power nets
    L("VBAT_7V4", 30, 273, 0, "vbat")
    L("VCC_5V0", 90, 293, 0, "v5")
    L("VCC_3V3", 90, 265, 0, "v33")
    L("CAM_3V3", 105, 232, 0, "cam33")
    L("USB_DP", usb_x+20, usb_y+10, 0, "usb_dp")
    L("USB_DN", usb_x+20, usb_y+5, 0, "usb_dn")
    L("VBAT_SENSE", 255, 130, 0, "vbats")

    # I2C
    L("I2C_SDA", mcu_x-22, mcu_y-8, 0, "i2c_sda")
    L("I2C_SCL", mcu_x-22, mcu_y-13, 0, "i2c_scl")

    # SPI for IMU
    L("SPI3_SCLK", imu_x+18, imu_y+14, 0, "sclk")
    L("SPI3_MOSI", imu_x+18, imu_y+12, 0, "mosi")
    L("SPI3_MISO", imu_x+18, imu_y+10, 0, "miso")
    L("SPI3_CS", imu_x+18, imu_y+8, 0, "cs")
    L("SPI3_INT", imu_x+18, imu_y+6, 0, "int")

    # Motor
    L("MOT_AIN1", mot_x-12, mot_y+23, 180, "ain1")
    L("MOT_AIN2", mot_x-12, mot_y+21, 180, "ain2")
    L("MOT_PWMA", mot_x-12, mot_y+19, 180, "pwma")
    L("MOT_BIN1", mot_x-12, mot_y+17, 180, "bin1")
    L("MOT_BIN2", mot_x-12, mot_y+15, 180, "bin2")
    L("MOT_PWMB", mot_x-12, mot_y+13, 180, "pwmb")
    L("MOT_STBY", mot_x-12, mot_y+11, 180, "stby")

    # Encoder
    L("ENC_L_A", mot_x-26, mot_y+8, 0, "ela")
    L("ENC_L_B", mot_x-26, mot_y+6, 0, "elb")
    L("ENC_R_A", mot_x-26, mot_y+1, 0, "era")
    L("ENC_R_B", mot_x-26, mot_y-1, 0, "erb")

    # TOF
    L("TOF_XSHUT_L", tof_x+28, tof_y+10, 0, "tofxl")
    L("TOF_XSHUT_R", tof_x+28, tof_y-8, 0, "tofxr")

    # Camera
    L("CAM_D0", cam_x+15, cam_y+24, 0, "cd0")
    L("CAM_D1", cam_x+15, cam_y+22, 0, "cd1")
    L("CAM_VSYNC", cam_x+15, cam_y+20, 0, "cvs")
    L("CAM_HREF", cam_x+15, cam_y+18, 0, "chr")
    L("CAM_PCLK", cam_x+15, cam_y+16, 0, "cpclk")

    # NeoPixel
    L("NEOPIXEL_DIN", neo_x-8, neo_y+2, 0, "neo")

    # I2S Audio
    L("I2S_BCK", 20, 127, 0, "ibck")
    L("I2S_WS", 20, 123, 0, "iws")
    L("I2S_DIN", 20, 119, 0, "idin")

    # IR / Touch
    L("IR_TX", 55, 160, 0, "irtx")
    L("IR_RX", 55, 155, 0, "irrx")
    L("TOUCH13", 55, 150, 0, "tch13")

    # TFT Display
    L("TFT_SCLK", 180, 82, 0, "tsclk")
    L("TFT_MOSI", 180, 78, 0, "tmosi")
    L("TFT_DC", 180, 74, 0, "tdc")
    L("TFT_RST", 180, 70, 0, "trst")
    L("TFT_CS", 180, 66, 0, "tcs")
    L("TFT_BL", 180, 62, 0, "tbl")

    # ── POWER WIRING ──
    # Battery -> Fuse -> D1 -> SW2
    W(25, 270, 33, 270, "b2f")
    W(37, 270, 48, 270, "f2d")
    W(52, 270, 63, 270, "d2sw")

    # SW2 to bucks
    W(67, 270, 80, 270, "sw2buck")
    J(80, 270, "j_vbat")
    W(80, 270, 80, 275, "vbat_u5a")
    W(80, 270, 80, 245, "vbat_u5b")

    # Buck output labels
    W(92, 283, 92, 288, "l1_5v1")

    # 5V distribution
    W(92, 288, 100, 288, "5v_dist")
    L("VCC_5V0", 96, 290, 0, "l5v")

    # 3.3V distribution
    W(92, 258, 92, 263, "l2_33v")
    L("VCC_3V3", 96, 265, 0, "l33v")

    # LDO camera power
    W(100, 240, 100, 245, "ldo_in")

    # ═══ Assemble output ═══
    out_lines.extend(_wires)
    out_lines.extend(_junctions)
    out_lines.extend(_labels)

    # ═══ SHEET_INSTANCES ═══
    out_lines.append(f'''
  (sheet_instances
    (path "/" (page "1"))
  )
)''')

    return "\n".join(out_lines)


if __name__ == "__main__":
    result = generate()
    out_path = os.path.join(OUT_DIR, "penguinbot_v3.kicad_sch")
    with open(out_path, "w") as f:
        f.write(result)
    print(f"Generated: {out_path}")
    print(f"  {len(result)} bytes, {len(result.splitlines())} lines")
