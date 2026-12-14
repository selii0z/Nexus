from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
swap('    private void drawCollectionCard(GuiGraphics g,PokemonRow p,int x,int y,boolean selected){','''    private UUID inspectedId;
    private static final ResourceLocation MALE_ICON=ResourceLocation.fromNamespaceAndPath("cobblemon","textures/gui/pc/gender_icon_male.png");
    private static final ResourceLocation FEMALE_ICON=ResourceLocation.fromNamespaceAndPath("cobblemon","textures/gui/pc/gender_icon_female.png");
    private void genderIcon(GuiGraphics g,PokemonRow p,int x,int y){
        ResourceLocation icon=switch(p.gender()){case "MALE"->MALE_ICON;case "FEMALE"->FEMALE_ICON;default->null;};
        if(icon!=null)g.blit(icon,x,y,0f,0f,6,8,6,8);
    }
    private boolean hasInspector(){return width>=720&&height>=340&&!compact&&!advanced;}
    private int gridRight(){return hasInspector()?width-144:width-12;}
    private int gridWidth(){return Math.max(1,gridRight()-gridX);}
    private int scrollX(){return gridRight()+4;}
    private PokemonRow inspected(int mx,int my){
        if(!loading&&mx>=gridX&&mx<gridX+columns*cardW&&my>=top&&my<height-46){
            int col=(mx-gridX)/cardW,row=(my-top)/rowHeight();
            int idx=start()+(scroll+row)*columns+col;
            if(row<visibleRows&&(mx-gridX)%cardW<cardW-4&&(my-top)%rowHeight()<rowHeight()-4&&idx>=0&&idx<Math.min(shown.size(),start()+count()))return shown.get(idx);
        }
        PokemonRow p=geneticRow(inspectedId);
        if(p!=null)return p;
        return shown.isEmpty()?null:shown.getFirst();
    }
    private void renderInspector(GuiGraphics g,int mx,int my){
        if(!hasInspector())return;
        int x=width-130,w=120,y=top,h=height-46-top;
        panel(g,x,y,w,h,EDGE);
        g.fill(x+1,y+1,x+w-1,y+17,0xff293a41);
        line(g,"INSPECTION",x+7,y+5,w-14,ACCENT);
        PokemonRow p=inspected(mx,my);
        if(p==null){line(g,"Aucun Pokémon",x+7,y+28,w-14,MUTED);return;}
        int portraitH=Math.min(60,Math.max(32,h-171));
        int size=Math.min(58,portraitH-4);
        g.fill(x+5,y+21,x+w-5,y+21+portraitH,0xff152329);
        if(models)portraitAt(g,p,x+(w-size)/2,y+23,size/16f);
        genderIcon(g,p,x+w-14,y+26);
        if(p.shiny())drawNavIcon(g,9,x+9,y+26,GOLD);
        if(protectedForRelease(p))drawLock(g,x+9,y+39,GOLD);
        int sy=y+portraitH+25;
        line(g,name(p),x+6,sy,w-12,p.shiny()?GOLD:TEXT);
        line(g,"Nv. "+p.level()+"  |  "+p.perfect()+"/6 IV",x+6,sy+11,w-12,ACCENT);
        String[] stats={"PV","Attaque","Défense","Atq. Spé.","Déf. Spé.","Vitesse"};
        int[] colors={0xff75e4a0,0xffed9691,0xffe5b16b,0xffc7a2eb,0xffe2d17d,0xff79dbe4};
        for(int i=0;i<6;i++){
            int ry=sy+25+i*12,iv=p.ivs().get(i);
            g.fill(x+5,ry-1,x+w-5,ry+10,iv==31?0xff26473c:0xff26353c);
            line(g,stats[i],x+8,ry,w-35,colors[i]);
            String value=""+iv;g.drawString(font,value,x+w-9-font.width(value),ry,iv==31?GREEN:TEXT,false);
        }
        int info=sy+101;
        if(info+43<y+h){
            line(g,"NATURE",x+6,info,w-12,MUTED);
            line(g,localized("nature",p.nature()),x+6,info+10,w-12,TEXT);
            line(g,"TALENT",x+6,info+23,w-12,MUTED);
            line(g,localized("ability",p.ability()),x+6,info+33,w-12,TEXT);
        }
        if(info+64<y+h)line(g,"Clic milieu : fiche",x+6,y+h-14,w-12,ACCENT);
    }
    private void drawCollectionCard(GuiGraphics g,PokemonRow p,int x,int y,boolean selected){''')
# The native screen uses level in the upper left and gender in the upper right.
swap('String gender=switch(p.gender()){case "MALE"->"♂";case "FEMALE"->"♀";default->"";};\n        String title=font.plainSubstrByWidth(name(p)+(gender.isEmpty()?"":" "+gender),Math.max(1,w-10));','''String title=font.plainSubstrByWidth(name(p),Math.max(1,w-10));
        genderIcon(g,p,x+w-12,y+6);''')
swap('if(protectedForRelease(p))drawLock(g,x+6,y+6,GOLD);\n        if(p.shiny())drawNavIcon(g,9,x+w-15,y+6,GOLD);\n        else if(p.favorite())drawNavIcon(g,9,x+w-15,y+6,ACCENT);\n        if(selected)g.drawString(font,"✓",x+6,y+20,ACCENT,false);','''line(g,"N"+p.level(),x+6,y+6,w-23,MUTED);
        if(protectedForRelease(p))drawLock(g,x+6,y+18,GOLD);
        if(p.shiny())drawNavIcon(g,9,x+w-15,y+18,GOLD);
        else if(p.favorite())drawNavIcon(g,9,x+w-15,y+18,ACCENT);
        if(selected)g.drawString(font,"✓",x+6,y+31,ACCENT,false);''')
# A dark teal screen and recessed slots inspired by the original PC, not an all-blue spreadsheet.
swap('g.fill(x+4,y+3,x+w-3,y+50,0xff17232d);','g.fill(x+4,y+3,x+w-3,y+50,0xff183c40);')
swap('g.fill(x+4,y+49,x+w-3,y+50,0xff2e4651);','g.fill(x+4,y+49,x+w-3,y+50,0xff345b5c);')
swap('columns=compact?1:Math.max(1,toolbarWidth()/preferredCardWidth());cardW=toolbarWidth()/columns;', 'columns=compact?1:Math.max(1,gridWidth()/preferredCardWidth());cardW=gridWidth()/columns;')
swap('if(height>top+46)g.enableScissor(gridX,top,width,height-46);','''if(height>top+46){
            g.fill(gridX-2,top-2,gridRight()+1,height-46,0xff3f6767);
            g.fill(gridX-1,top-1,gridRight(),height-47,0xff203d40);
            g.enableScissor(gridX,top,gridRight(),height-46);
        }''')
swap('g.fill(width-8,top,width-5,top+track,0xff2e3b43);','g.fill(scrollX(),top,scrollX()+3,top+track,0xff2e3b43);')
swap('g.fill(width-8,top+offset,width-5,top+offset+thumb,ACCENT);','g.fill(scrollX(),top+offset,scrollX()+3,top+offset+thumb,ACCENT);')
swap('x>=width-10&&x<=width-2','x>=scrollX()-2&&x<=scrollX()+5')
swap('if(button==0){selection.toggle(p.id());updateSummary();}','if(button==0){inspectedId=p.id();selection.toggle(p.id());updateSummary();}')
swap('        super.render(g,mx,my,delta);\n        if(mx>=gridX', '        renderInspector(g,mx,my);\n        super.render(g,mx,my,delta);\n        if(mx>=gridX')
# On wide screens the inspector replaces a redundant large hover tooltip.
# The first occurrence is inspected() and must remain enabled. Only change the tooltip condition.
s=s.replace('if(row<visibleRows&&(mx-gridX)%cardW<cardW-4&&(my-top)%rowHeight()<rowHeight()-4&&idx<Math.min(shown.size(),start()+count()))','if(!hasInspector()&&row<visibleRows&&(mx-gridX)%cardW<cardW-4&&(my-top)%rowHeight()<rowHeight()-4&&idx<Math.min(shown.size(),start()+count()))')
# Color-coded icons are present in every storage mode.
swap('if(p.shiny())drawNavIcon(g,9,x+cardW-17,y+4,GOLD);','genderIcon(g,p,x+cardW-13,y+4);\n                if(p.shiny())drawNavIcon(g,9,x+cardW-17,y+15,GOLD);')
swap('if(models&&!compact)portraitAt(g,p,x+cardW-(gridMode==1?40:32),y+2,gridMode==1?2.0f:1.5f);','''if(models&&!compact)portraitAt(g,p,x+cardW-(gridMode==1?40:32),y+2,gridMode==1?2.0f:1.5f);
            if(compact)genderIcon(g,p,x+cardW/3-14,y+5);
            else genderIcon(g,p,x+cardW-13,y+4);''')
swap('+(compact?" "+switch(p.gender()){case "MALE"->"M";case "FEMALE"->"F";default->"-";}+" "+p.perfect()+"/6":"")','+(compact?" "+p.perfect()+"/6":"")')
swap('+" "+switch(p.gender()){case "MALE"->"M";case "FEMALE"->"F";default->"-";}+" "+p.perfect()+"/6"','+" "+p.perfect()+"/6"')
# Reposition the empty/loading panel within the actual storage area.
swap('int ew=Math.min(290,width-gridX-20),ex=gridX+(width-gridX-ew)/2,ey=top+(height-46-top-60)/2;','int ew=Math.min(290,gridWidth()-20),ex=gridX+(gridWidth()-ew)/2,ey=top+(height-46-top-60)/2;')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc2','0.1.0-rc3'))
print('NEXUS RC3 Cobblemon-style inspection and native gender icons applied')
