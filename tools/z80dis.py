# Compact Z80 disassembler
R=['B','C','D','E','H','L','(HL)','A']; RP=['BC','DE','HL','SP']; RP2=['BC','DE','HL','AF']
CC=['NZ','Z','NC','C','PO','PE','P','M']; ALU=['ADD A,','ADC A,','SUB ','SBC A,','AND ','XOR ','OR ','CP ']
ROT=['RLC','RRC','RL','RR','SLA','SRA','SLL','SRL']
def dis(rd, pc):
    """rd(addr)->byte. returns (text, length)"""
    a=pc; 
    def f(): 
        nonlocal a; v=rd(a); a=(a+1)&0xFFFF; return v
    def f16(): lo=f(); return lo|(f()<<8)
    def rel(): d=f(); d=d-256 if d>127 else d; return (a+d)&0xFFFF
    op=f(); pfx=None
    while op in (0xDD,0xFD):
        pfx='IX' if op==0xDD else 'IY'; op=f()
    def reg(i):
        if i==6: 
            if pfx: d=f(); d=d-256 if d>127 else d; return f'({pfx}{d:+d})'
            return '(HL)'
        if pfx and i==4: return pfx+'H'
        if pfx and i==5: return pfx+'L'
        return R[i]
    def rp(i): return pfx if (pfx and i==2) else RP[i]
    def rp2(i): return pfx if (pfx and i==2) else RP2[i]
    if op==0xCB:
        if pfx:
            d=f(); d=d-256 if d>127 else d; o=f(); tgt=f'({pfx}{d:+d})'
        else: o=f(); tgt=R[o&7]
        x=o>>6;y=(o>>3)&7
        t = f'{ROT[y]} {tgt}' if x==0 else f'{["BIT","RES","SET"][x-1]} {y},{tgt}'
        return t,(a-pc)&0xFFFF
    if op==0xED:
        o=f(); y=(o>>3)&7;z=o&7;p=y>>1;q=y&1
        if 0x40<=o<0x80:
            if z==0: t=f'IN {R[y] if y!=6 else "F"},(C)'
            elif z==1: t=f'OUT (C),{R[y] if y!=6 else "0"}'
            elif z==2: t=f'{"ADC" if q else "SBC"} HL,{RP[p]}'
            elif z==3: n=f16(); t=f'LD {RP[p]},({n:04X})' if q else f'LD ({n:04X}),{RP[p]}'
            elif z==4: t='NEG'
            elif z==5: t='RETI' if y==1 else 'RETN'
            elif z==6: t=f'IM {[0,0,1,2][y&3]}'
            else: t=['LD I,A','LD R,A','LD A,I','LD A,R','RRD','RLD','NOP','NOP'][y]
        elif o>=0xA0 and (o&0x24)==0x20 and z<4:
            t=['LDI','CPI','INI','OUTI'][z] if not(o&8) else ['LDD','CPD','IND','OUTD'][z]
            if o&0x10: t=t.replace('I','IR',1) if not(o&8) else t.replace('D','DR',1)
            if o&0x10 and z==3: t='OTIR' if not(o&8) else 'OTDR'
            if o&0x10 and z==2: t='INIR' if not(o&8) else 'INDR'
        else: t='NOP*'
        return t,(a-pc)&0xFFFF
    x=op>>6;y=(op>>3)&7;z=op&7;p=y>>1;q=y&1
    if x==0:
        if z==0:
            if y==0: t='NOP'
            elif y==1: t="EX AF,AF'"
            elif y==2: t=f'DJNZ {rel():04X}'
            elif y==3: t=f'JR {rel():04X}'
            else: t=f'JR {CC[y-4]},{rel():04X}'
        elif z==1: t=f'LD {rp(p)},{f16():04X}' if not q else f'ADD {rp(2)},{rp(p)}'
        elif z==2:
            if p==0: t='LD (BC),A' if not q else 'LD A,(BC)'
            elif p==1: t='LD (DE),A' if not q else 'LD A,(DE)'
            elif p==2: n=f16(); t=f'LD ({n:04X}),{rp(2)}' if not q else f'LD {rp(2)},({n:04X})'
            else: n=f16(); t=f'LD ({n:04X}),A' if not q else f'LD A,({n:04X})'
        elif z==3: t=f'{"DEC" if q else "INC"} {rp(p)}'
        elif z==4: t=f'INC {reg(y)}'
        elif z==5: t=f'DEC {reg(y)}'
        elif z==6: r=reg(y); t=f'LD {r},{f():02X}'
        else: t=['RLCA','RRCA','RLA','RRA','DAA','CPL','SCF','CCF'][y]
    elif x==1: 
        if op==0x76: t='HALT'
        else:
            if y==6: d=reg(6); t=f'LD {d},{R[z]}'
            elif z==6: s=reg(6); t=f'LD {R[y]},{s}'
            else: t=f'LD {reg(y)},{reg(z)}'
    elif x==2: t=f'{ALU[y]}{reg(z)}'
    else:
        if z==0: t=f'RET {CC[y]}'
        elif z==1: t=f'POP {rp2(p)}' if not q else ['RET','EXX',f'JP ({rp(2)})',f'LD SP,{rp(2)}'][p]
        elif z==2: t=f'JP {CC[y]},{f16():04X}'
        elif z==3:
            if y==0: t=f'JP {f16():04X}'
            elif y==2: t=f'OUT ({f():02X}),A'
            elif y==3: t=f'IN A,({f():02X})'
            elif y==4: t=f'EX (SP),{rp(2)}'
            elif y==5: t='EX DE,HL'
            elif y==6: t='DI'
            else: t='EI'
        elif z==4: t=f'CALL {CC[y]},{f16():04X}'
        elif z==5: t=f'PUSH {rp2(p)}' if not q else f'CALL {f16():04X}'
        elif z==6: t=f'{ALU[y]}{f():02X}'
        else: t=f'RST {y*8:02X}'
    return t,(a-pc)&0xFFFF
def listing(rd, start, n, labels=None):
    out=[];pc=start
    for _ in range(n):
        t,l=dis(rd,pc); b=' '.join(f'{rd((pc+i)&0xFFFF):02X}' for i in range(l))
        out.append(f'{pc:04X}  {b:<11} {t}'); pc=(pc+l)&0xFFFF
    return out
