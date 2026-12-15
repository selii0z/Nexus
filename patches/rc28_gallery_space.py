from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Preserve the usual layout on small windows. On wide screens, four filters
# and four selection controls fit on one row, freeing a further 22 GUI units.
swap('private int toolbarY(int y){return y-Math.max(0,(y-30)/24)*2-(y>=102?22:0)+(gridX==12?24:0);}',
     '''private boolean wideGalleryToolbar(){return !advanced&&!compact&&gridMode==0&&gridX>12&&toolbarWidth()>=800;}
    private int toolbarY(int y){
        if(wideGalleryToolbar()&&y==102)return 52;
        return y-Math.max(0,(y-30)/24)*2-(y>=102?22:0)+(gridX==12?24:0);
    }
    private int selectionToolbarX(int x,int bw){return toolbarX(x)+(wideGalleryToolbar()?4*(bw+2):0);}''')
swap('top=(advanced?188:100)+(gridX==12?24:0)+(compact?12:0);',
     'top=(advanced?188:wideGalleryToolbar()?78:100)+(gridX==12?24:0)+(compact?12:0);')
swap('int bw=Math.max(44,(toolbarWidth()-6)/4);',
     'int bw=wideGalleryToolbar()?(toolbarWidth()-14)/8:Math.max(44,(toolbarWidth()-6)/4);')
swap('int rw=Math.max(44,(toolbarWidth()-6)/4);',
     'int rw=wideGalleryToolbar()?bw:Math.max(44,(toolbarWidth()-6)/4);')
# Limit the coordinate changes to the first, non-advanced toolbar block.
a=s.index('        if(!advanced){',s.index('    @Override protected void init(){'))
b=s.index('        }else{',a)
part=s[a:b]
for x in ('12','14+rw','16+2*rw','18+3*rw'):
    anchor='toolbarX('+x+'),toolbarY(102),rw,'
    assert part.count(anchor)==1,anchor
    part=part.replace(anchor,'selectionToolbarX('+x+',rw),toolbarY(102),rw,')
s=s[:a]+part+s[b:]

# Optional full-width collection. The existing inspector is still on by
# default, and all exact values remain accessible via the hover tooltip.
swap('private boolean prefsLoaded=false,prefsWritable=true,denseGallery=false,smoothFont=true;',
     'private boolean prefsLoaded=false,prefsWritable=true,denseGallery=false,smoothFont=true,showInspector=true;')
swap('smoothFont=Boolean.parseBoolean(props.getProperty("smoothFont","true"));',
     'smoothFont=Boolean.parseBoolean(props.getProperty("smoothFont","true"));\n            showInspector=Boolean.parseBoolean(props.getProperty("showInspector","true"));')
swap('props.setProperty("smoothFont",""+smoothFont);',
     'props.setProperty("smoothFont",""+smoothFont);props.setProperty("showInspector",""+showInspector);')
swap('private boolean hasInspector(){return width>=720&&height>=340&&!compact&&!advanced;}',
     'private boolean hasInspector(){return showInspector&&width>=720&&height>=340&&!compact&&!advanced;}')
swap('''int fontW=Math.max(1,width-24);
        btn(smoothFont?"Police : lisse":"Police : Minecraft",12,77,fontW,()->{smoothFont=!smoothFont;saveDisplayPrefs();rebuildWidgets();});''',
     '''int fontW=Math.max(1,(width-28)/2);
        btn(smoothFont?"Police : lisse":"Police : Minecraft",12,77,fontW,()->{smoothFont=!smoothFont;saveDisplayPrefs();rebuildWidgets();});
        btn(showInspector?"Inspection : oui":"Inspection : non",16+fontW,77,fontW,()->{
            showInspector=!showInspector;scroll=0;saveDisplayPrefs();rebuildWidgets();
        });''')
p.write_text(s)

# Verify the eight controls fit across the same toolbar width and end above
# the first gallery row. No coordinates of the old narrow layout change.
for width in range(800,2401):
    bw=(width-14)//8
    starts=[i*(bw+2) for i in range(8)]
    assert all(starts[i]+bw<=starts[i+1] for i in range(7))
    assert starts[-1]+bw<=width
assert 52+20<=78-4
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc27','0.1.0-rc28'))
print('NEXUS RC28 responsive two-row toolbar and optional full-width gallery')
