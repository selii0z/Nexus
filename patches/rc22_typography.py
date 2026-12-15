from pathlib import Path
import math,struct,zlib,sys,json,shutil
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Isolated scalable font: the Font object resolves the default font only
# within this screen, preserving all other resource-pack font identifiers.
swap('private boolean prefsLoaded=false,prefsWritable=true,denseGallery=false;',
     '''private boolean prefsLoaded=false,prefsWritable=true,denseGallery=false,smoothFont=true;
    private static final ResourceLocation UI_FONT=ResourceLocation.fromNamespaceAndPath("nexus","ui");
    private void configureScreenFont(){
        var original=Minecraft.getInstance().font;
        if(!smoothFont||Minecraft.getInstance().getResourceManager().getResource(
            ResourceLocation.fromNamespaceAndPath("nexus","font/ui.json")).isEmpty()){
            font=original;return;
        }
        try{
            font=new net.minecraft.client.gui.Font(id->original.getFontSet(
                id.equals(net.minecraft.network.chat.Style.DEFAULT_FONT)?UI_FONT:id),false);
            // Resolve once during init so the fallback also handles a missing font set.
            font.width("NEXUS Élevage 31");
        }catch(RuntimeException|LinkageError ex){font=original;}
    }''')
swap('denseGallery=Boolean.parseBoolean(props.getProperty("denseGallery","false"));',
     'denseGallery=Boolean.parseBoolean(props.getProperty("denseGallery","false"));\n            smoothFont=Boolean.parseBoolean(props.getProperty("smoothFont","true"));')
swap('props.setProperty("denseGallery",""+denseGallery);',
     'props.setProperty("denseGallery",""+denseGallery);props.setProperty("smoothFont",""+smoothFont);')
swap('loadDisplayPrefs();zoneButton=null;pageJumpButton=null;scrollingBar=false;',
     'loadDisplayPrefs();configureScreenFont();zoneButton=null;pageJumpButton=null;scrollingBar=false;')
# A standalone typography control, on its own row so small screens don't overlap.
swap('int densityW=Math.max(1,(width-28)/2);','''int fontW=Math.max(1,width-24);
        btn(smoothFont?"Police : lisse":"Police : Minecraft",12,77,fontW,()->{smoothFont=!smoothFont;saveDisplayPrefs();rebuildWidgets();});
        int densityW=Math.max(1,(width-28)/2);''')
swap('h=Math.max(20,Math.min(94,(height-148)/2-4));','h=Math.max(16,Math.min(82,(height-172)/2-4));')
swap('y=80+(i/2)*(h+4);','y=104+(i/2)*(h+4);')
# Avoid low-resolution pictograms. Use original vector-shaped, alpha-covered
# white icons tinted at render time. The color state is always restored.
a=s.index('    private void drawNavIcon(')
b=s.index('    private static final int PANEL=',a)
s=s[:a]+'''    private static final ResourceLocation[] UI_ICONS=new ResourceLocation[12];
    static{
        for(int i=0;i<UI_ICONS.length;i++)
            UI_ICONS[i]=ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/icon_"+i+".png");
    }
    private void drawNavIcon(GuiGraphics g,int kind,int x,int y,int c){
        var icon=UI_ICONS[Math.max(0,Math.min(UI_ICONS.length-1,kind))];
        g.setColor(((c>>16)&255)/255f,((c>>8)&255)/255f,(c&255)/255f,((c>>>24)&255)/255f);
        try{textureRegion(g,icon,x,y,10,10,0,0,40,40,40,40);}
        finally{g.setColor(1f,1f,1f,1f);}
    }
'''+s[b:]
swap('''        g.fill(x+2,y,x+7,y+1,c);g.fill(x+1,y+1,x+2,y+5,c);g.fill(x+7,y+1,x+8,y+5,c);
        g.fill(x,y+4,x+9,y+10,c);g.fill(x+4,y+6,x+5,y+9,0xff243139);''','''        g.setColor(((c>>16)&255)/255f,((c>>8)&255)/255f,(c&255)/255f,1f);
        try{textureRegion(g,ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/lock.png"),x,y,9,10,0,0,36,40,36,40);}
        finally{g.setColor(1f,1f,1f,1f);}''') if 'g.fill(x+4,y+6,x+5,y+9,0xff243139);' in s else None
# The smoother female/male symbols keep the recognizable colors and dimensions.
swap('ResourceLocation.fromNamespaceAndPath("cobblemon","textures/gui/pc/gender_icon_male.png")',
     'ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/male.png")')
swap('ResourceLocation.fromNamespaceAndPath("cobblemon","textures/gui/pc/gender_icon_female.png")',
     'ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/female.png")')
swap('if(icon!=null)g.blit(icon,x,y,0f,0f,6,8,6,8);','if(icon!=null)textureRegion(g,icon,x,y,6,8,0,0,24,32,24,32);')
swap('if(icon!=null)g.blit(icon,xx+cw-10,yy+3,0f,0f,6,8,6,8);','if(icon!=null)textureRegion(g,icon,xx+cw-10,yy+3,6,8,0,0,24,32,24,32);')
swap('g.blit(label.endsWith("Mâle")?MALE_ICON:FEMALE_ICON,left,y+6,0f,0f,6,8,6,8);',
     'textureRegion(g,label.endsWith("Mâle")?MALE_ICON:FEMALE_ICON,left,y+6,6,8,0,0,24,32,24,32);')
# Filter icon: use a custom scalable sliders glyph rather than a stretched
# low-res Cobblemon texture. Keep native arrows and the actual Pokemon models.
swap('else if(filterIcon)g.blit(pcTexture("pc_icon_filter"),x+4,y+2,0f,hot||chosen?16f:0f,16,16,16,32);',
     'else if(filterIcon)drawNavIcon(g,8,x+6,y+5,hot||chosen?ACCENT:0xff94aeb8);')
p.write_text(s)

# ModDevGradle automatically reads this file. No patch to the global font
# resources, only access to the existing font-set resolver.
at=root/'src/main/resources/META-INF/accesstransformer.cfg'
at.write_text('public net.minecraft.client.gui.Font getFontSet(Lnet/minecraft/resources/ResourceLocation;)Lnet/minecraft/client/gui/font/FontSet;\n')
fontdir=root/'src/main/resources/assets/nexus/font'
fontdir.mkdir(parents=True,exist_ok=True)
font_source=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
license_source=Path('/usr/share/doc/fonts-dejavu-core/copyright')
assert font_source.is_file() and license_source.is_file(),'Install the redistributable fonts-dejavu-core package on the build runner'
shutil.copyfile(font_source,fontdir/'ui.ttf')
shutil.copyfile(license_source,root/'src/main/resources/META-INF/LICENSE-DejaVu.txt')
(fontdir/'ui.json').write_text(json.dumps({'providers':[
    {'type':'ttf','file':'nexus:ui.ttf','size':9.5,'oversample':4.0,'shift':[0.0,0.0]},
    {'type':'reference','id':'minecraft:default'}]},indent=2))

# Original geometry drawn with analytic supersampling, not pixel masks.
out=root/'src/main/resources/assets/nexus/textures/gui/smooth'
out.mkdir(parents=True,exist_ok=True)
def png(path,w,h,pixel):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    data=b''.join(b'\0'+bytes(v for x in range(w) for v in pixel(x,y)) for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))
def distance(x,y,a,b):
    ax,ay=a;bx,by=b;dx=bx-ax;dy=by-ay
    t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy))) if dx or dy else 0
    return math.hypot(x-ax-t*dx,y-ay-t*dy)
def stroke(points,th=.95):
    return lambda x,y:any(distance(x,y,a,b)<=th/2 for a,b in zip(points,points[1:]))
def ring(cx,cy,r,th=.95):
    return lambda x,y:abs(math.hypot(x-cx,y-cy)-r)<=th/2
def disk(cx,cy,r):
    return lambda x,y:math.hypot(x-cx,y-cy)<=r
def box(x,y,w,h):
    return stroke([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)])
def combine(*parts):return lambda x,y:any(part(x,y) for part in parts)
icons=[
 combine(box(1.2,1.5,7.6,7),stroke([(1.2,5),(8.8,5)]),stroke([(3,3.2),(7,3.2)]),stroke([(3,6.8),(7,6.8)])),
 combine(*[disk(x,y,.95) for x in (2,5,8) for y in (2,5,8)]),
 stroke([(1,8.2),(1,2.1),(4.1,2.1),(5.2,3.3),(9,3.3),(9,8.2),(1,8.2)]),
 combine(stroke([(2,1),(3,3),(7,7),(8,9)]),stroke([(8,1),(7,3),(3,7),(2,9)]),stroke([(3,3),(7,3)]),stroke([(3,7),(7,7)])),
 combine(box(2,1,6,8),stroke([(3.5,3),(6.5,3)]),stroke([(3.5,5),(6.5,5)]),stroke([(3.5,7),(6.5,7)])),
 combine(*[stroke([(3,y),(8.5,y)]) for y in (2,5,8)],*[disk(1.3,y,.6) for y in (2,5,8)]),
 combine(box(1,1.5,8,7),ring(3.2,4.2,1.1),ring(6.8,4.2,1.1),stroke([(3,7),(7,7)])),
 combine(*[ring(x,y,1.1,.85) for x in (2,5,8) for y in (3,7)]),
 combine(stroke([(1,2.5),(9,2.5)]),stroke([(1,7.5),(9,7.5)]),disk(3,2.5,1.1),disk(7,7.5,1.1)),
 stroke([(5,.7),(6,3.6),(9.2,5),(6,6.4),(5,9.3),(4,6.4),(.8,5),(4,3.6),(5,.7)],1.0),
 stroke([(1,3.5),(3,1.5),(7,1.5),(9,3.5),(5,9),(1,3.5),(9,3.5)],1.0),
 combine(ring(5,5,4),ring(5,5,2.4),disk(5,5,.75))
]
def raster(path,w,h,predicate,color=(255,255,255)):
    def pixel(x,y):
        a=sum(predicate((x+(i+.5)/3)/4,(y+(j+.5)/3)/4) for i in range(3) for j in range(3))
        return *color,round(255*a/9)
    png(path,w,h,pixel)
for i,shape in enumerate(icons):raster(out/f'icon_{i}.png',40,40,shape)
raster(out/'lock.png',36,40,combine(box(1,4,7,5),stroke([(2.5,4),(2.5,2.7),(3.3,1.3),(5.7,1.3),(6.5,2.7),(6.5,4)]),stroke([(4.5,6),(4.5,7.2)])))
raster(out/'male.png',24,32,combine(ring(2.4,5.1,1.8,.85),stroke([(3.7,3.8),(5.1,2.2),(5.1,4),(5.1,2.2),(3.3,2.2)],.85)),(97,192,226))
raster(out/'female.png',24,32,combine(ring(3,2.6,1.9,.85),stroke([(3,4.5),(3,7.2)],.85),stroke([(1.6,6),(4.4,6)],.85)),(239,126,145))
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc21','0.1.0-rc22'))
print('NEXUS RC22 isolated scalable typography and vector-shaped icons applied')
