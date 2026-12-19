from pathlib import Path
from math import dist, sin, cos, radians
import struct
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import *

engine = Path('libBootloader.so').read_bytes()
cpu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
cpu.mem_map(0, 0x4000000)
cpu.mem_write(0xb30000, engine[0xb2c000:0x24faeb0])
player, game, camera, stack = 0x3100000, 0x3200000, 0x3210000, 0x3300000
avatar, model, effects, controllers, table, barn = range(0x3400000,0x3460000,0x10000)
state = player + 0xbd0

def put(address, fmt, *values):
    cpu.mem_write(address, struct.pack('<'+fmt, *values))

def get(address, fmt):
    return struct.unpack('<'+fmt, cpu.mem_read(address, struct.calcsize('<'+fmt)))

def execute(start, end):
    cpu.reg_write(UC_ARM64_REG_SP, stack)
    cpu.emu_start(start, end, count=50000)
    assert cpu.reg_read(UC_ARM64_REG_PC) == end, hex(cpu.reg_read(UC_ARM64_REG_PC))
    assert cpu.reg_read(UC_ARM64_REG_SP) == stack

put(game+816,'Q',camera)
put(camera+368,'3f',1,0,0)
put(state+32,'3f',0,0,-1)
put(state+176,'I',3)
put(state+1488,'BB',1,1)
put(state+64,'4f',0,3,-8,17)
put(player+5560,'f',1)
cpu.reg_write(UC_ARM64_REG_X19,player)
cpu.reg_write(UC_ARM64_REG_X20,state)
cpu.reg_write(UC_ARM64_REG_X21,game)
def steer(horizontal, forward, expected):
    put(player+5584,'2f',horizontal,forward)
    execute(0x1bf27bc,0x1bf27c0)
    velocity=get(state+64,'4f')
    assert dist(velocity,expected)<0.0002,(velocity,expected)

steer(0,1,(0,3,-8,17))
assert get(state+1488,'BB')==(1,1)
steer(0,-1,(0,3,8,17))
assert get(state+1488,'BB')==(0,1)
for degrees in range(360):
    angle=radians(degrees)
    steer(sin(angle),cos(angle),(8*sin(angle),3,-8*cos(angle),17))
put(camera+368,'3f',0,0,1)
steer(1,0,(0,3,8,17))
put(player+5560,'f',0)
steer(0,0,(0,3,8,17))
put(game+344,'Q',0x3500000)
put(0x3500010,'Q',0x3510000)
put(0x3510000+0x1beb0,'2f',0,1)
steer(0,0,(8,3,0,17))
put(player+5560,'f',1)
for mode,planned,special in [(0,1,0),(1,1,0),(2,1,0),(4,1,0),(3,0,0),(3,1,1)]:
    put(state+176,'I',mode)
    put(state+1489,'B',planned)
    put(state+1744,'B',special)
    steer(1,0,(8,3,0,17))
print('PASS 360 directions, reversal, camera, release, raw input, mode exclusions')
put(state+1744,'B',0)
put(game+768,'QQQ',controllers,0,barn)
put(controllers+784,'I',1)
put(controllers+16,'Q',player)
put(controllers+56,'B',1)
put(player,'Q',table)
put(table+64,'Q',0x1bf0628)
put(avatar+32,'Q',model)
put(model+824,'QQ',0x3600000,0x3610000)
put(0x3600000+176,'4f',-1,3,4,1)
put(0x3610000+176,'4f',1,3,4,1)
for buffer, storage in [(0x3620000,0x3650000),(0x3630000,0x3660000)]:
    put(buffer,'QQ',storage,storage+0x1000)
    put(buffer+112,'IH',2,130)
put(effects+1552,'QQ',0x3620000,0x3630000)
put(game+784,'Q',barn)
put(0x266cee8,'Q',0x3640000)
put(0x3640000,'4f',1,1,1,1)
put(avatar+0xd630,'f',1)
samples=[]
def intercept(machine, address, size, data):
    pointer=machine.reg_read(UC_ARM64_REG_X0)
    if address in (0xef2ae8,0xef69d8):
        machine.reg_write(UC_ARM64_REG_X0,avatar)
    elif address==0x1d467f0:
        samples.append((pointer,get(machine.reg_read(UC_ARM64_REG_X1),'3f'),get(machine.reg_read(UC_ARM64_REG_X2),'4f')))
        return
    else:
        machine.reg_write(UC_ARM64_REG_X0,0)
    machine.reg_write(UC_ARM64_REG_PC,machine.reg_read(UC_ARM64_REG_LR))

for location in [0xef2ae8,0xef69d8,0xe73b1c,0xef9470,0xef9494,0x1d467f0]:
    cpu.hook_add(UC_HOOK_CODE,intercept,begin=location,end=location)
def trail(end, current=avatar, fixed=0):
    for register,value in [(UC_ARM64_REG_X19,effects),(UC_ARM64_REG_X20,current),(UC_ARM64_REG_X21,game),(UC_ARM64_REG_X8,fixed)]:
        cpu.reg_write(register,value)
    cpu.reg_write(UC_ARM64_REG_X29,stack+96)
    execute(0xf5bb4c,end)

def set_jump_origin(automatic):
    cpu.reg_write(UC_ARM64_REG_X19,state)
    cpu.reg_write(UC_ARM64_REG_X25,stack+3904)
    put(stack+3971,'B',0)
    if automatic:
        execute(0x1c1076c,0x1c10774)
    execute(0x1c107c0,0x1c10810)
    cpu.reg_write(UC_ARM64_REG_X25,stack+608)
    execute(0x1c0e870,0x1c0e8dc)
    put(stack+128,'Q',0x3700000)
    cpu.reg_write(UC_ARM64_REG_X9,0x2c81000)
    execute(0x1c1055c,0x1c10580)
    assert get(state+1379,'B')==(int(automatic),)

set_jump_origin(False)
trail(0xf5bb70)
assert not samples
set_jump_origin(True)
put(state+1488,'B',1)
trail(0xf5be60)
assert samples==[(0x3620000,(-1,3,4),(1,1,1,.75)),(0x3630000,(1,3,4),(1,1,1,.75))],samples
for storage, side in [(0x3650000,-1),(0x3660000,1)]:
    assert get(storage+28,'3f')==(side,3,4)
    assert get(storage+44,'I')==(0xbfffffff,)
print('PASS stock bone position and trail ring buffer writes')
put(state+1488,'B',0)
trail(0xf5be60)
assert len(samples)==4
put(state+1744,'B',1)
trail(0xf5bb70)
put(state+1744,'B',0)
trail(0xf5bb70,avatar+128)
trail(0xf5bb50,fixed=1)
put(state+176,'I',1)
trail(0xf5bb70)
put(state+176,'I',3)
put(state+1489,'B',0)
trail(0xf5bb70)
assert len(samples)==4
put(state+1489,'B',1)
set_jump_origin(False)
trail(0xf5bb70)
assert len(samples)==4
print('PASS automatic jump flag propagation, ordinary planned jumps excluded before and after, continued emission through steering')
print('PASS two stock trail submissions, remote avatar, fixed position, landing and ordinary jump exclusions')
