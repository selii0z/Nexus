from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
# The direct IV selector replaces the redundant row of individual stat buttons.
import re
s,n=re.subn(r'        for\(int i=0;i<6;i\+\+\)\{final int index=i;int w=Math.max\(23,toolbarWidth\(\)/6\);btn\(\(\(mask&\(1<<i\)\)!=0\?"✓ ":""\)\+LABELS\[i\],toolbarX\(12\+i\*w\),toolbarY\(78\),w-2,\(\)->\{mask\^=1<<index;apply\(true\);rebuildWidgets\(\);\}\);\}\n','',s)
assert n==1, "Redundant IV row not found"
swap('private int toolbarY(int y){return y-Math.max(0,(y-30)/24)*2+(gridX==12?24:0);}', 'private int toolbarY(int y){return y-Math.max(0,(y-30)/24)*2-(y>=102?22:0)+(gridX==12?24:0);}')
swap('top=(advanced?210:122)+(gridX==12?24:0)+(compact?12:0);','top=(advanced?188:100)+(gridX==12?24:0)+(compact?12:0);')
# Select page size directly, within the display settings screen.
swap('btn(pageSize()==Integer.MAX_VALUE?"Tout":pageSize()+" / page",toolbarX(18+3*bw),toolbarY(54),bw,()->{sizeIndex=(sizeIndex+1)%SIZES.length;region=0;apply(true);saveDisplayPrefs();rebuildWidgets();});','btn(pageSize()==Integer.MAX_VALUE?"Tout":pageSize()+" / page",toolbarX(18+3*bw),toolbarY(54),bw,this::openViews);')
swap('int w=Math.max(1,(width-28)/2),h=Math.max(32,Math.min(94,(height-84)/2-4));','int w=Math.max(1,(width-28)/2),h=Math.max(24,Math.min(94,(height-124)/2-4));')
swap('''            addRenderableWidget(b);
        }
    }
    private void renderViews''','''            addRenderableWidget(b);
        }
        int bw=Math.max(1,(width-32)/5);
        for(int i=0;i<SIZES.length;i++){
            final int index=i;
            btn((sizeIndex==i?"✓ ":"")+(SIZES[i]==Integer.MAX_VALUE?"Tout":""+SIZES[i]),12+i*(bw+2),height-42,bw,()->{
                sizeIndex=index;region=0;apply(true);saveDisplayPrefs();rebuildWidgets();
            });
        }
    }
    private void renderViews''')
swap('sectionHeader(g,"MODES D’AFFICHAGE","");','sectionHeader(g,"MODES D’AFFICHAGE","");line(g,"POKÉMON PAR PAGE",12,height-54,width-24,ACCENT);')
# Avoid large portraits drawing across the IV labels. Standard grid stays dense.
swap('g.drawString(font,stat,sx+Math.max(0,(sw-font.width(stat))/2),y+28,0xff94aeb8,false);','g.drawString(font,stat,sx+Math.max(0,(sw-font.width(stat))/2),y+(gridMode==1?35:28),0xff94aeb8,false);')
swap('g.fill(sx,y+38,sx+sw-1,y+49,iv==31?0xff245344:0xff293d49);','g.fill(sx,y+(gridMode==1?45:38),sx+sw-1,y+(gridMode==1?56:49),iv==31?0xff245344:0xff293d49);')
swap('g.drawString(font,num,sx+(sw-font.width(num))/2,y+40,iv==31?0xff8ef2ae:0xffd5e0e5,false);','g.drawString(font,num,sx+(sw-font.width(num))/2,y+(gridMode==1?47:40),iv==31?0xff8ef2ae:0xffd5e0e5,false);')
swap('line(g,nat+" / "+talent,x+6,y+52,cardW-14,0xffb3c9ce);','line(g,nat+" / "+talent,x+6,y+(gridMode==1?59:52),cardW-14,0xffb3c9ce);')
swap('x+6,y+65,cardW-14,protectedForRelease(p)?GOLD:MUTED);','x+6,y+69,cardW-14,protectedForRelease(p)?GOLD:MUTED);')
# Make each screen's top bar identifiable without adding large images that cover the grid.
swap('line(g,"N E X U S  /  "+title,12,9,Math.max(1,width-24),ACCENT);','''int kind=switch(title){case "GÉNÉTIQUE"->3;case "PROFILS"->4;case "BOÎTES INTELLIGENTES"->1;case "ORGANISATION"->2;case "ÉQUIPE"->7;case "FICHE POKÉMON","COMPARATEUR PVP"->6;case "MODES D’AFFICHAGE"->5;case "FILTRES RAPIDES"->8;default->0;};
        g.fill(8,4,26,22,0xff24434d);
        drawNavIcon(g,kind,12,8,ACCENT);
        int right=width>=440?106:10;
        line(g,"N E X U S  /  "+title,32,9,Math.max(1,width-32-right),ACCENT);
        if(width>=440&&!title.equals("GÉNÉTIQUE")){
            for(int j=0;j<7;j++)g.fill(width-96+j*9,13-(j%3)*2,width-92+j*9,15,0xff345060);
            line(g,"TERMINAL",width-62,5,50,MUTED);
        }''')
# The counter is scoped to the selection, including hidden rows; do not imply
# that all are releasable (the server also checks held items and pasture).
s=s.replace('summary.candidates()+" à trier"','summary.candidates()+" non protégés"').replace('summary.candidates()+" à trier | "','summary.candidates()+" non protégés | "')
# The quick filter menu has explicit enum ordering (independent of enum declaration order).
swap('var sexes=StorageView.Sex.values();String[] names={"Tous","Mâle","Femelle","Asexué"};','var sexes=new StorageView.Sex[]{StorageView.Sex.ALL,StorageView.Sex.MALE,StorageView.Sex.FEMALE,StorageView.Sex.GENDERLESS};String[] names={"Tous","Mâle","Femelle","Asexué"};')
# Keep a brief notice if space is insufficient rather than drawing a broken grid.
swap('if((shown.isEmpty()||loading)&&height-top-46>=62){','''if(height-top-46<rowHeight()&&!shown.isEmpty()&&!loading){
            line(g,"Interface trop haute : réduis l’échelle GUI ou choisis la mosaïque.",gridX+4,Math.max(top,height-58),width-gridX-12,GOLD);
        }
        if((shown.isEmpty()||loading)&&height-top-46>=62){''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-dev21','0.1.0-rc1'))
print('NEXUS RC1 consolidated layout applied')
