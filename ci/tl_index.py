#!/usr/bin/env python3
"""Builds the compact TL index that the mtproto console ships in res/raw.

The source is the generated TL classes of the same tree, so the index always matches the layer the
app actually speaks. Usage: tl_index.py <java root, e.g. .../java/org/telegram/tgnet> <out.json>
"""

import json
import os
import re
import sys

DECL = re.compile(r"public static (?:final )?(?:abstract )?class (\w+)(?:<[^>]*>)?(?: extends (\w+)(?:<[^>]*>)?)?")
CONTAINER = re.compile(r"public (?:final |abstract )?class (\w+)")
CTOR = re.compile(r"public static final int constructor\s*=\s*(0x[0-9a-fA-F]+|\d+)\s*;")
LAYER = re.compile(r"public static final int LAYER\s*=\s*(\d+)\s*;")
PACKAGE = re.compile(r"^\s*package\s+([\w.]+)\s*;", re.M)


def body_of(text, open_brace):
    depth = 0
    i = open_brace
    while i < len(text):
        c = text[i]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return text[open_brace + 1:i]
        i += 1
    return text[open_brace + 1:]


def container_at(text, position):
    """The top-level class that holds the declaration at [position]."""
    name = ''
    for match in CONTAINER.finditer(text):
        if match.start() > position:
            break
        name = match.group(1)
    return name


def tl_name(container, simple):
    if container == 'TLRPC':
        return simple
    base = simple[3:] if simple.startswith('TL_') else simple
    return container + '.' + base


def method_of(display):
    if '.' in display and not display.startswith('TL_'):
        namespace, rest = display.split('.', 1)
        return namespace + '.' + rest
    base = display[3:] if display.startswith('TL_') else display
    dot = base.find('_')
    return base if dot < 0 else base[:dot] + '.' + base[dot + 1:]


FLAG = r"(FLAG_\d+|0[xX][0-9a-fA-F]+|\d+)"
SETFLAG = re.compile(r"setFlag\(flags, " + FLAG + r", (\w+)\)")
GUARDED = re.compile(r"if \((\w+) != (?:0|null)\)\s*\{?\s*flags \|= " + FLAG + r";")
READ_FLAG = re.compile(r"hasFlag\(flags, " + FLAG + r"\)\)\s*\{?\s*(\w+) =")
READ_BOOL = re.compile(r"(\w+) = hasFlag\(flags, " + FLAG + r"\);")
WRITE_FLAG = re.compile(r"hasFlag\(flags, " + FLAG + r"\)\)\s*\{?\s*stream\.write\w+\(([\w.]+)")


def flag_mask(value):
    return 1 << int(value[5:]) if value.startswith('FLAG_') else int(value, 0)


def optional_fields(body):
    """The fields the serializer only writes when a flags bit is set."""
    start = body.find('public void serializeToStream')
    if start < 0:
        return {}
    brace = body.find('{', start)
    if brace < 0:
        return {}
    method = body_of(body, brace)
    result = {}
    for bit, name in SETFLAG.findall(method):
        result[name] = flag_mask(bit)
    for name, bit in GUARDED.findall(method):
        result.setdefault(name, flag_mask(bit))
    for bit, name in WRITE_FLAG.findall(method):
        result.setdefault(name.split('.')[0], flag_mask(bit))
    # reads tell the same mapping from the other side, and cover the classes whose
    # callers set the bits
    read = body.find('public void readParams')
    if read >= 0:
        readBrace = body.find('{', read)
        if readBrace >= 0:
            reader = body_of(body, readBrace)
            for bit, name in READ_FLAG.findall(reader):
                result.setdefault(name, flag_mask(bit))
            for name, bit in READ_BOOL.findall(reader):
                result.setdefault(name, flag_mask(bit))
    return result


def scan(path, classes, layer):
    text = open(path, encoding='utf-8').read()
    package = PACKAGE.search(text)
    package = package.group(1) if package else ''
    if 'LAYER' in text:
        found = LAYER.search(text)
        if found:
            layer[0] = int(found.group(1))
    for match in DECL.finditer(text):
        simple = match.group(1)
        parent = match.group(2) or ''
        brace = text.find('{', match.end())
        if brace < 0:
            continue
        body = body_of(text, brace)
        ctor = CTOR.search(body)
        if not ctor:
            continue
        container = container_at(text, match.start())
        if not container:
            continue
        display = tl_name(container, simple)
        item = {
            'c': display,
            'f': package + '.' + container + '$' + simple,
            'p': parent,
            'id': int(ctor.group(1), 0) & 0xFFFFFFFF,
            'm': 1 if 'deserializeResponse(' in body else 0,
        }
        optional = optional_fields(body)
        if optional:
            item['o'] = optional
        classes.append(item)
    return classes


JAVA_KEYWORDS = {
    'abstract', 'assert', 'boolean', 'break', 'byte', 'case', 'catch', 'char', 'class', 'const',
    'continue', 'default', 'do', 'double', 'else', 'enum', 'extends', 'final', 'finally', 'float',
    'for', 'goto', 'if', 'implements', 'import', 'instanceof', 'int', 'interface', 'long', 'native',
    'new', 'package', 'private', 'protected', 'public', 'return', 'short', 'static', 'strictfp',
    'super', 'switch', 'synchronized', 'this', 'throw', 'throws', 'transient', 'try', 'void',
    'volatile', 'while', 'true', 'false', 'null',
}

TLGEN_TYPE_HDR = re.compile(r'^(type|enum)\s+([A-Za-z0-9_.]+)\s*\{')
TLGEN_ENTRY = re.compile(
    r'^(?:open\s+)?(method|constructor)\s+(?:(deprecated)\s+)?([A-Za-z0-9_.]+)#([0-9a-fA-F]+)(\s*\{)?$'
)
TLGEN_RENAME = re.compile(r'^rename\s+([A-Za-z0-9_]+)\s+([A-Za-z0-9_]+)$')
TL_FLAG_TYPE = re.compile(r'^flags\.(\d+)\?')


def default_java_name(tl_name):
    if tl_name in JAVA_KEYWORDS:
        return 'is' + tl_name[0].upper() + tl_name[1:]
    return tl_name


def tlgen_type_class(tl_type):
    return 'TLGen_' + tl_type.replace('.', '_')


def tlgen_ctor_class(tl_type, tl_ctor):
    ns = tl_type.rsplit('.', 1)[0] + '.' if '.' in tl_type else ''
    short = tl_ctor[len(ns):] if ns and tl_ctor.startswith(ns) else tl_ctor
    return tlgen_type_class(tl_type) + '_' + short.replace('.', '_')


def tlgen_method_class(tl_method):
    return 'TLMethod_' + tl_method.replace('.', '_')


def tlgen_display(tl_name):
    if '.' in tl_name:
        return tl_name
    return 'TL_' + tl_name


def load_scheme_layers(scheme_dir, max_layer):
    """Loads layer JSONs lazily: actual layer first, older layers only for deprecated ids."""
    cache = {}

    def get_layer(n):
        if n not in cache:
            path = os.path.join(scheme_dir, f'{n}.json')
            if not os.path.isfile(path):
                cache[n] = None
            else:
                data = json.load(open(path, encoding='utf-8'))
                ctors = {int(c['id']) & 0xFFFFFFFF: c for c in data.get('constructors', ())}
                methods = {int(m['id']) & 0xFFFFFFFF: m for m in data.get('methods', ())}
                cache[n] = (ctors, methods)
        return cache[n]

    def find_def(magic, is_method, deprecated):
        if not deprecated:
            layer_data = get_layer(max_layer)
            if layer_data:
                table = layer_data[1] if is_method else layer_data[0]
                if magic in table:
                    return table[magic], max_layer
        for n in range(max_layer, 0, -1):
            layer_data = get_layer(n)
            if not layer_data:
                continue
            table = layer_data[1] if is_method else layer_data[0]
            if magic in table:
                return table[magic], n
        return None, 0

    return find_def


def tlgen_optional(tl_def, renames):
    result = {}
    for param in tl_def.get('params', ()):
        m = TL_FLAG_TYPE.match(param.get('type', ''))
        if not m:
            continue
        raw = param['name']
        java_name = renames.get(raw, default_java_name(raw))
        result[java_name] = 1 << int(m.group(1))
    return result


def parse_tlgen_file(path):
    """Returns a list of (kind, type_name_or_none, deprecated, tl_name, magic, renames)."""
    entries = []
    block_kind = None
    block_type = None
    entry_block = None
    brace_depth = 0

    for raw in open(path, encoding='utf-8'):
        line = raw.split('#', 1)[0].strip() if ' #' in raw or raw.lstrip().startswith('#') else raw.strip()
        # Preserve `#hex` on method/constructor/ignore/upgrade lines while stripping trailing `# comment`
        if raw.lstrip().startswith('#'):
            continue
        line = re.sub(r'\s+#.*$', '', raw).strip()
        if not line:
            continue

        if entry_block is not None:
            if line == '}':
                brace_depth -= 1
                if brace_depth == (1 if block_type is not None else 0):
                    entry_block = None
                continue
            m_ren = TLGEN_RENAME.match(line)
            if m_ren:
                entry_block[5][m_ren.group(1)] = m_ren.group(2)
            if '{' in line:
                brace_depth += line.count('{')
            if '}' in line:
                brace_depth -= line.count('}')
                if brace_depth <= (1 if block_type is not None else 0):
                    entry_block = None
            continue

        if block_type is not None and line == '}':
            brace_depth -= 1
            if brace_depth == 0:
                block_kind = None
                block_type = None
            continue

        m_hdr = TLGEN_TYPE_HDR.match(line)
        if m_hdr:
            block_kind = m_hdr.group(1)
            block_type = m_hdr.group(2)
            brace_depth += 1
            continue

        m_ent = TLGEN_ENTRY.match(line)
        if m_ent:
            kind = m_ent.group(1)
            deprecated = m_ent.group(2) is not None
            tl_name = m_ent.group(3)
            magic = int(m_ent.group(4), 16) & 0xFFFFFFFF
            has_block = m_ent.group(5) is not None
            renames = {}
            rec = (block_kind or kind, block_type, deprecated, tl_name, magic, renames)
            if block_kind != 'enum':
                entries.append(rec)
            if has_block:
                brace_depth += 1
                entry_block = rec
            continue

        # skip ignore/shared/upgrade/etc.
        if '{' in line:
            brace_depth += line.count('{')
            entry_block = ('skip', None, False, '', 0, {})
        if '}' in line:
            brace_depth -= line.count('}')

    return entries


def scan_tlgen(root, classes, layer_num):
    tmproj = os.path.normpath(os.path.join(root, '..', '..', '..', '..', '..', '..'))
    tlgen_dir = os.path.join(tmproj, 'src', 'main', 'tlgen')
    scheme_dir = os.path.join(os.path.dirname(tmproj), 'TMessagesProj_AppTests', 'tlscheme')
    if not (os.path.isdir(tlgen_dir) and os.path.isdir(scheme_dir) and layer_num > 0):
        return
    find_def = load_scheme_layers(scheme_dir, layer_num)
    seen_fqn = {item['f'] for item in classes}

    for filename, is_method in (('methods.tlgen', True), ('classes.tlgen', False)):
        path = os.path.join(tlgen_dir, filename)
        if not os.path.isfile(path):
            continue
        for kind, block_type, deprecated, tl_name, magic, renames in parse_tlgen_file(path):
            tl_def, last_layer = find_def(magic, is_method, deprecated)
            if not tl_def:
                continue
            suffix = f'_layer{last_layer}' if deprecated else ''
            if is_method:
                cls_name = tlgen_method_class(tl_name) + suffix
                parent = 'TLMethod'
            elif block_type is None:
                cls_name = tlgen_type_class(tl_def['type']) + suffix
                parent = 'TLObject'
            else:
                cls_name = tlgen_ctor_class(block_type, tl_name) + suffix
                parent = tlgen_type_class(block_type)
            fqn = 'org.telegram.tlgen.' + cls_name
            if fqn in seen_fqn:
                continue
            seen_fqn.add(fqn)
            display = tlgen_display(tl_name)
            if deprecated:
                display = display + suffix
            item = {
                'c': display,
                'f': fqn,
                'p': parent,
                'id': magic,
                'm': 1 if is_method else 0,
            }
            optional = tlgen_optional(tl_def, renames)
            if optional:
                item['o'] = optional
            classes.append(item)


def main():
    if len(sys.argv) != 3:
        print(__doc__.strip())
        return 2
    root, target = sys.argv[1], sys.argv[2]
    layer = [0]
    classes = []
    for name in sorted(os.listdir(root)):
        if name == 'TLRPC.java':
            scan(os.path.join(root, name), classes, layer)
            break
    tl_dir = os.path.join(root, 'tl')
    if os.path.isdir(tl_dir):
        for name in sorted(os.listdir(tl_dir)):
            if name.endswith('.java'):
                scan(os.path.join(tl_dir, name), classes, layer)
    scan_tlgen(root, classes, layer[0])
    classes.sort(key=lambda item: (item['c'], item['f']))
    result = {'layer': layer[0], 'classes': classes}
    with open(target, 'w', encoding='utf-8') as out:
        out.write(json.dumps(result, separators=(',', ':'), ensure_ascii=False))
        out.write('\n')
    print('layer %d, %d classes, %d methods' % (
        result['layer'], len(classes), sum(item['m'] for item in classes)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
