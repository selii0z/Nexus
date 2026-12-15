from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Default collection becomes a continuous gallery. The other modes remain
# available for detailed breeding and dense browsing.
swap('private String viewName(){return compact?"Élevage":switch(gridMode){case 1->"Grande";case 2->"Mosaïque";default->"Grille";};}',
     'private String viewName(){return compact?"Élevage":switch(gridMode){case 1->"Grande";case 2->"Mosaïque";default->"Galerie";};}')
swap('case 3->"Élevage";default->"Grille standard";','case 3->"Élevage";default->"Galerie";')
swap('default->"Portrait central et six IV";','default->"Portraits libres • IV parfaits en six points";')
# Route the default gallery around the old rigid rectangular card renderer.
swap('''            int edge=selected?0xff79e4df:p.shiny()?0xffe6be65:hover?0xff568d98:0xff34444c;''',
     '''            if(!compact&&gridMode==0){
                drawCollectionCard(g,p,x,y,selected,hover);
                continue;
            }
            int edge=selected?0xff79e4df:p.shiny()?0xffe6be65:hover?0xff568d98:0xff34444c;''')
# Remove the later duplicate call (now immediately preceding the mosaic branch).
swap('''            if(!compact&&gridMode==0){
                drawCollectionCard(g,p,x,y,selected,hover);
                continue;
            }
            if(mosaic()){''','''            if(mosaic()){''')
# Avoid the native grid image: its opaque black slots are inappropriate when
# the central area is a gallery. Keep the optional wallpaper and other modes.
swap('''            screenWallpaper(g,gridX,top,gridWidth(),height-46-top);
            if(wallpaperIndex==0){
                textureRegion(g,pcTexture("pc_screen_grid"),gridX,top,gridWidth(),height-46-top,0,0,160,133,160,133);
            }''','''            if(!compact&&gridMode==0){
                g.fillGradient(gridX,top,gridRight(),height-46,0xff25444a,0xff15292e);
                screenWallpaper(g,gridX,top,gridWidth(),height-46-top);
            }else{
                screenWallpaper(g,gridX,top,gridWidth(),height-46-top);
                if(wallpaperIndex==0)
                    textureRegion(g,pcTexture("pc_screen_grid"),gridX,top,gridWidth(),height-46-top,0,0,160,133,160,133);
            }''')
a=s.index('    private void drawCollectionCard(GuiGraphics')
b=s.index('    private void drawLock(',a)
s=s[:a]+'''    // Rounded pixel silhouette, without drawing a box around every creature.
    private void softTile(GuiGraphics g,int x,int y,int w,int h,int color){
        if(w<8||h<8)return;
        g.fill(x+4,y,x+w-4,y+h,color);
        g.fill(x+2,y+2,x+4,y+h-2,color);
        g.fill(x+w-4,y+2,x+w-2,y+h-2,color);
        g.fill(x,y+4,x+2,y+h-4,color);
        g.fill(x+w-2,y+4,x+w,y+h-4,color);
    }
    private void ivDot(GuiGraphics g,int x,int y,boolean perfect){
        int c=perfect?GREEN:0xff566b70;
        g.fill(x+1,y,x+4,y+5,c);
        g.fill(x,y+1,x+1,y+4,c);
        g.fill(x+4,y+1,x+5,y+4,c);
    }
    private void drawCollectionCard(GuiGraphics g,PokemonRow p,int x,int y,boolean selected,boolean hover){
        int w=cardW-4,center=x+w/2;
        if(w<35)return;
        if(selected||hover)softTile(g,x+3,y+1,w-6,rowHeight()-6,selected?0xb03d777b:0x604a777b);
        int scoreColor=p.perfect()==6?GREEN:p.perfect()>=5?ACCENT:0xffa4b9bc;
        // Portraits are not placed on opaque slot textures anymore.
        // A larger rendering region leaves the title and IV dots unobstructed.
        if(models){
            int size=Math.min(56,w-24);
            portraitAt(g,p,center-size/2,y+6,size/16f);
        }else drawNavIcon(g,0,center-5,y+29,MUTED);
        line(g,"N"+p.level(),x+6,y+5,w-22,0xffb7cbce);
        genderIcon(g,p,x+w-12,y+5);
        if(p.shiny())shinyBadge(g,x+w-16,y+17,11);
        if(p.favorite())drawNavIcon(g,9,x+w-15,y+30,ACCENT);
        if(protectedForRelease(p))drawLock(g,x+6,y+19,GOLD);
        if(selected)g.drawString(font,"✓",x+6,y+32,ACCENT,false);
        // Only a subtle pointer for hover, with no full-time card border.
        if(hover)g.blit(pcTexture("pc_pointer"),center-5,y+1,0f,0f,11,8,11,8);
        String title=font.plainSubstrByWidth(name(p),Math.max(1,w-12));
        g.drawString(font,title,center-font.width(title)/2,y+59,p.shiny()?GOLD:TEXT,false);
        // Six visual markers in PV, ATQ, DEF, AS, DS, VIT order.
        // Exact IV values live in inspection and in the dedicated breeding view.
        String score=p.perfect()+"/6";
        int scoreWidth=font.width(score),dotWidth=5,step=7;
        int groupWidth=5*step+dotWidth+5+scoreWidth;
        if(groupWidth<=w-8){
            int left=center-groupWidth/2;
            for(int j=0;j<6;j++)ivDot(g,left+j*step,y+72,p.ivs().get(j)==31);
            g.drawString(font,score,left+5*step+dotWidth+5,y+70,scoreColor,false);
        }else{
            g.drawCenteredString(font,score,center,y+70,scoreColor);
        }
    }
'''+s[b:]
# A light top and bottom seam rather than a thick rim around the continuous gallery.
swap('''            pcFrame(g,gridX-5,top-5,gridRight()-gridX+10,height-46-top+5);
            g.enableScissor(gridX,top,gridRight(),height-46);''','''            if(!compact&&gridMode==0){
                g.fill(gridX-2,top-2,gridRight()+2,height-44,0xff314c50);
            }else pcFrame(g,gridX-5,top-5,gridRight()-gridX+10,height-46-top+5);
            g.enableScissor(gridX,top,gridRight(),height-46);''')
swap('''            g.fill(gridX-1,top-1,gridRight()+1,top,0xff82a5a2);
            g.fill(gridX-1,top,gridX,height-46,0xff668c8a);
            g.fill(gridRight(),top,gridRight()+1,height-46,0xff668c8a);''','''            int seam=!compact&&gridMode==0?0xff456568:0xff668c8a;
            g.fill(gridX-1,top-1,gridRight()+1,top,seam);
            g.fill(gridX-1,top,gridX,height-46,seam);
            g.fill(gridRight(),top,gridRight()+1,height-46,seam);''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc17','0.1.0-rc18'))
print('NEXUS RC18 continuous collection gallery and visual IV indicators applied')
