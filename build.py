import hashlib
from pathlib import Path
import struct
import subprocess

engine = bytearray(Path('g7.so').read_bytes())
assert hashlib.sha256(engine).hexdigest() == '656c9f700c13952d3cf532813b80629363f0ecac3bab82be694fed1f29c770fd'
base = 0x2418ac0
symbols = dict(movement_resume=0x1bf27c0, player_update=0x1bf0628, local_avatar=0xef2ae8,
               bone_position=0x2311718, submit_trails=0xf5bd90, stock_bones=0xf5bb70, stock_fixed=0xf5bb50)
subprocess.run(['as', 'jump.S', '-o', 'jump.o'], check=True)
subprocess.run(['ld', '-Ttext', hex(base), '-e', 'steer', 'jump.o', '-o', 'jump.elf',
                *[f'--defsym={name}={address:#x}' for name, address in symbols.items()]], check=True)
subprocess.run(['objcopy', '-O', 'binary', '-j', '.text', 'jump.elf', 'jump.bin'], check=True)
code = Path('jump.bin').read_bytes()
offset = base - 0x4000
assert base + len(code) <= 0x2419000 and not any(engine[offset:offset+len(code)])
engine[offset:offset+len(code)] = code
for line in subprocess.check_output(['nm','jump.elf'], text=True).splitlines():
    address, kind, name = line.split()
    if kind == 'T':
        symbols[name] = int(address, 16)
for site, opcode, target in [(0x1bf27bc, 0xb94c8269, 'steer'), (0xf5bb4c, 0x34000128, 'trails')]:
    distance = symbols[target] - site
    assert -2**27 <= distance < 2**27 and distance%4 == 0
    assert struct.unpack_from('<I', engine, site-0x4000)[0] == opcode
    struct.pack_into('<I', engine, site-0x4000, 0x14000000 | ((distance//4) & 0x3ffffff))
    print(target, hex(site), hex(symbols[target]))
Path('libBootloader.so').write_bytes(engine)
print(len(code), hashlib.sha256(engine).hexdigest())
