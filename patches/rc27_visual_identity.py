from pathlib import Path
import math,struct,zlib,json,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# A continuous gallery surface, with a restrained ambient glow rather than
# a strong uniform teal fill. No additional lines, cells or overlays.
swap('g.fillGradient(gridX,top,gridRight(),height-46,0xff25444a,0xff15292e);',
     '''g.fill(gridX,top,gridRight(),height-46,0xff18252a);
                textureRegion(g,GALLERY_AMBIENT,gridX,top,gridWidth(),height-46-top,0,0,512,256,512,256);''')
swap('private static final ResourceLocation PORTRAIT_BACKDROP=',
     '''private static final ResourceLocation GALLERY_AMBIENT=ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/gallery_ambient.png");
    private static final ResourceLocation PORTRAIT_BACKDROP=''')
swap('g.fill(gridX-2,top-2,gridRight()+2,height-44,0xff314c50);',
     'softTile(g,gridX-2,top-2,gridRight()-gridX+4,height-42-top,0xff2a393e);')
swap('''            int seam=!compact&&gridMode==0?0xff456568:0xff668c8a;
            g.fill(gridX-1,top-1,gridRight()+1,top,seam);
            g.fill(gridX-1,top,gridX,height-46,seam);
            g.fill(gridRight(),top,gridRight()+1,height-46,seam);''',
     '''            if(compact||gridMode!=0){
                int seam=0xff34454b;
                g.fill(gridX-1,top-1,gridRight()+1,top,seam);
                g.fill(gridX-1,top,gridX,height-46,seam);
                g.fill(gridRight(),top,gridRight()+1,height-46,seam);
            }''')
# The navigation rail and bottom toolbar share the same charcoal tone.
swap('g.fill(8,30,128,height-46,0xff182228);g.fill(8,30,128,31,0xff477d87);',
     'softTile(g,8,30,120,height-76,0xff202b32);')
swap('g.fill(gridX,top-4,width-12,top-3,0xff3a4b53);',
     'g.fill(gridX,top-4,width-12,top-3,0xff293a40);')
swap('''g.fill(0,height-46,width,height,0xff182228);
        g.fill(0,height-46,width,height-45,0xff3a4b53);''',
     '''g.fill(0,height-46,width,height,0xff182228);
        g.fill(0,height-46,width,height-45,0xff293a40);''')
# Use the subdued palette in secondary screens without changing information,
# controls, or any of the actual storage operations.
swap('g.fill(8,4,26,22,0xff24434d);','softTile(g,8,4,18,18,0xff27383d);')
swap('''            for(int j=0;j<7;j++)g.fill(width-96+j*9,13-(j%3)*2,width-92+j*9,15,0xff3a4b53);
            line(g,"TERMINAL",width-62,5,50,MUTED);''',
     '''            drawNavIcon(g,0,width-83,8,MUTED);
            line(g,"TERMINAL",width-67,9,55,MUTED);''')
# Reserve saturated turquoise for interaction and status. Retain the gold
# shiny and hidden talent colors and every existing perfect-IV indicator.
swap('int rim=(edge==EDGE||edge==0xff697173)?0xff34454b:edge;',
     'int rim=(edge==EDGE||edge==0xff697173)?0xff2a393e:edge;')
p.write_text(s)

# Produce the same anti-aliased corner coverage as the other UI textures.
out=root/'src/main/resources/assets/nexus/textures/gui/smooth'
out.mkdir(parents=True,exist_ok=True)
def chunk(tag,data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
def png(path,w,h,pixel):
    data=b''.join(b'\0'+bytes(v for x in range(w) for v in pixel(x,y)) for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))
    path.with_name(path.name+'.mcmeta').write_text(json.dumps({'texture':{'blur':True,'clamp':True}}))
def ambient(x,y):
    # Feathered diffuse lighting at the upper center, fading into graphite.
    dx=(x-255.5)/300
    dy=(y+32)/255
    glow=math.exp(-2.2*(dx*dx+dy*dy))
    return (round(24+14*glow),round(37+30*glow),round(42+31*glow),255)
png(out/'gallery_ambient.png',512,256,ambient)
for c in (0xff2a393e,0xff202b32):
    a,r,g,b=(c>>24)&255,(c>>16)&255,(c>>8)&255,c&255
    def pix(x,y):
        coverage=sum((x+(i+.5)/4-16)**2+(y+(j+.5)/4-16)**2<=256 for i in range(4) for j in range(4))/16
        return r,g,b,round(a*coverage)
    png(out/f'{c:x}.png',32,32,pix)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc26','0.1.0-rc27'))
print('NEXUS RC27: restrained graphite/teal palette, continuous ambient gallery, quiet panel borders')
