from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:100]}'
    s=s.replace(a,b,1)
swap('private int rowHeight(){return compact?24:66;}', '''private int gridMode=0;
    private boolean mosaic(){return !compact&&gridMode==2;}
    private String viewName(){return compact?"Élevage":switch(gridMode){case 1->"Grande";case 2->"Mosaïque";default->"Grille";};}
    private void cycleView(){
        if(compact){compact=false;gridMode=0;}
        else if(gridMode==2){compact=true;gridMode=0;}
        else gridMode++;
        scroll=0;rebuildWidgets();
    }
    private int rowHeight(){return compact?24:switch(gridMode){case 1->82;case 2->54;default->66;};}
    private int preferredCardWidth(){return switch(gridMode){case 1->154;case 2->64;default->118;};}
    private String viewButton(){return "Vue : "+viewName();}''')
swap('columns=compact?1:Math.max(1,toolbarWidth()/118);cardW=toolbarWidth()/columns;', 'columns=compact?1:Math.max(1,toolbarWidth()/preferredCardWidth());cardW=toolbarWidth()/columns;')
swap('btn(compact?"Grille":"Élevage",12+5*tabW,28,tabW-2,()->{compact=!compact;scroll=0;rebuildWidgets();});','btn(viewName(),12+5*tabW,28,tabW-2,this::cycleView);')
swap('btn(compact?"Vue grille":"Vue élevage",14,162,108,()->{compact=!compact;scroll=0;rebuildWidgets();});','btn(viewButton(),14,162,108,this::cycleView);')
swap('btn(compact?"Vue : liste":"Vue : grille",toolbarX(16+2*rw),toolbarY(126),rw,()->{compact=!compact;scroll=0;rebuildWidgets();});','btn(viewButton(),toolbarX(16+2*rw),toolbarY(126),rw,this::cycleView);')
swap('if(meterX>230)line(g,"STOCKAGE  /  "+(compact?"ÉLEVAGE":"GRILLE"),105,9,meterX-112,MUTED);','if(meterX>230)line(g,"STOCKAGE  /  "+viewName().toUpperCase(Locale.ROOT),105,9,meterX-112,MUTED);')
swap('if(models&&!compact)portraitAt(g,p,x+cardW-32,y+2,1.5f);','if(models&&!compact)portraitAt(g,p,x+cardW-(gridMode==1?40:32),y+2,gridMode==1?2.0f:1.5f);')
swap('cardW-(models?37:15)','cardW-(models?(gridMode==1?45:37):15)')
swap('cardW-(models?36:12)','cardW-(models?(gridMode==1?45:36):12)')
swap('            String label=(selection.contains(p.id())?', '''            if(mosaic()){
                int accent=p.perfect()==6?GREEN:p.shiny()?GOLD:TEXT;
                if(models)portraitAt(g,p,x+(cardW-4-24)/2,y+2,1.5f);
                else {String score=p.perfect()+"/6";g.drawCenteredString(font,score,x+(cardW-4)/2,y+11,accent);}
                if(protectedForRelease(p))drawLock(g,x+5,y+5,GOLD);
                if(p.shiny())drawNavIcon(g,9,x+cardW-17,y+4,GOLD);
                if(selected)g.drawString(font,"✓",x+5,y+17,ACCENT,false);
                line(g,name(p),x+5,y+29,cardW-14,accent);
                int sw=Math.max(1,(cardW-14)/6);
                for(int j=0;j<6;j++){
                    int sx=x+5+j*sw;
                    g.fill(sx,y+41,sx+Math.max(1,sw-2),y+46,p.ivs().get(j)==31?GREEN:0xff405766);
                }
                continue;
            }
            String label=(selection.contains(p.id())?''')
swap('line(g,nat+" / "+talent,x+6,y+52,cardW-14,0xffb3c9ce);','''line(g,nat+" / "+talent,x+6,y+52,cardW-14,0xffb3c9ce);
                if(gridMode==1)line(g,"Boîte "+(p.box()+1)+" • Case "+(p.slot()+1)+(protectedForRelease(p)?" • Protégé":""),x+6,y+65,cardW-14,protectedForRelease(p)?GOLD:MUTED);''')
swap('    private int navKind(String label){','''    private void drawLock(GuiGraphics g,int x,int y,int c){
        g.fill(x+2,y,x+7,y+1,c);g.fill(x+1,y+1,x+2,y+5,c);g.fill(x+7,y+1,x+8,y+5,c);
        g.fill(x,y+4,x+9,y+10,c);g.fill(x+4,y+6,x+5,y+9,0xff1a2c39);
    }
    private void drawTerminalIllustration(GuiGraphics g,int x,int y,int w,int h){
        if(h<48)return;
        panel(g,x,y,w,h,0xff345060);
        g.enableScissor(x+1,y+1,x+w-1,y+h-1);
        for(int i=1;i<w-1;i+=8)g.fill(x+i,y+1,x+i+1,y+h-1,0xff203744);
        for(int i=1;i<h-1;i+=8)g.fill(x+1,y+i,x+w-1,y+i+1,0xff203744);
        int cx=x+w/2,cy=y+(h-12)/2;
        g.fill(cx-19,cy-15,cx+19,cy+13,0xff426573);g.fill(cx-17,cy-13,cx+17,cy+11,0xff13232e);
        g.fill(cx-13,cy-9,cx+13,cy+7,0xff25545b);
        for(int i=0;i<5;i++)g.fill(cx-11+i*5,cy+5-(i%3+1)*4,cx-8+i*5,cy+5,ACCENT);
        g.fill(cx-3,cy+13,cx+3,cy+17,0xff426573);g.fill(cx-13,cy+17,cx+13,cy+19,0xff426573);
        g.disableScissor();
        line(g,"TERMINAL / 01",x+6,y+h-10,w-12,MUTED);
    }
    private int navKind(String label){''')
swap('g.drawString(font,"TERMINAL",15,38,0xff79e4df,false);','''g.drawString(font,"TERMINAL",15,38,0xff79e4df,false);
            if(height>=356)drawTerminalIllustration(g,14,254,108,Math.min(96,height-306));''')
swap('if(ww>90)line(g,"Pokémon",xx+12+font.width(count),countY,ww-font.width(count)-20,MUTED);','''if(ww>90)line(g,"Pokémon",xx+12+font.width(count),countY,ww-font.width(count)-20,MUTED);
                    if(hh>=43&&ww>=120){
                        g.pose().pushPose();g.pose().translate(xx+ww-36,yy+hh-29,0);g.pose().scale(2f,2f,1f);
                        drawNavIcon(g,categoryIcon(c),0,0,0xff426573);g.pose().popPose();
                    }''')
swap('g.renderTooltip(font,Component.literal(name(p)+" • "+localized("nature",p.nature())+" / "+localized("ability",p.ability())+" • Boîte "+(p.box()+1)+", case "+(p.slot()+1)),mx,my);','''g.renderTooltip(font,Component.literal(name(p)+" • "+p.perfect()+"/6 IV • "+localized("nature",p.nature())+" / "+localized("ability",p.ability())+" • Boîte "+(p.box()+1)+", case "+(p.slot()+1)+(protectedForRelease(p)?" • Protégé par le filtre de libération":"")),mx,my);''')
# Make the scope of bulk actions explicit; actual release rules unchanged.
assert s.count('btn("Tous résultats",')==2
s=s.replace('btn("Tous résultats",','btn("Tout le filtre",')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-dev17','0.1.0-dev18'))
print('NEXUS DEV18 display modes and visual details applied')
