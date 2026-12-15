from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Remove the composite corners which show dark blocks in the RC30 screenshot.
# Flat panels have no separate texture quads, seams, bevels or shadow.
a=s.index('    private void softTile(')
b=s.index('    private void ivDot(',a)
s=s[:a]+'''    private void softTile(GuiGraphics g,int x,int y,int w,int h,int color){
        if(w<=0||h<=0)return;
        g.fill(x,y,x+w,y+h,color);
    }
'''+s[b:]
# Migrate former Grande / Mosaïque preferences to the unified gallery.
swap('compact=mode==3;gridMode=compact?0:mode;sizeIndex=pageIndex;',
     'compact=mode==3;gridMode=0;sizeIndex=pageIndex;')
swap('denseGallery=Boolean.parseBoolean(props.getProperty("denseGallery","false"));',
     'denseGallery=mode==2||Boolean.parseBoolean(props.getProperty("denseGallery","false"));')
swap('compact=mode==3;gridMode=compact?0:mode;viewsOpen=false;scroll=0;saveDisplayPrefs();rebuildWidgets();',
     'compact=mode==3;gridMode=0;if(!compact)denseGallery=mode==2;viewsOpen=false;scroll=0;saveDisplayPrefs();rebuildWidgets();')
swap('private String viewName(){return compact?"Élevage":switch(gridMode){case 1->"Grande";case 2->"Mosaïque";default->denseGallery?"Galerie compacte":"Galerie";};}',
     'private String viewName(){return compact?"Élevage":denseGallery?"Galerie compacte":"Galerie";}')
swap('private int rowHeight(){return compact?24:switch(gridMode){case 1->82;case 2->54;default->denseGallery?63:79;};}',
     'private int rowHeight(){return compact?24:denseGallery?63:79;}')
swap('private int preferredCardWidth(){return switch(gridMode){case 1->154;case 2->64;default->denseGallery?66:92;};}',
     'private int preferredCardWidth(){return denseGallery?66:92;}')
# Keep the already working two density buttons and replace the old mode
# preview grid with a single breeding button. Preserve the page-size controls.
a=s.index('        int w=Math.max(1,(width-28)/2),h=',s.index('    private void initViews(){'))
import re
m=re.search(r'(?m)^        int bw=.*?/5.*?;\s*
assert 'modeTitle' in s[a:b] and 'addRenderableWidget(b);' in s[a:b]
s=s[:a]+'''        btn((compact?"✓ ":"")+"Élevage — valeurs IV détaillées",12,104,Math.max(1,width-24),()->chooseView(3));
'''+s[b:]
# No native black storage-slot grid in breeding or gallery.
import re
s,n=re.subn(r'(?m)^([ \t]*)textureRegion\(g,pcTexture\("pc_screen_grid"\),gridX,top,gridWidth\(\),height-46-top,0,0,160,133,160,133\);[ \t]*$',r'\1g.fill(gridX,top,gridRight(),height-46,0xff18252a);',s)
assert n>=1,n
# Add a small portrait before the breeding list name, using the same actual
# Pokemon render path as the main gallery. Reserve space so labels never overlap.
a=s.index('            String label=(selection.contains(p.id())?')
b=s.index('\n',a)
line=s[a:b]
assert 'compact?cardW/3-12' in line and 'x+6,y+5' in line,line
line=line.replace('compact?cardW/3-12','compact?cardW/3-(models?44:24)').replace('x+6,y+5','x+(compact&&models?25:6),y+5')
s=s[:a]+'''            if(compact&&models)portraitAt(g,p,x+4,y+1,1.125f);
'''+line+s[b:]
# Keep a single continuous backdrop in breeding mode, with no inherited
# inventory-cell texture. Preserve the six precise values and every action.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc30','0.1.0-rc31'))
print('NEXUS RC31: two unified gallery densities, breeding portraits, flat shadow-free panels and migrated settings')
,s[a:])
assert m, 'Page size control not found'
b=a+m.start()
assert 'modeTitle' in s[a:b] and 'addRenderableWidget(b);' in s[a:b]
s=s[:a]+'''        btn((compact?"✓ ":"")+"Élevage — valeurs IV détaillées",12,104,Math.max(1,width-24),()->chooseView(3));
'''+s[b:]
# No native black storage-slot grid in breeding or gallery.
import re
s,n=re.subn(r'(?m)^([ \t]*)textureRegion\(g,pcTexture\("pc_screen_grid"\),gridX,top,gridWidth\(\),height-46-top,0,0,160,133,160,133\);[ \t]*$',r'\1g.fill(gridX,top,gridRight(),height-46,0xff18252a);',s)
assert n>=1,n
# Add a small portrait before the breeding list name, using the same actual
# Pokemon render path as the main gallery. Reserve space so labels never overlap.
a=s.index('            String label=(selection.contains(p.id())?')
b=s.index('\n',a)
line=s[a:b]
assert 'compact?cardW/3-12' in line and 'x+6,y+5' in line,line
line=line.replace('compact?cardW/3-12','compact?cardW/3-(models?44:24)').replace('x+6,y+5','x+(compact&&models?25:6),y+5')
s=s[:a]+'''            if(compact&&models)portraitAt(g,p,x+4,y+1,1.125f);
'''+line+s[b:]
# Keep a single continuous backdrop in breeding mode, with no inherited
# inventory-cell texture. Preserve the six precise values and every action.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc30','0.1.0-rc31'))
print('NEXUS RC31: two unified gallery densities, breeding portraits, flat shadow-free panels and migrated settings')
