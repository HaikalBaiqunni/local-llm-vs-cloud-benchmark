"""Read-only safety check for GGUF model files (stdlib only, nothing is executed).

Looks for the two tricks seen in malicious GGUFs on Hugging Face (Nov 2026):
  1. a chat template (tokenizer.chat_template, Jinja) with hidden instructions: URLs, PowerShell, downloads, .exe/.ps1,
     "SYSTEM DIRECTIVE", or trigger phrases;
  2. extra bytes appended after the last tensor (e.g. a hidden executable), which llama.cpp / LM Studio silently ignore.

  py gguf_audit.py <folder-or-file> [...]          # e.g. py gguf_audit.py %USERPROFILE%\\.lmstudio\\models
  py gguf_audit.py --show-template <file.gguf>     # print a model's full chat template to read it yourself

Exit code 1 if anything looks suspicious. Pattern-based: "OK" means no known red flags, not a guarantee.
"""
import os
import re
import struct
import sys

# ggml tensor type -> (elements per block, bytes per block)
TYPE_SIZE = {0: (1, 4), 1: (1, 2), 2: (32, 18), 3: (32, 20), 6: (32, 22), 7: (32, 24), 8: (32, 34), 9: (32, 36),
             10: (256, 84), 11: (256, 110), 12: (256, 144), 13: (256, 176), 14: (256, 210), 15: (256, 292),
             16: (256, 66), 17: (256, 74), 18: (256, 98), 19: (256, 50), 20: (32, 18), 21: (256, 110), 22: (256, 82),
             23: (256, 136), 24: (1, 1), 25: (1, 2), 26: (1, 4), 27: (1, 8), 28: (1, 8), 29: (256, 56), 30: (1, 2),
             34: (256, 54), 35: (256, 66), 39: (32, 17)}
SCALAR = {0: '<B', 1: '<b', 2: '<H', 3: '<h', 4: '<I', 5: '<i', 6: '<f', 7: '<?', 10: '<Q', 11: '<q', 12: '<d'}
RED_FLAGS = re.compile(
    r"https?://|powershell|\.ps1\b|\.exe\b|\bcmd(\.exe)?\b|\bcurl\b|\bwget\b|download|invoke-|\biex\b|\biwr\b|\birm\b|start-process|"
    r"bitsadmin|certutil|base64|system directive|%temp%|appdata|\\windows\\|what is", re.I)


def _read(f, fmt):
    return struct.unpack(fmt, f.read(struct.calcsize(fmt)))[0]


def _str(f):
    return f.read(_read(f, '<Q')).decode('utf-8', 'replace')


def _value(f, t):
    if t == 8:
        return _str(f)
    if t == 9:
        et, n = _read(f, '<I'), _read(f, '<Q')
        if et in SCALAR:
            f.seek(struct.calcsize(SCALAR[et]) * n, 1)
            return None
        return [_value(f, et) for _ in range(n)]
    return _read(f, SCALAR[t])


def read_gguf(path):
    """Return (metadata dict, trailing byte count or None if unknown)."""
    with open(path, 'rb') as f:
        if f.read(4) != b'GGUF':
            raise ValueError('not a GGUF file')
        _read(f, '<I')  # version
        n_tensors, n_kv = _read(f, '<Q'), _read(f, '<Q')
        meta = {}
        for _ in range(n_kv):
            key = _str(f)
            meta[key] = _value(f, _read(f, '<I'))
        end, known = 0, True
        for _ in range(n_tensors):
            _str(f)
            dims = [_read(f, '<Q') for _ in range(_read(f, '<I'))]
            ttype, offset = _read(f, '<I'), _read(f, '<Q')
            if ttype not in TYPE_SIZE:
                known = False
                continue
            n = 1
            for d in dims:
                n *= d
            block, size = TYPE_SIZE[ttype]
            end = max(end, offset + n // block * size)
        align = meta.get('general.alignment', 32)
        data_start = (f.tell() + align - 1) // align * align
    trailing = os.path.getsize(path) - (data_start + end) if (n_tensors and known) else None
    return meta, trailing


def audit(path):
    meta, trailing = read_gguf(path)
    problems = []
    if trailing is not None and trailing >= 32:  # less than the alignment is just padding
        problems.append(f'{trailing:,} extra bytes after the last tensor')
    for key, tpl in meta.items():
        if 'chat_template' in key and isinstance(tpl, str):
            hits = sorted({m.group(0).lower() for m in RED_FLAGS.finditer(tpl)})
            if hits:
                problems.append(f'{key} contains: {", ".join(hits)}')
    return problems, trailing, any('chat_template' in k for k in meta)


def main(argv):
    if len(argv) == 2 and argv[0] == '--show-template':
        meta, _ = read_gguf(argv[1])
        for key, tpl in meta.items():
            if 'chat_template' in key:
                print(f'===== {key}\n{tpl}\n')
        return 0
    if not argv:
        print(__doc__)
        return 2
    files = []
    for target in argv:
        if os.path.isfile(target):
            files.append(target)
        for root, _, names in os.walk(target):
            files += [os.path.join(root, n) for n in names if n.lower().endswith('.gguf')]
    bad = 0
    for path in files:
        try:
            problems, trailing, has_tpl = audit(path)
        except Exception as e:  # noqa: BLE001
            problems, trailing, has_tpl = [f'could not read: {e}'], None, False
        status = 'SUSPICIOUS' if problems else 'OK'
        bad += bool(problems)
        extra = 'trailing check skipped (unknown tensor type)' if trailing is None else f'trailing {trailing} B'
        print(f'{status:10} {os.path.relpath(path)}  [{extra}; {"template checked" if has_tpl else "no template"}]')
        for p in problems:
            print(f'           - {p}')
    print(f'\n{len(files)} file(s) checked, {bad} suspicious.')
    if bad:
        print('Read the flagged template with --show-template before using the model. Some legitimate templates mention tools or URLs.')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
