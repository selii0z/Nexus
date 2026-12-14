from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
# Use the actual Cobblemon StorageSlot profile renderer, not its inventory-item renderer.
# Signature, PROFILE pose, rotation, scale and flags verified against Cobblemon 1.7.3.
swap('''    private void portraitAt(GuiGraphics g,PokemonRow p,int x,int y,float scale){
        if(!models)return;
        ItemStack icon=portrait(p);if(icon.isEmpty())return;
        g.pose().pushPose();g.pose().translate(x,y,0);g.pose().scale(scale,scale,1);
        g.renderItem(icon,0,0);g.pose().popPose();
    }''','''    private record NativePortrait(com.cobblemon.mod.common.pokemon.RenderablePokemon model,
        com.cobblemon.mod.common.client.render.models.blockbench.FloatingState state){}
    private final Map<String,NativePortrait> nativePortraits=new java.util.LinkedHashMap<>(128,0.75f,true);
    private final Set<String> failedPortraits=new HashSet<>();
    private boolean nativeProfiles=true;
    private void portraitAt(GuiGraphics g,PokemonRow p,int x,int y,float scale){
        if(!models||p==null||scale<=0)return;
        if(nativeProfiles&&p.speciesId()!=null&&!p.speciesId().isBlank()){
            String key=p.speciesId()+"|"+String.join("|",new java.util.TreeSet<>(p.aspects()));
            if(!failedPortraits.contains(key)){
                var id=ResourceLocation.tryParse(p.speciesId());
                var species=id==null?null:PokemonSpecies.getByIdentifier(id);
                if(species!=null){
                    var profile=nativePortraits.get(key);
                    if(profile==null){
                        if(nativePortraits.size()>=256)nativePortraits.remove(nativePortraits.keySet().iterator().next());
                        profile=new NativePortrait(new com.cobblemon.mod.common.pokemon.RenderablePokemon(species,new java.util.HashSet<>(p.aspects()),ItemStack.EMPTY),
                            new com.cobblemon.mod.common.client.render.models.blockbench.FloatingState());
                        nativePortraits.put(key,profile);
                    }
                    int size=Math.max(1,Math.round(16*scale));
                    g.flush();
                    g.enableScissor(x,y,x+size,y+size);
                    g.pose().pushPose();
                    boolean success=false;
                    try{
                        g.pose().translate(x+size/2.0,y+size/25.0,0);
                        float factor=2.5f*size/25f;
                        g.pose().scale(factor,factor,1);
                        var rotation=new org.joml.Quaternionf().rotationXYZ((float)Math.toRadians(13),(float)Math.toRadians(35),0f);
                        com.cobblemon.mod.common.client.gui.PokemonGuiUtilsKt.drawProfilePokemon(
                            profile.model(),g.pose(),rotation,com.cobblemon.mod.common.entity.PoseType.PROFILE,
                            profile.state(),0f,4.5f,true,false,1f,1f,1f,1f,0f,0f);
                        success=true;
                    }catch(RuntimeException ex){
                        if(failedPortraits.size()>=256)failedPortraits.clear();
                        failedPortraits.add(key);
                        nativePortraits.remove(key);
                        com.mojang.blaze3d.platform.Lighting.setupFor3DItems();
                    }finally{g.pose().popPose();g.disableScissor();}
                    if(success)return;
                }
            }
        }
        ItemStack icon=portrait(p);if(icon.isEmpty())return;
        g.pose().pushPose();
        try{g.pose().translate(x,y,0);g.pose().scale(scale,scale,1);g.renderItem(icon,0,0);}
        finally{g.pose().popPose();}
    }''')
# Expose an explicit local fallback control instead of locking the user into a renderer.
swap('if(width>=270)btn("Fond : "+WALLPAPER_NAMES[wallpaperIndex],width-150,29,138,this::cycleWallpaper);','''if(width>=270)btn("Fond : "+WALLPAPER_NAMES[wallpaperIndex],width-150,29,138,this::cycleWallpaper);
        if(width>=420)btn(nativeProfiles?"Portrait : Cobblemon":"Portrait : classique",116,29,142,()->{nativeProfiles=!nativeProfiles;saveDisplayPrefs();rebuildWidgets();});''')
swap('models=Boolean.parseBoolean(props.getProperty("models","true"));','models=Boolean.parseBoolean(props.getProperty("models","true"));\n            nativeProfiles=Boolean.parseBoolean(props.getProperty("nativeProfiles","true"));')
swap('props.setProperty("wallpaper",""+wallpaperIndex);','props.setProperty("wallpaper",""+wallpaperIndex);props.setProperty("nativeProfiles",""+nativeProfiles);')
# Avoid gender/level graphics sharing the same pixels as the larger portrait.
swap('int size=46;\n            portraitAt(g,p,center-size/2,y+5,size/16f);','int size=Math.min(43,w-20);\n            portraitAt(g,p,center-size/2,y+6,size/16f);')
# Use the exact native pointer texture to identify the inspected creature.
swap('if(selected)g.drawString(font,"✓",x+6,y+31,ACCENT,false);','''if(selected)g.drawString(font,"✓",x+6,y+31,ACCENT,false);
        if(p.id().equals(inspectedId))g.blit(pcTexture("pc_pointer"),center-5,y+3,0f,0f,11,8,11,8);''')
# Make inspector IV total explicit and fit the nature/talent rows to available height.
swap('int portraitH=Math.min(60,Math.max(24,h-145));','int portraitH=Math.min(78,Math.max(24,h-199));')
swap('int size=Math.min(58,portraitH-4);','int size=Math.min(74,portraitH-4);')
swap('int info=sy+101;\n        if(info+43<y+h){','''int info=sy+101;
        if(info+10<y+h){line(g,"Total IV : "+p.total()+"/186",x+6,info,w-12,p.total()==186?GREEN:ACCENT);info+=12;}
        if(info+43<y+h){''')
# Keep the footer from displaying content for a Pokémon no longer in storage.
swap('PokemonRow p=geneticRow(inspectedId);\n        if(p!=null)return p;','PokemonRow p=geneticRow(inspectedId);\n        if(p!=null)return p;\n        inspectedId=null;')
# Align the chosen page-size buttons by actual SIZES count.
swap('int bw=Math.max(1,(width-32)/5);','int bw=Math.max(1,(width-24-(SIZES.length-1)*2)/SIZES.length);')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc5','0.1.0-rc6'))
print('NEXUS RC6 native profile renderer and inspection refinements applied')
