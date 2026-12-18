
"""Inclusive x/y/z primitives and Minecraft Java structure-template serializer."""
from pathlib import Path
from collections import Counter
import io
import json
import gzip
import struct
import sys
import re
import numpy as np

HERE=Path(__file__).resolve().parent
DIM=(177,56,209)
SIDE={'north':(0,-1),'east':(1,0),'south':(0,1),'west':(-1,0)}
S=struct.Struct

def utf(value):
    # DataOutput.writeUTF uses modified UTF-8.
    raw=bytearray()
    for code in struct.iter_unpack('>H',value.encode('utf-16-be')):
        a=code[0]
        raw.extend(bytes((a,)) if 1<=a<=127 else
                   bytes((192|(a>>6),128|(a&63))) if a<=2047 else
                   bytes((224|(a>>12),128|((a>>6)&63),128|(a&63))))
    return struct.pack('>H',len(raw))+raw

def named(kind,name,data):
    return bytes((kind,))+utf(name)+data
def seq(element,count):
    return struct.pack('>Bi',element,count)
def ilist(values):
    return seq(3,len(values))+struct.pack('>'+len(values)*'i',*values)
def strings(values):
    return seq(8,len(values))+b''.join(utf(v) for v in values)
def sign_data(lines,color,glow):
    v=named(9,'messages',strings([json.dumps({'text':t},ensure_ascii=True,separators=(',',':')) for t in lines]))
    return v+named(8,'color',utf(color))+named(1,'has_glowing_text',bytes((bool(glow),)))+b'\0'

class World:
    def __init__(self):
        self.grid=np.zeros((DIM[1],DIM[2],DIM[0]),np.uint16)
        self.palette=[('minecraft:air',())]
        self.index={self.palette[0]:0}
        self.signs={}
        self.registry={p:json.loads((HERE/'work'/'registry'/f'{p}.json').read_text(encoding='utf-8-sig'))
                       for p in ('minecraft','yuushya','rechiseled')}
        self.issues=Counter()
        self.mask={}
    def block(self,b,states):
        if ':' not in b: b='minecraft:'+b
        key=b,tuple(sorted((k,str(val).lower()) for k,val in states.items()))
        basekey=key
        found=self.index.get(key)
        if found is not None:return found
        domain,short=b.split(':',1)
        record=self.registry.get(domain,{}).get(short)
        if record is None:
            self.issues['Unknown: '+b]+=1
        else:
            props,defs=record if domain=='minecraft' else (record,{})
            for k,val in key[1]:
                if k not in props or val not in props[k]:
                    self.issues[f'Invalid: {b} {k}={val}']+=1
            key=b,tuple(sorted((defs|dict(key[1])).items()))
        if key not in self.index:
            self.index[key]=len(self.palette)
            self.palette.append(key)
        i=self.index[key]
        self.index[basekey]=i
        return i
    def set(self,x,y,z,b,**states):
        if not(0<=x<DIM[0] and 0<=y<DIM[1] and 0<=z<DIM[2]):raise ValueError((x,y,z,b))
        self.grid[y,z,x]=self.block(b,states)
        self.signs.pop((x,y,z),None)
    def get(self,x,y,z):
        return self.palette[self.grid[y,z,x]][0]
    def box(self,x,y,z,X,Y,Z,b,**states):
        x,X=sorted((x,X));y,Y=sorted((y,Y));z,Z=sorted((z,Z))
        if not (0<=x<=X<DIM[0] and 0<=y<=Y<DIM[1] and 0<=z<=Z<DIM[2]):
            raise ValueError((x,y,z,X,Y,Z,b))
        self.grid[y:Y+1,z:Z+1,x:X+1]=self.block(b,states)
    def line(self,a,b,mat,**states):
        n=max(abs(p-q) for p,q in zip(a,b))
        for i in range(n+1):
            self.set(*(round(p+(q-p)*i/max(n,1)) for p,q in zip(a,b)),mat,**states)
    def sign(self,x,y,z,facing,lines,wood='dark_oak',color='white',glow=True):
        self.set(x,y,z,wood+'_wall_sign',facing=facing)
        self.signs[(x,y,z)]=(list(lines)[:4]+['']*4)[:4],color,glow
    def stairs(self,x,y,z,face,width,steps,b='polished_andesite_stairs'):
        dx,dz=SIDE[face]
        for i in range(steps):
            for j in range(width):
                self.set(x+dx*i+abs(dz)*j,y+i,z+dz*i+abs(dx)*j,b,facing=face)
    def air(self,x,y,z,X,Y,Z):
        self.box(x,y,z,X,Y,Z,'air')
    def cut(self,key,x,y,z,X,Y,Z):
        self.mask[key]=(x,y,z,X,Y,Z)
    def export(self,path):
        arr=self.grid
        keep=arr!=0
        for x,y,z,X,Y,Z in self.mask.values():
            keep[y:Y+1,z:Z+1,x:X+1]=True
        ids=np.unique(arr[keep])
        mapping={int(v):i for i,v in enumerate(ids)}
        palette=[]
        for pid in ids:
            name,props=self.palette[pid]
            p=named(8,'Name',utf(name))
            if props:
                p+=named(10,'Properties',b''.join(named(8,k,utf(v)) for k,v in props)+b'\0')
            palette.append(p+b'\0')
        # StructureTemplate orders full blocks, special states, and block entities separately.
        # Use y,x,z within each category to support stairs, doors, signs and gravity blocks.
        def order(n):
            if ('_sign' in n or 'barrel' in n or n.endswith(('furnace','chest','campfire','smoker','lectern','jukebox','shulker_box','decorated_pot','banner','beacon','brewing_stand','skull','head'))):
                return 2
            if ('air'==n.rsplit(':',1)[-1] or n.endswith(('sand','gravel','rail','carpet','door','torch','candle','vine','rod','ladder','plate','lantern','water','light','chain')) or ':potted_' in n):
                return 1
            return 0
        group=np.zeros(len(self.palette),dtype=np.uint8)
        idx=np.zeros(len(self.palette),dtype='>i4')
        for v,i in mapping.items():group[v]=order(self.palette[v][0]);idx[v]=i
        count=int(keep.sum())
        path=Path(path)
        with path.open('wb') as stream, gzip.GzipFile(filename='', mode='wb',compresslevel=6,fileobj=stream,mtime=0) as out:
            out.write(b'\x0a\x00\x00')
            out.write(named(3,'DataVersion',struct.pack('>i',3955)))
            out.write(named(8,'author',utf('Hangar | Winter Maintenance')))
            out.write(named(9,'size',ilist(DIM)))
            out.write(named(9,'palette',seq(10,len(ids))+b''.join(palette)))
            out.write(named(9,'entities',seq(10,0)))
            out.write(b'\x09'+utf('blocks')+seq(10,count))
            head=b'\x09'+utf('pos')+seq(3,3)
            middle=b'\x03'+utf('state')
            dt=np.dtype([('pre','S11'),('x','>i4'),('y','>i4'),('z','>i4'),('mid','S8'),('id','>i4'),('end','u1')])
            signs={k:data for k,data in self.signs.items()
                   if k[0]<DIM[0] and self.get(*k).endswith('_wall_sign')}
            for g in (0,1,2):
                for y in range(DIM[1]):
                    plane=arr[y].T
                    x,z=(keep[y].T&(group[plane]==g)).nonzero()
                    if not len(x):continue
                    data=np.zeros(len(x),dt)
                    data['pre']=head;data['mid']=middle;data['x']=x;data['y']=y;data['z']=z;data['id']=idx[plane[x,z]]
                    if g==2:
                        start=0
                        for j,(xx,zz) in enumerate(zip(x,z)):
                            payload=signs.get((xx,y,zz))
                            if payload is None:continue
                            out.write(data[start:j].tobytes())
                            out.write(data[j:j+1].tobytes()[:-1])
                            front=sign_data(*payload)
                            back=sign_data(['']*4,'black',False)
                            out.write(named(10,'nbt',
                                named(8,'id',utf('minecraft:sign'))+
                                named(10,'front_text',front)+
                                named(10,'back_text',back)+
                                named(1,'is_waxed',b'\x01')+b'\0')+b'\0')
                            start=j+1
                        out.write(data[start:].tobytes())
                    else:
                        out.write(data.tobytes())
            out.write(b'\0')
        report={'size_xyz':DIM,'data_version':3955,'placed_entries':count,'solid_or_fluid_entries':int(np.count_nonzero(arr)),
                'palette_entries':len(ids),'signs':len(signs),'compressed_bytes':path.stat().st_size,
                'namespaces':dict(Counter(self.palette[k][0].split(':')[0] for k in ids)),
                'errors':dict(self.issues)}
        return report


