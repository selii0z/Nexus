from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
swap('    private static final ResourceLocation PC_BASE=', '''    private int wallpaperIndex=0;
    private static final String[] WALLPAPER_NAMES={"Turquoise","Forêt","Océan","Grotte","Nether","End"};
    private static final String[] WALLPAPER_FILES={"","forest","ocean","cave","nether","the_end"};
    private static ResourceLocation pcTexture(String name){return ResourceLocation.fromNamespaceAndPath("cobblemon","textures/gui/pc/"+name+".png");}
    private ResourceLocation wallpaper(){return wallpaperIndex==0?null:pcTexture("wallpaper/biome/wallpaper_biome_"+WALLPAPER_FILES[wallpaperIndex]);}
    private void cycleWallpaper(){
        wallpaperIndex=(wallpaperIndex+1)%WALLPAPER_NAMES.length;
        saveDisplayPrefs();rebuildWidgets();
    }
    private void screenWallpaper(GuiGraphics g,int x,int y,int w,int h){
        var texture=wallpaper();
        if(texture!=null){
            // Preserve the artwork aspect ratio; crop centrally instead of stretching it.
            int rw=174,rh=155;
            if(w*(long)rh>h*(long)rw)rh=Math.max(1,(int)(h*(long)rw/w));
            else rw=Math.max(1,(int)(w*(long)rh/h));
            textureRegion(g,texture,x,y,w,h,(174-rw)/2,(155-rh)/2,rw,rh,174,155);
            g.fill(x,y,x+w,y+h,0x500d1819);
        }
    }
    private static final ResourceLocation PC_BASE=''')
swap('models=Boolean.parseBoolean(props.getProperty("models","true"));','''models=Boolean.parseBoolean(props.getProperty("models","true"));
            int wp=Integer.parseInt(props.getProperty("wallpaper","0"));
            wallpaperIndex=wp>=0&&wp<WALLPAPER_NAMES.length?wp:0;''')
swap('props.setProperty("pageSizeIndex",""+sizeIndex);props.setProperty("models",""+models);','props.setProperty("pageSizeIndex",""+sizeIndex);props.setProperty("models",""+models);props.setProperty("wallpaper",""+wallpaperIndex);')
swap('btn("Retour",12,29,100,()->{viewsOpen=false;rebuildWidgets();});','''btn("Retour",12,29,100,()->{viewsOpen=false;rebuildWidgets();});
        if(width>=270)btn("Fond : "+WALLPAPER_NAMES[wallpaperIndex],width-150,29,138,this::cycleWallpaper);''')
swap('sectionHeader(g,"MODES D’AFFICHAGE","");line(g,"POKÉMON PAR PAGE",12,height-54,width-24,ACCENT);','sectionHeader(g,"MODES D’AFFICHAGE","");line(g,"POKÉMON PAR PAGE",12,height-54,width-24,ACCENT);')
swap('pcFrame(g,gridX-5,top-5,gridRight()-gridX+10,height-46-top+5);\n            g.enableScissor(gridX,top,gridRight(),height-46);','''pcFrame(g,gridX-5,top-5,gridRight()-gridX+10,height-46-top+5);
            g.enableScissor(gridX,top,gridRight(),height-46);
            screenWallpaper(g,gridX,top,gridWidth(),height-46-top);''')
swap('g.fill(x+1,y+1,x+cardW-5,y+rowHeight()-5,selected?0xff264b53:hover?0xff263d4a:0xff202b32);','g.fill(x+1,y+1,x+cardW-5,y+rowHeight()-5,selected?0xff264b53:hover?0xff263d4a:!compact&&gridMode==0&&wallpaperIndex!=0?0xb0202b32:0xff202b32);')
swap('g.fill(x+4,y+3,x+w-3,y+50,0xff286b70);','''g.fill(x+4,y+3,x+w-3,y+50,wallpaperIndex==0?0xff286b70:0x90263c3e);
        textureRegion(g,pcTexture("pc_slot_overlay"),x+4,y+3,w-7,47,0,0,25,25,25,25);''')
swap('g.fill(x+4,y+49,x+w-3,y+50,0xff3b8083);','g.fill(x+4,y+49,x+w-3,y+50,wallpaperIndex==0?0xff3b8083:0xff47615f);')
swap('String label=getMessage().getString();\n            boolean hot=', '''String label=getMessage().getString();
            if(label.equals("<")||label.equals(">")){
                boolean previous=label.equals("<"),available=previous?page>0:page<pages()-1;
                panel(g,x,y,w,h,available&&isHoveredOrFocused()?ACCENT:EDGE);
                int ix=x+(w-14)/2,iy=y+(h-14)/2;
                g.blit(pcTexture(previous?"pc_arrow_previous":"pc_arrow_next"),ix,iy,0f,available?14f:0f,14,14,14,28);
                return;
            }
            boolean hot=''')
swap('String text=font.plainSubstrByWidth(label,Math.max(1,w-(nav?25:8)));\n            if(nav)drawNavIcon(g,navKind(label),x+6,y+5,chosen||hot?ACCENT:0xff94aeb8);\n            g.drawString(font,text,nav?x+21:x+(w-font.width(text))/2,y+(h-8)/2,color,false);','''boolean filterIcon=!nav&&label.startsWith("Filtres")&&w>=75;
            boolean wallpaperIcon=!nav&&label.startsWith("Fond : ")&&w>=75;
            String text=font.plainSubstrByWidth(label,Math.max(1,w-(nav||filterIcon||wallpaperIcon?25:8)));
            if(nav)drawNavIcon(g,navKind(label),x+6,y+5,chosen||hot?ACCENT:0xff94aeb8);
            else if(filterIcon)g.blit(pcTexture("pc_icon_filter"),x+4,y+2,0f,hot||chosen?16f:0f,16,16,16,32);
            else if(wallpaperIcon)g.blit(pcTexture("pc_button_set_wallpaper"),x+2,y,0f,hot?20f:0f,20,20,20,40);
            g.drawString(font,text,nav||filterIcon||wallpaperIcon?x+23:x+(w-font.width(text))/2,y+(h-8)/2,color,false);''')
# Keep the visual page size choices ascending, without changing saved indices.
swap('for(int i=0;i<SIZES.length;i++){\n            final int index=i;\n            btn((sizeIndex==i?"✓ ":"")+(SIZES[i]==Integer.MAX_VALUE?"Tout":""+SIZES[i]),12+i*(bw+2),height-42,bw,()->{','''int[] order={3,0,1,2,4};
        for(int i=0;i<order.length;i++){
            final int index=order[i];
            btn((sizeIndex==index?"✓ ":"")+(SIZES[index]==Integer.MAX_VALUE?"Tout":""+SIZES[index]),12+i*(bw+2),height-42,bw,()->{''')
# The inspector must not exceed its panel when available height is short.
swap('int portraitH=Math.min(60,Math.max(32,h-171));','int portraitH=Math.min(60,Math.max(24,h-145));')
# Add a native border around the storage glass without drawing over portraits.
swap('        renderInspector(g,mx,my);\n        super.render(g,mx,my,delta);','''        if(height>top+46){
            g.fill(gridX-1,top-1,gridRight()+1,top,0xff82a5a2);
            g.fill(gridX-1,top,gridX,height-46,0xff668c8a);
            g.fill(gridRight(),top,gridRight()+1,height-46,0xff668c8a);
        }
        renderInspector(g,mx,my);
        super.render(g,mx,my,delta);''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc4','0.1.0-rc5'))
print('NEXUS RC5 native PC controls and personal wallpapers applied')
