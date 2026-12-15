from pathlib import Path
import math,struct,zlib,json,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Explicit alpha blending for our anti-aliased sprites. Native Pokemon models
# and Cobblemon resource-pack textures retain their original render path.
swap('''        g.pose().pushPose();g.pose().translate(x,y,0);g.pose().scale(w/(float)rw,h/(float)rh,1);
        g.blit(texture,0,0,(float)u,(float)v,rw,rh,tw,th);g.pose().popPose();''','''        boolean smooth=texture.getNamespace().equals("nexus")&&texture.getPath().startsWith("textures/gui/smooth/");
        if(smooth){
            com.mojang.blaze3d.systems.RenderSystem.enableBlend();
            com.mojang.blaze3d.systems.RenderSystem.defaultBlendFunc();
        }
        g.pose().pushPose();
        try{
            g.pose().translate(x,y,0);g.pose().scale(w/(float)rw,h/(float)rh,1);
            g.blit(texture,0,0,(float)u,(float)v,rw,rh,tw,th);
        }finally{
            g.pose().popPose();
            if(smooth)com.mojang.blaze3d.systems.RenderSystem.disableBlend();
        }''')
swap('''    private static ResourceLocation smoothTexture(int color){
        return ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/"+Integer.toHexString(color)+".png");
    }''','''    private static final Map<Integer,ResourceLocation> SMOOTH_TEXTURES=new HashMap<>();
    private static ResourceLocation smoothTexture(int color){
        return SMOOTH_TEXTURES.computeIfAbsent(color,c->ResourceLocation.fromNamespaceAndPath(
            "nexus","textures/gui/smooth/"+Integer.toHexString(c)+".png"));
    }
    private static final ResourceLocation PORTRAIT_BACKDROP=ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/portrait_backdrop.png");
    private static final ResourceLocation ARROW_LEFT=ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/arrow_left.png");
    private static final ResourceLocation ARROW_RIGHT=ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/arrow_right.png");
    private void portraitBackdrop(GuiGraphics g,int x,int y,int w,int h){
        textureRegion(g,PORTRAIT_BACKDROP,x,y,w,h,0,0,192,192,192,192);
    }''')
# Keep inspection layout but remove the old black square and stretched art.
swap('''            g.fill(x+5,y+21,x+w-5,y+21+portraitH,0xff14191b);
            textureRegion(g,PC_PORTRAIT,x+(w-portraitH)/2,y+21,portraitH,portraitH,0,0,66,66,66,66);''',
     '''            portraitBackdrop(g,x+(w-portraitH)/2,y+21,portraitH,portraitH);''')
swap('textureRegion(g,PC_PORTRAIT,x+6,76+dy,ps,ps,0,0,66,66,66,66);',
     'portraitBackdrop(g,x+6,76+dy,ps,ps);')
swap('''        g.fill(x+4,y+4,x+48,y+48,0xff14191b);
        textureRegion(g,PC_PORTRAIT,x+4,y+4,44,44,0,0,66,66,66,66);''',
     '        portraitBackdrop(g,x+4,y+4,44,44);')
# The green scrollbar has soft corners and remains within the existing hitbox.
swap('softTile(g,scrollX(),top,4,track,0xff2e3b43);',
     'softTile(g,scrollX(),top,4,track,0xff203138);')
# Replace the original pixelated chevrons, retain their direction and hitbox.
swap('''                panel(g,x,y,w,h,available&&isHoveredOrFocused()?ACCENT:EDGE);
                int ix=x+(w-14)/2,iy=y+(h-14)/2;
                g.blit(pcTexture(previous?"pc_arrow_previous":"pc_arrow_next"),ix,iy,0f,available?14f:0f,14,14,14,28);''',
     '''                softTile(g,x,y,w,h,available&&isHoveredOrFocused()?0xff30484f:0xff233238);
                int ix=x+(w-10)/2,iy=y+(h-10)/2;
                float shade=available?0.86f:0.35f;
                g.setColor(shade,shade,shade,1f);
                try{textureRegion(g,previous?ARROW_LEFT:ARROW_RIGHT,ix,iy,10,10,0,0,40,40,40,40);}
                finally{g.setColor(1f,1f,1f,1f);}''')
# Compact gallery: reserve enough space for all six markers even with the
# wider vector font. No numeric raw IVs are ever drawn in this mode.
swap('int dotWidth=5,step=denseGallery?6:7,groupWidth=5*step+dotWidth+4+scoreWidth;',
     'int dotWidth=denseGallery?4:5,step=denseGallery?5:7,groupWidth=5*step+dotWidth+4+scoreWidth;')
swap('''    private void ivDot(GuiGraphics g,int x,int y,boolean perfect){
        textureRegion(g,smoothTexture(perfect?GREEN:0xff4b6269),x,y,5,5,0,0,32,32,32,32);
    }''','''    private void ivDot(GuiGraphics g,int x,int y,boolean perfect){
        int size=denseGallery?4:5;
        textureRegion(g,smoothTexture(perfect?GREEN:0xff4b6269),x,y,size,size,0,0,32,32,32,32);
    }''')
# Settings identify compact density in the header without adding another button.
swap('private String viewName(){return compact?"Élevage":switch(gridMode){case 1->"Grande";case 2->"Mosaïque";default->"Galerie";};}',
     'private String viewName(){return compact?"Élevage":switch(gridMode){case 1->"Grande";case 2->"Mosaïque";default->denseGallery?"Galerie compacte":"Galerie";};}')
p.write_text(s)

# Use linear texture sampling on the high resolution GUI sprites only.
# Minecraft's simple texture metadata supports blur and clamp flags.
out=root/'src/main/resources/assets/nexus/textures/gui/smooth'
def png(path,w,h,pixel):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    data=b''.join(b'\0'+bytes(v for x in range(w) for v in pixel(x,y)) for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))
def glow(x,y):
    # A quiet, feathered pool of teal light without any hard outer edge.
    d=((x-95.5)/96)**2+((y-95.5)/96)**2
    a=round(120*max(0,1-d)**2)
    return 57,110,117,a
png(out/'portrait_backdrop.png',192,192,glow)
def dist(x,y,a,b):
    ax,ay=a;bx,by=b;dx=bx-ax;dy=by-ay
    t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(x-ax-t*dx,y-ay-t*dy)
def arrow(x,y,left):
    a,b,c=((25,7),(14,20),(25,33)) if left else ((15,7),(26,20),(15,33))
    n=sum(min(dist(x+(i+.5)/4,y+(j+.5)/4,a,b),dist(x+(i+.5)/4,y+(j+.5)/4,b,c))<=2.4 for i in range(4) for j in range(4))
    return 255,255,255,round(255*n/16)
for left in (True,False):
    png(out/('arrow_left.png' if left else 'arrow_right.png'),40,40,lambda x,y:arrow(x,y,left))
for tex in out.glob('*.png'):
    tex.with_name(tex.name+'.mcmeta').write_text(json.dumps({'texture':{'blur':True,'clamp':True}}))
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc22','0.1.0-rc23'))
print('NEXUS RC23 linear texture sampling, feathered portrait backdrop, compact marker alignment and smooth arrows')
