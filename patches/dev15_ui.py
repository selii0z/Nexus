from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(old,new):
    global s
    assert s.count(old)==1, f'Anchor absent or ambiguous: {old[:100]}'
    s=s.replace(old,new,1)
swap('private int rowHeight(){return compact?24:76;}', 'private int rowHeight(){return compact?24:66;}')
swap('private Button btn(String label,int x,int y,int w,Runnable action){return addRenderableWidget(Button.builder(Component.literal(label),b->action.run()).bounds(x,y,w,20).build());}', '''private final class NexusButton extends Button {
        NexusButton(String label,int x,int y,int w,Runnable action){
            super(x,y,w,20,Component.literal(label),b->action.run(),Button.DEFAULT_NARRATION);
        }
        @Override protected void renderWidget(GuiGraphics g,int mx,int my,float delta){
            int x=getX(),y=getY(),w=getWidth(),h=getHeight();
            String label=getMessage().getString();
            boolean hot=isHoveredOrFocused(), danger=label.startsWith("Relâcher")||label.startsWith("Supprim")||label.startsWith("Suppr.");
            boolean chosen=label.startsWith("✓ ")||(label.startsWith("IV ≥ ")&&minimum>0)||label.equals("Shiny : oui")||label.equals("Favoris : oui")||(label.equals("Stockage")&&!advanced)||label.equals("Fermer outils");
            int edge=!active?0xff263744:danger?(hot?0xffe98a83:0xff855054):chosen||hot?0xff66d8d0:0xff345060;
            int fill=!active?0xff15212b:danger?(hot?0xff59353c:0xff35252d):chosen?0xff244c51:hot?0xff2b4653:0xff1d303d;
            g.fill(x,y,x+w,y+h,edge);g.fill(x+1,y+1,x+w-1,y+h-1,fill);
            if(chosen)g.fill(x+1,y+1,x+3,y+h-1,0xff79e4df);
            String text=font.plainSubstrByWidth(label,Math.max(1,w-8));
            g.drawString(font,text,x+(w-font.width(text))/2,y+(h-8)/2,!active?0xff70818b:danger?0xffffb3ac:chosen?0xff9bf5e8:0xffe4eff0,false);
        }
    }
    private Button btn(String label,int x,int y,int w,Runnable action){return addRenderableWidget(new NexusButton(label,x,y,w,action));}
    private void portraitAt(GuiGraphics g,PokemonRow p,int x,int y,float scale){
        if(!models)return;
        ItemStack icon=portrait(p);if(icon.isEmpty())return;
        g.pose().pushPose();g.pose().translate(x,y,0);g.pose().scale(scale,scale,1);
        g.renderItem(icon,0,0);g.pose().popPose();
    }
    private int toolbarY(int y){return y+(gridX==12?24:0);}
    private int toolbarX(int x){return gridX+x-12;}
    private int toolbarWidth(){return Math.max(100,width-gridX-12);}''')
a=s.index('        top=advanced?224:128;')
b=s.index('        btn("<",12,height-24',a)
part=s[a:b]
head_end=part.index('        search=new EditBox')
body=part[head_end:]
# Move every main toolbar control to the right of the navigation rail.
# Rewrite coordinates only within the known controls, not callbacks.
import re
body=body.replace('Math.max(65,width-100)','Math.max(30,toolbarWidth()-74)')
body=body.replace('search=new EditBox(font,12,30,','search=new EditBox(font,toolbarX(12),toolbarY(30),')
body=body.replace('width-82,30,70','width-82,toolbarY(30),70')
body=body.replace('(width-28)/4','(toolbarWidth()-6)/4').replace('(width-28)/3','(toolbarWidth()-4)/3').replace('(width-24)/6','toolbarWidth()/6')
# Coordinates of all controls except the search and refresh, which are handled above.
body=re.sub(r',((?:12|14|16|18)(?:[+][0-9]*[*]?[a-zA-Z]+(?:[*][0-9]+)?)?),((?:54|78|102|126|150|174|198)),',r',toolbarX(\1),toolbarY(\2),',body)
assert 'toolbarX(12+i*w)' in body
# Use a dedicated menu button for the automatic categories.
head='''        gridX=width>=600&&height>=275?134:12;
        top=(advanced?224:128)+(gridX==12?24:0);
        columns=compact?1:Math.max(1,toolbarWidth()/118);cardW=toolbarWidth()/columns;
        if(gridX==12){
            int tabW=Math.max(1,(width-24)/8);
            btn("Dossiers",12,28,tabW-2,()->{organizing=true;rebuildWidgets();});
            btn("Auto",12+tabW,28,tabW-2,this::openSmart);
            btn("Génétique",12+2*tabW,28,tabW-2,this::openGenetics);
            btn("Profils",12+3*tabW,28,tabW-2,this::openProfiles);
            btn(advanced?"Grille":"Outils",12+4*tabW,28,tabW-2,()->{advanced=!advanced;rebuildWidgets();});
            btn(compact?"Grille":"Élevage",12+5*tabW,28,tabW-2,()->{compact=!compact;scroll=0;rebuildWidgets();});
            btn("Fiche",12+6*tabW,28,tabW-2,this::openDetails);
            btn("Équipe",12+7*tabW,28,tabW-2,this::openTeam);
        }else{
            btn("Stockage",14,52,108,()->{advanced=false;rebuildWidgets();});
            btn("Boîtes intelligentes",14,74,108,this::openSmart);
            btn("Dossiers",14,96,108,()->{organizing=true;rebuildWidgets();});
            btn("Génétique",14,118,108,this::openGenetics);
            btn("Profils",14,140,108,this::openProfiles);
            btn(compact?"Vue grille":"Vue élevage",14,162,108,()->{compact=!compact;scroll=0;rebuildWidgets();});
            btn("Fiche / PvP",14,184,108,this::openDetails);
            btn("Équipe",14,206,108,this::openTeam);
            btn(advanced?"Fermer outils":"Outils",14,228,108,()->{advanced=!advanced;rebuildWidgets();});
        }
'''
# Advanced last buttons had a width larger than available by 2px in original.
body=body.replace('toolbarX(16+2*rw),toolbarY(198),rw*2','toolbarX(16+2*rw),toolbarY(198),rw*2-2')
s=s[:a]+head+body+s[b:]
swap('if(gridX>12){g.fill(8,top,118,height-46,0xff182c39);g.fill(8,top,118,top+2,0xff79e4df);g.drawString(font,"TERMINAL",17,top+8,0xff79e4df,false);}', '''if(gridX>12){
            g.fill(8,30,128,height-46,0xff152530);g.fill(8,30,128,31,0xff477d87);
            g.drawString(font,"TERMINAL",15,38,0xff79e4df,false);
        }
        g.fill(gridX,top-4,width-12,top-3,0xff345060);
        g.fill(0,height-46,width,height,0xff152530);
        g.fill(0,height-46,width,height-45,0xff345060);''')
swap('g.fill(x,y,x+cardW-4,y+rowHeight()-4,selection.contains(p.id())?0xff345a62:0xff203340);g.fill(x,y,x+2,y+rowHeight()-4,p.shiny()?0xffe6be65:0xff4b8a92);','''boolean selected=selection.contains(p.id()),hover=mx>=x&&mx<x+cardW-4&&my>=y&&my<Math.min(y+rowHeight()-4,height-46);
            int edge=selected?0xff79e4df:p.shiny()?0xffe6be65:hover?0xff568d98:0xff304754;
            g.fill(x,y,x+cardW-4,y+rowHeight()-4,edge);
            g.fill(x+1,y+1,x+cardW-5,y+rowHeight()-5,selected?0xff264b53:hover?0xff263d4a:0xff1a2c39);
            g.fill(x+1,y+1,x+3,y+rowHeight()-5,selected?0xff79e4df:p.shiny()?0xffe6be65:p.perfect()==6?0xff75e4a0:0xff446773);''')
swap('if(models&&!compact){ItemStack icon=portrait(p);if(!icon.isEmpty())g.renderItem(icon,x+cardW-24,y+4);}', 'if(models&&!compact)portraitAt(g,p,x+cardW-32,y+2,1.5f);')
swap('if(!compact)g.drawString(font,(protectedForRelease(p)?"P  ":"")+"Niv. "+p.level()+"  "+switch(p.gender()){case "MALE"->"M";case "FEMALE"->"F";default->"-";}+"   "+p.perfect()+"/6 IV",x+6,y+17,p.perfect()==6?0xff75e4a0:0xffb3c9ce,false);','''if(!compact)line(g,(protectedForRelease(p)?"P ":"")+"Nv."+p.level()+" "+switch(p.gender()){case "MALE"->"M";case "FEMALE"->"F";default->"-";}+" "+p.perfect()+"/6",x+6,y+17,cardW-(models?36:12),p.perfect()==6?0xff75e4a0:0xffb3c9ce);''')
a=s.index('            else {int sw=(cardW-12)/6;')
b=s.index('\n        }\n        if(height>top+46)',a)
s=s[:a]+'''            else {
                int sw=(cardW-14)/6;
                for(int j=0;j<6;j++){
                    int sx=x+6+j*sw, iv=p.ivs().get(j);
                    String stat=font.plainSubstrByWidth(LABELS[j],Math.max(1,sw-1));
                    g.drawString(font,stat,sx+Math.max(0,(sw-font.width(stat))/2),y+28,0xff94aeb8,false);
                    g.fill(sx,y+38,sx+sw-1,y+49,iv==31?0xff245344:0xff293d49);
                    String num=""+iv;g.drawString(font,num,sx+(sw-font.width(num))/2,y+40,iv==31?0xff8ef2ae:0xffd5e0e5,false);
                }
                line(g,nat+" / "+talent,x+6,y+52,cardW-14,0xffb3c9ce);
            }'''+s[b:]
swap('        super.render(g,mx,my,delta);\n    }\n    @Override public boolean mouseClicked','''        super.render(g,mx,my,delta);
        if(mx>=gridX&&mx<gridX+columns*cardW&&my>=top&&my<height-46&&!loading){
            int col=(mx-gridX)/cardW,row=(my-top)/rowHeight();
            int idx=start()+(scroll+row)*columns+col;
            if((mx-gridX)%cardW<cardW-4&&(my-top)%rowHeight()<rowHeight()-4&&idx<Math.min(shown.size(),start()+count())){
                var p=shown.get(idx);
                g.renderTooltip(font,Component.literal(name(p)+" • "+localized("nature",p.nature())+" / "+localized("ability",p.ability())+" • Boîte "+(p.box()+1)+", case "+(p.slot()+1)),mx,my);
            }
        }
    }
    @Override public boolean mouseClicked''')
swap('    @Override public boolean isPauseScreen()', '    @Override public void renderBackground(GuiGraphics g,int mx,int my,float delta) { /* opaque NEXUS backdrop */ }\n    @Override public boolean isPauseScreen()')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    p=root/f
    p.write_text(p.read_text().replace('0.1.0-dev13','0.1.0-dev15'))
print('NEXUS DEV15 UI patch applied')
