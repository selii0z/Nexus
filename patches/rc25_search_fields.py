from pathlib import Path
import math,struct,zlib,json,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Central factory for every search, rename, profile and number field.
# Keep the original EditBox editing, focus, responder and validation logic.
n=s.count('new EditBox(font,')
assert n>=5,n
s=s.replace('new EditBox(font,','smoothField(')
anchor='    private void field(String hint,String value,int x,int y,int w,java.util.function.Consumer<String> action){'
swap(anchor,'''    private EditBox smoothField(int x,int y,int w,int h,Component message){
        return new NexusEditBox(x,y,w,h,message);
    }
    private final class NexusEditBox extends EditBox {
        private final int outerX,outerY,outerW,outerH;
        NexusEditBox(int x,int y,int w,int h,Component message){
            super(NexusScreen.this.font,x+5,y+Math.max(1,(h-9)/2),Math.max(1,w-10),
                  Math.max(1,h-Math.max(1,(h-9)/2)),message);
            outerX=x;outerY=y;outerW=w;outerH=h;
            setBordered(false);
            setTextColor(TEXT);setTextColorUneditable(MUTED);
        }
        private boolean inside(double x,double y){
            return x>=outerX&&x<outerX+outerW&&y>=outerY&&y<outerY+outerH;
        }
        @Override public void renderWidget(GuiGraphics g,int mx,int my,float delta){
            if(!visible)return;
            int edge=isFocused()?0xff5b9e9d:inside(mx,my)?0xff466369:0xff34454b;
            softTile(g,outerX,outerY,outerW,outerH,edge);
            if(outerW>2&&outerH>2)softTile(g,outerX+1,outerY+1,outerW-2,outerH-2,0xff19272d);
            super.renderWidget(g,mx,my,delta);
        }
        @Override public boolean mouseClicked(double mx,double my,int button){
            if(button==0&&inside(mx,my)&&active&&visible){
                // The visual padding remains clickable; the caret uses the
                // real inset text bounds instead of the decorative frame.
                double xx=Math.max(getX(),Math.min(getX()+getWidth()-1,mx));
                double yy=Math.max(getY(),Math.min(getY()+getHeight()-1,my));
                return super.mouseClicked(xx,yy,button);
            }
            return super.mouseClicked(mx,my,button);
        }
    }
'''+anchor)

# Harmonize filter group heights and separate labels from their controls.
swap('private int filterStep(){return wideFilters()?Math.max(34,Math.min(49,(height-80)/3)):Math.max(32,Math.min(40,(height-72)/4));}',
     'private int filterStep(){return wideFilters()?Math.max(39,Math.min(49,(height-80)/3)):Math.max(38,Math.min(46,(height-72)/4));}')
swap('btn(label,filterX(group)+6+index*(bw+3),filterY(group)+12,bw,action);',
     'btn(label,filterX(group)+6+index*(bw+3),filterY(group)+14,bw,action);')
swap('panel(g,x,y,w,Math.min(36,filterStep()-1),EDGE);',
     'panel(g,x,y,w,Math.min(38,filterStep()-1),EDGE);')
swap('line(g,labels[i],x+6,y+3,w-12,ACCENT);',
     'line(g,labels[i],x+7,y+3,w-14,MUTED);')
# Avoid an oversized selected underline on very short buttons and soften it.
swap('if(chosen)g.fill(x+5,y+h-2,x+w-5,y+h-1,ACCENT);',
     'if(chosen&&w>12)softTile(g,x+5,y+h-3,w-10,2,ACCENT);')
# Avoid drawing a raw pixel strip on hover or next to the active navigation.
swap('if(chosen)g.fill(x+2,y+4,x+4,y+h-4,ACCENT);',
     'if(chosen&&h>8)softTile(g,x+2,y+4,2,h-8,ACCENT);')
p.write_text(s)

# Produce the same anti-aliased corner resources as RC24 for new UI colors.
out=root/'src/main/resources/assets/nexus/textures/gui/smooth'
coverage=[sum((x+(i+.5)/4-16)**2+(y+(j+.5)/4-16)**2<=256
              for i in range(4) for j in range(4))/16 for y in range(32) for x in range(32)]
def chunk(tag,data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
for c in (0xff5b9e9d,0xff466369,0xff19272d):
    a,r,g,b=(c>>24)&255,(c>>16)&255,(c>>8)&255,c&255
    data=b''.join(b'\0'+bytes(v for x in range(32) for v in (r,g,b,round(a*coverage[y*32+x]))) for y in range(32))
    path=out/f'{c:x}.png'
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',32,32,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))
    path.with_name(path.name+'.mcmeta').write_text(json.dumps({'texture':{'blur':True,'clamp':True}}))
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc24','0.1.0-rc25'))
print(f'NEXUS RC25: {n} input sites use rounded, inset search fields; filter spacing improved')
