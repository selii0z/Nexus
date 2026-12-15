from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Responsive category cards, using existing counts and navigation callbacks.
swap('    private void initSmart(){','''    private String smartDescription(SmartViews.Category c){
        return switch(c){
            case ALL->"L’intégralité du stockage";
            case SHINY->"Pokémon chromatiques";
            case PERFECT->"Les six IV à 31";
            case BREEDERS->"Candidats à la reproduction";
            case FAVORITES->"Tes Pokémon favoris";
            case GOAL->"Correspondances exactes";
            case NEAR_GOAL->"Proches de l’objectif";
        };
    }
    private void initSmart(){''')
swap('var cats=SmartViews.Category.values();int cols=height<250&&width>=400?4:2; w=Math.max(35,(width-24-(cols-1)*4)/cols);int h=Math.max(27,Math.min(56,(height-90)/((cats.length+cols-1)/cols)-4));','''var cats=SmartViews.Category.values();
        int cols=height<235&&width>=400?4:width>=680?3:2;
        int rows=(cats.length+cols-1)/cols;
        int gap=5;
        w=Math.max(1,(width-24-(cols-1)*gap)/cols);
        int h=Math.max(1,Math.min(90,(height-92-(rows-1)*gap)/rows));''')
swap('var c=cats[i];int x=12+(i%cols)*(w+4),y=68+(i/cols)*(h+4);','var c=cats[i];int x=12+(i%cols)*(w+gap),y=68+(i/cols)*(h+gap);')
a=s.index('                    int xx=getX(),yy=getY(),ww=getWidth(),hh=getHeight(),accent=smartAccent(c);')
b=s.index('\n                }\n            };',a)
s=s[:a]+'''                    int xx=getX(),yy=getY(),ww=getWidth(),hh=getHeight(),accent=smartAccent(c);
                    boolean hot=isHoveredOrFocused(),sel=c==smartCategory;
                    panel(g,xx,yy,ww,hh,hot||sel?accent:0xff697173);
                    if(ww<12||hh<12)return;
                    g.enableScissor(xx+1,yy+1,xx+ww-1,yy+hh-1);
                    try{
                        int header=Math.min(18,hh);
                        pcHeader(g,xx+1,yy+1,ww-2,header-1);
                        g.fill(xx+1,yy+1,xx+4,yy+hh-1,accent);
                        drawNavIcon(g,categoryIcon(c),xx+8,yy+4,accent);
                        line(g,smartLabel(c),xx+22,yy+5,ww-29,TEXT);
                        int count=smartCounts.getOrDefault(c,0);
                        String number=""+count;
                        int iy=yy+header+4;
                        if(hh>=48&&ww>=110){
                            int size=Math.min(32,hh-header-9);
                            g.fill(xx+7,iy,xx+7+size,iy+size,0xff15292b);
                            textureRegion(g,pcTexture("pc_slot_overlay"),xx+7,iy,size,size,0,0,25,25,25,25);
                            g.pose().pushPose();
                            try{
                                g.pose().translate(xx+7+(size-20)/2,iy+(size-20)/2,0);
                                g.pose().scale(2f,2f,1f);
                                drawNavIcon(g,categoryIcon(c),0,0,accent);
                            }finally{g.pose().popPose();}
                            int tx=xx+size+14,tw=ww-size-20;
                            line(g,number+" Pokémon",tx,iy+2,tw,accent);
                            line(g,smartDescription(c),tx,iy+14,tw,MUTED);
                            if(hh>=69&&data.size()>0)meter(g,tx,iy+29,Math.max(1,tw),4,count,data.size(),accent);
                        }else if(hh>=27){
                            line(g,number+(ww>=85?" Pokémon":""),xx+8,iy-2,ww-16,accent);
                        }
                        if(hh>=79&&ww>=115)line(g,sel?"Catégorie actuelle":"Ouvrir la catégorie",xx+8,yy+hh-12,ww-16,sel?accent:MUTED);
                    }finally{g.disableScissor();}'''+s[b:]
swap('sectionFooter(g,notice.isEmpty()?"Catégories virtuelles • aucun déplacement réel":notice);','sectionFooter(g,notice.isEmpty()?"Catégories virtuelles • un Pokémon peut apparaître dans plusieurs catégories":notice);')

# Native industrial title strips shared by organization and profile panels.
swap('    private void renderProfiles(GuiGraphics g,int mx,int my,float delta){','''    private void managementPanel(GuiGraphics g,int x,int y,int w,int h,String title,int kind,int color){
        panel(g,x,y,w,h,0xff697173);
        if(w<32||h<19)return;
        pcHeader(g,x+1,y+1,w-2,16);
        drawNavIcon(g,kind,x+5,y+4,color);
        line(g,title,x+19,y+5,w-25,color);
    }
    private void renderProfiles(GuiGraphics g,int mx,int my,float delta){''')
swap('''        panel(g,8,79,width-16,68,EDGE);panel(g,8,151,width-16,68,EDGE);
        line(g,"FILTRES  •  "+profiles.filters().size()+" / 32  •  "+selectedProfile,14,84,width-28,ACCENT);
        line(g,"OBJECTIFS  •  "+profiles.goals().size()+" / 32  •  "+selectedGoal,14,156,width-28,ACCENT);''','''        managementPanel(g,8,79,width-16,68,"FILTRES  /  "+profiles.filters().size()+" sur 32  •  "+selectedProfile,8,ACCENT);
        managementPanel(g,8,151,width-16,68,"OBJECTIFS  /  "+profiles.goals().size()+" sur 32  •  "+selectedGoal,11,GREEN);''')
swap('if(height>245)line(g,"Suivi : "+(watchedGoal==null?"aucun":activeGoal+" • "+newMatches+" nouveaux"),12,228,width-24,watchedGoal==null?MUTED:GREEN);','''if(height>=252){
            panel(g,8,223,width-16,17,EDGE);
            drawNavIcon(g,11,13,226,watchedGoal==null?MUTED:GREEN);
            line(g,"Suivi : "+(watchedGoal==null?"aucun":activeGoal+" • "+newMatches+" nouveaux"),28,228,width-42,watchedGoal==null?MUTED:GREEN);
        }''')
# The organization panel retains its existing labels and widgets; only its frame changes.
swap('sectionHeader(g,"ORGANISATION","");panel(g,8,50,width-16,112,EDGE);','''sectionHeader(g,"ORGANISATION","");
        panel(g,8,50,width-16,112,0xff697173);
        g.fill(9,51,11,161,0xff52686a);
        g.fill(11,51,width-9,52,0xff52686a);''')
# Use the same native metal on every secondary header, without modifying layout.
swap('g.fill(0,0,width,26,0xff1a252c);g.fill(0,25,width,26,EDGE);','''g.fill(0,0,width,26,0xff1a252c);
        pcHeader(g,0,0,width,25);
        g.fill(0,25,width,26,EDGE);''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc9','0.1.0-rc10'))
print('NEXUS RC10 native category cards and management panels applied')
