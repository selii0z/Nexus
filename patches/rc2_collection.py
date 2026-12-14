from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
# A collection view rather than a wall of statistical cards.
swap('private int rowHeight(){return compact?24:switch(gridMode){case 1->82;case 2->54;default->66;};}', 'private int rowHeight(){return compact?24:switch(gridMode){case 1->82;case 2->54;default->82;};}')
swap('private int preferredCardWidth(){return switch(gridMode){case 1->154;case 2->64;default->118;};}', 'private int preferredCardWidth(){return switch(gridMode){case 1->154;case 2->64;default->92;};}')
swap('            if(mosaic()){', '''            if(!compact&&gridMode==0){
                drawCollectionCard(g,p,x,y,selected);
                continue;
            }
            if(mosaic()){''')
swap('    private void drawLock(GuiGraphics g,int x,int y,int c){','''    private void drawCollectionCard(GuiGraphics g,PokemonRow p,int x,int y,boolean selected){
        int w=cardW-4,center=x+w/2;
        // A separate portrait stage leaves the numeric IV band completely unobstructed.
        g.fill(x+4,y+3,x+w-3,y+50,0xff17232d);
        g.fill(x+4,y+49,x+w-3,y+50,0xff2e4651);
        int scoreColor=p.perfect()==6?GREEN:p.perfect()>=5?ACCENT:MUTED;
        if(models){
            int size=46;
            portraitAt(g,p,center-size/2,y+5,size/16f);
        }else{
            drawNavIcon(g,0,center-5,y+22,MUTED);
        }
        if(protectedForRelease(p))drawLock(g,x+6,y+6,GOLD);
        if(p.shiny())drawNavIcon(g,9,x+w-15,y+6,GOLD);
        else if(p.favorite())drawNavIcon(g,9,x+w-15,y+6,ACCENT);
        if(selected)g.drawString(font,"✓",x+6,y+20,ACCENT,false);
        String score=p.perfect()+"/6";
        int scoreW=font.width(score)+6;
        g.fill(x+w-scoreW-4,y+38,x+w-4,y+49,0xff21343c);
        g.drawString(font,score,x+w-scoreW-1,y+39,scoreColor,false);
        String gender=switch(p.gender()){case "MALE"->"♂";case "FEMALE"->"♀";default->"";};
        String title=font.plainSubstrByWidth(name(p)+(gender.isEmpty()?"":" "+gender),Math.max(1,w-10));
        g.drawString(font,title,center-font.width(title)/2,y+53,p.shiny()?GOLD:TEXT,false);
        int sw=Math.max(1,(w-10)/6),left=x+(w-sw*6)/2;
        for(int j=0;j<6;j++){
            int sx=left+j*sw,iv=p.ivs().get(j);
            g.fill(sx,y+65,sx+sw-1,y+75,iv==31?0xff245344:0xff29343d);
            String value=""+iv;
            g.drawString(font,value,sx+Math.max(0,(sw-font.width(value))/2),y+66,iv==31?GREEN:TEXT,false);
        }
    }
    private void drawLock(GuiGraphics g,int x,int y,int c){''')
# Four views remain available; the large view retains nature/talent and labels.
swap('default->"Portraits, nature, talent et IV";','default->"Portrait central et six IV";')
# Show all of the final visible row instead of slicing cards under the footer.
swap('visibleRows=Math.max(0,(height-top-46+rowHeight()-1)/rowHeight());clampScroll();','visibleRows=Math.max(0,(height-top-46)/rowHeight());clampScroll();')
# Match the hit box with the now complete rows, rather than allowing clicks in empty space.
swap('int i=start()+(scroll+row)*columns+col;','int i=start()+(scroll+row)*columns+col;\n            if(row>=visibleRows)return super.mouseClicked(x,y,button);')
swap('if((mx-gridX)%cardW<cardW-4&&(my-top)%rowHeight()<rowHeight()-4&&idx<Math.min(shown.size(),start()+count()))','if(row<visibleRows&&(mx-gridX)%cardW<cardW-4&&(my-top)%rowHeight()<rowHeight()-4&&idx<Math.min(shown.size(),start()+count()))')
swap('g.renderTooltip(font,Component.literal(name(p)+" • "+p.perfect()+"/6 IV • "+localized("nature",p.nature())+" / "+localized("ability",p.ability())+" • Boîte "+(p.box()+1)+", case "+(p.slot()+1)+(protectedForRelease(p)?" • Protégé par le filtre de libération":"")),mx,my);','''g.renderComponentTooltip(font,List.of(
                    Component.literal(name(p)+"  |  Niveau "+p.level()+"  |  "+p.perfect()+"/6 IV parfaits"),
                    Component.literal(localized("nature",p.nature())+" / "+localized("ability",p.ability())),
                    Component.literal("PV "+p.ivs().get(0)+"  ATQ "+p.ivs().get(1)+"  DEF "+p.ivs().get(2)+"  AS "+p.ivs().get(3)+"  DS "+p.ivs().get(4)+"  VIT "+p.ivs().get(5)),
                    Component.literal("Boîte "+(p.box()+1)+" • Case "+(p.slot()+1)+(protectedForRelease(p)?" • Protégé":"")),
                    Component.literal("Clic milieu : fiche • clic droit : favori")),mx,my);''')
# The menu takes less space visually, and the footer emphasizes the current view.
swap('line(g,"STOCKAGE",16,254+ih+6,104,MUTED);','line(g,"COLLECTION",16,254+ih+6,104,MUTED);')
# Reduce the uniform blue cast; preserve all action, IV and selection colors.
for old,new in {'0xff101923':'0xff11171c','0xff182c39':'0xff1a252c','0xff152530':'0xff182228','0xff1a2c39':'0xff202b32','0xff203340':'0xff273740','0xff1d303d':'0xff243139','0xff304754':'0xff34444c','0xff345060':'0xff3a4b53','0xff293d49':'0xff2e3b43'}.items():
    s=s.replace(old,new)
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc1','0.1.0-rc2'))
print('NEXUS RC2 collection-first visual redesign applied')
