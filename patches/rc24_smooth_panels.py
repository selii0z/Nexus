from pathlib import Path
import math,struct,zlib,json,re,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Centralize panel and meter drawing on the existing antialiased geometry.
# Retain semantic selection/danger colors, but avoid hard grey borders on
# ordinary panels. The layout and all input hitboxes stay unchanged.
swap('''        g.fill(x,y,x+w,y+h,edge);g.fill(x+1,y+1,x+w-1,y+h-1,PANEL);''','''        int rim=(edge==EDGE||edge==0xff697173)?0xff34454b:edge;
        softTile(g,x,y,w,h,rim);
        if(w>2&&h>2)softTile(g,x+1,y+1,w-2,h-2,PANEL);''')
swap('''        g.fill(x,y,x+w,y+h,0xff2e3b43);
        int n=(int)Math.round(w*Math.max(0,Math.min(1,v/(double)Math.max(1,max))));
        if(n>0)g.fill(x,y,x+n,y+h,color);''','''        softTile(g,x,y,w,h,0xff203138);
        int n=(int)Math.round(w*Math.max(0,Math.min(1,v/(double)Math.max(1,max))));
        if(n>0)softTile(g,x,y,n,h,color);''')
# The remaining framed non-gallery modes use the same style, not the native
# stretched pixel bevel. Optional biome wallpapers are unaffected.
a=s.index('    private void pcFrame(')
b=s.index('    private boolean inlineTeam()',a)
s=s[:a]+'''    private void pcFrame(GuiGraphics g,int x,int y,int w,int h){
        if(w<10||h<10)return;
        softTile(g,x,y,w,h,0xff34454b);
        softTile(g,x+2,y+2,w-4,h-4,0xff172d32);
    }
'''+s[b:]
# A density choice always applies immediately to the gallery, even if the
# user was previously using the detailed or breeding mode.
swap('''btn((!denseGallery?"✓ ":"")+"Taille standard",12,53,densityW,()->{denseGallery=false;scroll=0;saveDisplayPrefs();rebuildWidgets();});
        btn((denseGallery?"✓ ":"")+"Taille compacte",16+densityW,53,densityW,()->{denseGallery=true;scroll=0;saveDisplayPrefs();rebuildWidgets();});''','''btn((!denseGallery&&!compact&&gridMode==0?"✓ ":"")+"Galerie standard",12,53,densityW,()->{denseGallery=false;compact=false;gridMode=0;scroll=0;saveDisplayPrefs();rebuildWidgets();});
        btn((denseGallery&&!compact&&gridMode==0?"✓ ":"")+"Galerie compacte",16+densityW,53,densityW,()->{denseGallery=true;compact=false;gridMode=0;scroll=0;saveDisplayPrefs();rebuildWidgets();});''')
# Replace the little pixel-art mockups in display settings with simple
# antialiased dots and lines; no fake text-heavy grid.
a=s.index('                    if(hh>=64){')
b=s.index('\n                }\n            };',a)
assert 'int n=mode==1?3:mode==2?8:mode==3?1:4' in s[a:b]
s=s[:a]+'''                    if(hh>=64&&ww>=70){
                        int n=mode==1?3:mode==2?8:mode==3?1:denseGallery?8:5;
                        int rows=mode==3?3:2;
                        int pw=Math.min(ww-20,240),ph=hh-36;
                        int tw=Math.max(2,pw/n),th=Math.max(2,ph/rows);
                        for(int row=0;row<rows;row++)for(int col=0;col<n;col++){
                            int sx=xx+10+col*tw,sy=yy+31+row*th;
                            if(mode==3){
                                softTile(g,sx,sy+2,Math.max(1,tw/3-4),Math.max(1,th-4),0xff34454b);
                                for(int j=0;j<6;j++){
                                    int ix=sx+tw/2+j*Math.max(1,tw/13);
                                    softTile(g,ix,sy+2,Math.max(2,tw/15),Math.max(2,th-4),j==2?MUTED:GREEN);
                                }
                            }else{
                                int size=Math.min(10,Math.min(tw-2,th-3));
                                if(size>0)textureRegion(g,smoothTexture(col%3==0?GOLD:ACCENT),
                                    sx+(tw-size)/2,sy,size,size,0,0,32,32,32,32);
                            }
                        }
                    }'''+s[b:]
# Preserve short-height usability: reduce the preview card height based on
# actual space above the page-size controls, instead of a fixed minimum.
swap('h=Math.max(16,Math.min(82,(height-172)/2-4));',
     'h=Math.max(1,Math.min(82,(height-162)/2));')
# Avoid clipped labels on extremely small cards.
swap('line(g,(selected?"✓ ":"")+modeTitle(mode),xx+8,yy+7,ww-16,selected?ACCENT:TEXT);',
     'if(hh>=16)line(g,(selected?"✓ ":"")+modeTitle(mode),xx+8,yy+Math.min(7,(hh-9)/2),ww-16,selected?ACCENT:TEXT);')
p.write_text(s)

# Generate every literal palette color used by the current UI. Dynamic
# semantic colors are selected from these same constants. Keep the existing
# files untouched; generate only missing ones with the exact same coverage.
out=root/'src/main/resources/assets/nexus/textures/gui/smooth'
coverage=[]
for y in range(32):
    for x in range(32):
        coverage.append(sum((x+(i+.5)/4-16)**2+(y+(j+.5)/4-16)**2<=256
                            for i in range(4) for j in range(4))/16)
def chunk(tag,data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
colors={int(m,16) for m in re.findall(r'(?<![0-9a-fA-F])0x([0-9a-fA-F]{8})(?![0-9a-fA-F])',s)}
for c in colors:
    path=out/f'{c:x}.png'
    if path.exists():continue
    a,r,g,b=(c>>24)&255,(c>>16)&255,(c>>8)&255,c&255
    data=b''.join(b'\0'+bytes(v for x in range(32) for v in (r,g,b,round(a*coverage[y*32+x]))) for y in range(32))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',32,32,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))
    path.with_name(path.name+'.mcmeta').write_text(json.dumps({'texture':{'blur':True,'clamp':True}}))
# Fail the build if a palette texture required by the new panel path is missing.
for c in (0xff34454b,0xff172d32,0xff203138,0xff79e4df,0xff75e4a0,0xff9caeb8,0xffe6be65):
    assert (out/f'{c:x}.png').is_file(),hex(c)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc23','0.1.0-rc24'))
print('NEXUS RC24 antialiased panels, meters and display settings applied')
