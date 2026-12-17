from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Consistent stat order, fixed alignment, legible actual values.
# Amber marks any missing perfect IV; green means exactly 31.
swap('    private void renderCleanup(GuiGraphics g,int mx,int my,float delta){','''    private static final String[] CLEANUP_IV_LABELS={"PV","ATQ","DEF","AS","DS","VIT"};
    private void cleanupIVCells(GuiGraphics g,PokemonRow p,int x,int y,int available,boolean tall){
        int step=Math.max(1,available/6);
        for(int i=0;i<6;i++){
            int xx=x+i*step,cw=Math.max(1,step-3),v=p.ivs().get(i);
            boolean perfect=v==31;
            int color=perfect?GREEN:GOLD;
            softTile(g,xx,y,cw,tall?24:12,perfect?0xff245344:0xff463d2b);
            if(tall){
                g.drawCenteredString(font,CLEANUP_IV_LABELS[i],xx+cw/2,y+2,MUTED);
                g.drawCenteredString(font,Integer.toString(v),xx+cw/2,y+13,color);
            }else{
                String label=CLEANUP_IV_LABELS[i]+" "+v;
                if(font.width(label)>cw-2)label=Integer.toString(v);
                g.drawCenteredString(font,label,xx+cw/2,y+2,color);
            }
        }
    }
    private void renderCleanup(GuiGraphics g,int mx,int my,float delta){''')
swap('''            line(g,name(p)+" • "+p.perfect()+"/6 IV • "+localized("nature",p.nature())+" • "+localized("ability",p.ability())+" • "+date+" • B"+(p.box()+1)+"/"+(p.slot()+1),72,y+4,width-90,TEXT);
            line(g,"PV "+p.ivs().get(0)+" / ATQ "+p.ivs().get(1)+" / DEF "+p.ivs().get(2)+" / AS "+p.ivs().get(3)+" / DS "+p.ivs().get(4)+" / VIT "+p.ivs().get(5),72,y+15,width-90,MUTED);''',
     '''            if(width>=560){
                int ivW=Math.min(300,Math.max(216,(width-24)*38/100)),ivX=width-16-ivW;
                int infoW=Math.max(1,ivX-80);
                String score=p.perfect()+"/6 IV";
                int scoreW=font.width(score)+8;
                line(g,name(p),72,y+4,Math.max(1,infoW-scoreW-5),TEXT);
                softTile(g,ivX-scoreW-8,y+2,scoreW,12,p.perfect()==6?0xff245344:0xff283a42);
                g.drawCenteredString(font,score,ivX-8-scoreW/2,y+4,p.perfect()==6?GREEN:p.perfect()>=5?GOLD:TEXT);
                line(g,localized("nature",p.nature())+" • "+localized("ability",p.ability())+" • "+date+" • B"+(p.box()+1)+"/"+(p.slot()+1),72,y+15,infoW,MUTED);
                cleanupIVCells(g,p,ivX,y+1,ivW,true);
            }else{
                line(g,name(p)+" • "+p.perfect()+"/6 IV • "+localized("nature",p.nature())+" • "+localized("ability",p.ability())+" • "+date+" • B"+(p.box()+1)+"/"+(p.slot()+1),72,y+3,width-90,TEXT);
                cleanupIVCells(g,p,72,y+13,Math.max(6,width-90),false);
            }''')
# The navigation arrows in the screenshot were nearly invisible. Use words.
swap('btn("<",12,height-42,28,()->cleanupPage=Math.max(0,cleanupPage-1));',
     'btn("Préc.",12,height-42,42,()->cleanupPage=Math.max(0,cleanupPage-1));')
swap('btn(">",46,height-42,28,()->{refreshCleanup();cleanupPage=Math.min(cleanupPages()-1,cleanupPage+1);});',
     'btn("Suiv.",58,height-42,42,()->{refreshCleanup();cleanupPage=Math.min(cleanupPages()-1,cleanupPage+1);});')
swap('line(g,"Page "+(cleanupPage+1)+"/"+cleanupPages(),80,height-35,Math.max(1,width/2-84),TEXT);',
     'line(g,"Page "+(cleanupPage+1)+"/"+cleanupPages(),106,height-35,Math.max(1,width/2-110),TEXT);')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc42','0.1.0-rc43'))
print('NEXUS RC43: aligned colour-coded cleanup IV cells, clear page labels; no release logic changes')
