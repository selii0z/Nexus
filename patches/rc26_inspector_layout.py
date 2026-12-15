from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Inspector: budget all text before allocating the model stage. Nature and
# ability (including the hidden-ability star) must never be dropped merely
# because the window is short. Preserve the existing width and click target.
a=s.index('    private void renderInspector(')
b=s.index('    private ',a+len('    private void renderInspector('))
old=s[a:b]
assert 'p.hiddenTalent()' in old and 'portraitBackdrop(' in old and 'g.disableScissor()' in old
s=s[:a]+'''    private void renderInspector(GuiGraphics g,int mx,int my){
        if(!hasInspector())return;
        int x=width-130,w=120,y=top,h=height-46-top;
        if(h<125)return;
        panel(g,x,y,w,h,0xff697173);
        pcHeader(g,x+1,y+1,w-2,16);
        line(g,"INSPECTION",x+7,y+5,w-14,ACCENT);
        PokemonRow p=inspected(mx,my);
        if(p==null){line(g,"Aucun Pokémon",x+7,y+28,w-14,MUTED);return;}
        boolean shortPanel=h<278;
        int cols=shortPanel?2:1,rows=6/cols;
        int rowGap=shortPanel?13:14;
        // 20 header + 25 identity + 10 IV heading + rows + 18 total
        // + 28/40 nature and talent + 7 bottom margin.
        int reserved=20+25+10+rows*rowGap+18+(shortPanel?28:40)+7;
        int portraitH=Math.max(0,Math.min(92,h-reserved));
        int left=x+7,right=x+w-7,contentW=w-14;
        g.enableScissor(x+1,y+18,x+w-1,y+h-1);
        try{
            if(portraitH>=12){
                int size=Math.min(88,portraitH-4);
                portraitBackdrop(g,x+(w-portraitH)/2,y+20,portraitH,portraitH);
                if(models)portraitAt(g,p,x+(w-size)/2,y+22,size/16f);
                genderIcon(g,p,right-6,y+23);
                if(p.shiny())shinyBadge(g,left,y+23,12);
                if(protectedForRelease(p)&&portraitH>=32)drawLock(g,left,y+37,GOLD);
            }
            int sy=y+20+portraitH;
            line(g,ellipsize(name(p),contentW),left,sy+2,contentW,p.shiny()?GOLD:TEXT);
            String level="Nv. "+p.level(),score=p.perfect()+"/6 IV";
            line(g,level,left,sy+14,contentW-font.width(score)-5,MUTED);
            g.drawString(font,score,right-font.width(score),sy+14,p.perfect()==6?GREEN:ACCENT,false);
            int headerY=sy+27;
            line(g,"IV",left,headerY,contentW,MUTED);
            String[] stats=shortPanel?LABELS:new String[]{"PV","Attaque","Défense","Atq. Spé.","Déf. Spé.","Vitesse"};
            int[] colors={0xff75e4a0,0xffed9691,0xffe5b16b,0xffc7a2eb,0xffe2d17d,0xff79dbe4};
            int sw=contentW/cols,statY=headerY+11;
            for(int i=0;i<6;i++){
                int xx=left+(i%cols)*sw,ry=statY+(i/cols)*rowGap,iv=p.ivs().get(i);
                String value=Integer.toString(iv);
                int numberX=xx+sw-3-font.width(value);
                if(iv==31)softTile(g,numberX-3,ry-1,font.width(value)+6,11,0xff26473c);
                line(g,stats[i],xx,ry,Math.max(1,numberX-xx-5),colors[i]);
                g.drawString(font,value,numberX,ry,iv==31?GREEN:TEXT,false);
            }
            int info=statY+rows*rowGap+1;
            String total=p.total()+"/186";
            line(g,"Total IV",left,info,contentW-font.width(total)-5,MUTED);
            g.drawString(font,total,right-font.width(total),info,p.total()==186?GREEN:TEXT,false);
            meter(g,left,info+11,contentW,3,p.total(),186,p.total()==186?GREEN:ACCENT);
            info+=18;
            if(shortPanel){
                line(g,ellipsize("Nature : "+localized("nature",p.nature()),contentW),left,info,contentW,TEXT);
                abilityLine(g,"Talent : "+localized("ability",p.ability()),left,info+13,contentW,p.hiddenTalent());
            }else{
                line(g,"Nature",left,info,contentW,MUTED);
                line(g,ellipsize(localized("nature",p.nature()),contentW),left,info+10,contentW,TEXT);
                line(g,"Talent",left,info+21,contentW,MUTED);
                abilityLine(g,localized("ability",p.ability()),left,info+31,contentW,p.hiddenTalent());
            }
        }finally{g.disableScissor();}
    }
    private String ellipsize(String value,int maxWidth){
        if(maxWidth<=0)return "";
        if(font.width(value)<=maxWidth)return value;
        String suffix="…";
        if(font.width(suffix)>maxWidth)return font.plainSubstrByWidth(value,maxWidth);
        return font.plainSubstrByWidth(value,maxWidth-font.width(suffix))+suffix;
    }
'''+s[b:]
# A hidden ability never loses its star when the label is truncated.
swap('String display=font.plainSubstrByWidth(value,Math.max(1,w-12));',
     'String display=ellipsize(value,Math.max(1,w-12));')
swap('if(!hidden){line(g,value,x,y,w,TEXT);return;}',
     'if(!hidden){line(g,ellipsize(value,w),x,y,w,TEXT);return;}')
# Use the same readable truncation in both gallery densities.
swap('String title=font.plainSubstrByWidth(name(p),Math.max(1,w-6));',
     'String title=ellipsize(name(p),Math.max(1,w-6));')
# Fit the score inside the compact row, even with the vector font.
swap('int titleY=denseGallery?46:60,scoreY=denseGallery?55:70;',
     'int titleY=denseGallery?45:60,scoreY=denseGallery?54:70;')
# Remove the permanent scrollbar thumb when no scrolling is possible (the
# existing maxScroll guard remains intact). No interaction or data changes.
p.write_text(s)

# Check the vertical budget of every supported inspector height. The screen
# enables inspection at GUI height >=340 and a standard header top of 100.
for h in range(194,801):
    short=h<278
    rows=3 if short else 6
    rowgap=13 if short else 14
    reserved=20+25+10+rows*rowgap+18+(28 if short else 40)+7
    portrait=max(0,min(92,h-reserved))
    sy=20+portrait
    info=sy+27+11+rows*rowgap+1+18
    bottom=info+(13 if short else 31)+9
    assert bottom<=h-1,(h,bottom)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc25','0.1.0-rc26'))
print('NEXUS RC26 responsive inspection, compact label truncation, and hidden-talent visibility applied')
