from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Cobblemon's original 208x189 glow has a transparent 174x155 center.
# Nine-slice the outer glow only, at a constant 5px GUI width, behind the slots.
swap('    private void pcFrame(GuiGraphics g,int x,int y,int w,int h){','''    private void nativeScreenGlow(GuiGraphics g,int x,int y,int w,int h){
        if(w<20||h<20)return;
        var texture=wallpaperIndex==0?pcTexture("pc_screen_glow"):
            pcTexture("wallpaper/biome/glow/wallpaper_biome_"+WALLPAPER_FILES[wallpaperIndex]);
        int b=5,u=17,iw=174,ih=155,tw=208,th=189;
        textureRegion(g,texture,x-b,y-b,b,b,0,0,u,u,tw,th);
        textureRegion(g,texture,x,y-b,w,b,u,0,iw,u,tw,th);
        textureRegion(g,texture,x+w,y-b,b,b,u+iw,0,u,u,tw,th);
        textureRegion(g,texture,x-b,y,b,h,0,u,u,ih,tw,th);
        textureRegion(g,texture,x+w,y,b,h,u+iw,u,u,ih,tw,th);
        textureRegion(g,texture,x-b,y+h,b,b,0,u+ih,u,u,tw,th);
        textureRegion(g,texture,x,y+h,w,b,u,u+ih,iw,u,tw,th);
        textureRegion(g,texture,x+w,y+h,b,b,u+iw,u+ih,u,u,tw,th);
    }
    private void pcFrame(GuiGraphics g,int x,int y,int w,int h){''')
swap('g.fill(x+2,y+h-3,x+w-2,y+h-2,0xff242b2d);\n    }','''g.fill(x+2,y+h-3,x+w-2,y+h-2,0xff242b2d);
        nativeScreenGlow(g,x+5,y+5,w-10,h-10);
    }''')
swap('screenWallpaper(g,gridX,top,gridWidth(),height-46-top);','''screenWallpaper(g,gridX,top,gridWidth(),height-46-top);
            if(wallpaperIndex==0){
                textureRegion(g,pcTexture("pc_screen_grid"),gridX,top,gridWidth(),height-46-top,0,0,160,133,160,133);
            }''')
# Layered, restrained bevels on interactive buttons; no post-processing blur.
swap('g.fill(x,y,x+w,y+h,edge);g.fill(x+1,y+1,x+w-1,y+h-1,fill);','''g.fill(x,y,x+w,y+h,0xff12191c);g.fill(x+1,y+1,x+w-1,y+h-1,edge);
            if(w>=6&&h>=6){
                g.fill(x+2,y+2,x+w-2,y+h-2,fill);
                g.fill(x+2,y+2,x+w-2,y+3,hot?0xff739b9d:chosen?0xff5d9392:danger?0xff75434a:0xff506068);
                g.fill(x+2,y+h-3,x+w-2,y+h-2,0xff121e24);
            }''')
# Only animate an edge on hover, never the Pokemon or its text.
swap('drawCollectionCard(g,p,x,y,selected);','drawCollectionCard(g,p,x,y,selected,hover);')
swap('private void drawCollectionCard(GuiGraphics g,PokemonRow p,int x,int y,boolean selected){','private void drawCollectionCard(GuiGraphics g,PokemonRow p,int x,int y,boolean selected,boolean hover){')
swap('textureRegion(g,pcTexture("pc_slot_overlay"),x+4,y+3,w-7,47,0,0,25,25,25,25);','''textureRegion(g,pcTexture("pc_slot_overlay"),x+4,y+3,w-7,47,0,0,25,25,25,25);
        if(hover){
            int alpha=104+(int)(24*Math.sin(System.nanoTime()/350_000_000.0));
            int highlight=(alpha<<24)|0x98eee6;
            g.fill(x+4,y+3,x+w-3,y+4,highlight);
            g.fill(x+4,y+4,x+5,y+49,highlight);
            g.fill(x+w-4,y+4,x+w-3,y+49,highlight);
        }''')
# Retain the last inspected Pokemon on leaving the grid, so the inspector
# doesn't jump back to an older selection when the user clicks its panel.
swap('if(row<visibleRows&&(mx-gridX)%cardW<cardW-4&&(my-top)%rowHeight()<rowHeight()-4&&idx>=0&&idx<Math.min(shown.size(),start()+count()))return shown.get(idx);','''if(row<visibleRows&&(mx-gridX)%cardW<cardW-4&&(my-top)%rowHeight()<rowHeight()-4&&idx>=0&&idx<Math.min(shown.size(),start()+count())){
                PokemonRow hovered=shown.get(idx);inspectedId=hovered.id();return hovered;
            }''')
swap('PokemonRow p=geneticRow(inspectedId);\n        if(p!=null)return p;\n        inspectedId=null;','''PokemonRow p=inspectedId==null?null:shown.stream().filter(row->row.id().equals(inspectedId)).findFirst().orElse(null);
        if(p!=null)return p;
        inspectedId=null;''')
swap('if(p.id().equals(inspectedId))g.blit(pcTexture("pc_pointer"),center-5,y+3,0f,0f,11,8,11,8);','if(hover||p.id().equals(inspectedId)&&hasInspector())g.blit(pcTexture("pc_pointer"),center-5,y+3,0f,0f,11,8,11,8);')
# Leave enough room for both nature and ability rather than enlarging the portrait
# at their expense; switch the stats layout when height is limited.
swap('boolean shortPanel=h<258;\n        int portraitH=Math.max(24,Math.min(92,h-(shortPanel?151:183)));','boolean shortPanel=h<282;\n        int portraitH=Math.max(24,Math.min(92,h-(shortPanel?158:194)));')
# At small heights, combine label and value on one line to preserve both entries.
swap('''if(info+22<y+h-2){
                line(g,"Nature",x+6,info,w-12,MUTED);
                line(g,localized("nature",p.nature()),x+6,info+10,w-12,TEXT);
                info+=23;
            }
            if(info+22<y+h-2){
                line(g,"Talent",x+6,info,w-12,MUTED);
                line(g,localized("ability",p.ability()),x+6,info+10,w-12,TEXT);
                info+=23;
            }''','''if(shortPanel){
                if(info+10<y+h-2){
                    line(g,"Nature : "+localized("nature",p.nature()),x+6,info,w-12,TEXT);info+=12;
                }
                if(info+10<y+h-2){
                    line(g,"Talent : "+localized("ability",p.ability()),x+6,info,w-12,TEXT);info+=12;
                }
            }else{
                if(info+22<y+h-2){
                    line(g,"Nature",x+6,info,w-12,MUTED);
                    line(g,localized("nature",p.nature()),x+6,info+10,w-12,TEXT);info+=23;
                }
                if(info+22<y+h-2){
                    line(g,"Talent",x+6,info,w-12,MUTED);
                    line(g,localized("ability",p.ability()),x+6,info+10,w-12,TEXT);info+=23;
                }
            }''')
# No changes to network/storage actions or the Cobblemon PC.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc7','0.1.0-rc8'))
print('NEXUS RC8 native glow, bevels and responsive inspection applied')
