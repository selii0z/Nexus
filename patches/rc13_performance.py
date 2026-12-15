from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Cache canonical appearance keys for the immutable storage rows currently displayed.
# Identity keys avoid invoking a record's potentially expensive hash on every frame.
swap('private final Set<String> failedPortraits=new HashSet<>();','''private final Set<String> failedPortraits=new HashSet<>();
    private final Map<PokemonRow,String> appearanceKeys=new java.util.IdentityHashMap<>();
    private String appearanceKey(String species,java.util.Collection<String> aspects){
        return species+"|"+String.join("|",new java.util.TreeSet<>(aspects));
    }
    private String appearanceKey(PokemonRow p){
        String key=appearanceKeys.get(p);
        if(key==null){
            if(appearanceKeys.size()>=4096)appearanceKeys.clear();
            key=appearanceKey(p.speciesId(),p.aspects());
            appearanceKeys.put(p,key);
        }
        return key;
    }''')
swap('drawPokemonPortrait(g,p.speciesId(),p.aspects(),()->portrait(p),x,y,scale);','drawPokemonPortrait(g,p.speciesId(),p.aspects(),appearanceKey(p),()->portrait(p),x,y,scale);')
swap('''    private void drawPokemonPortrait(GuiGraphics g,String speciesId,java.util.Collection<String> aspects,
            java.util.function.Supplier<ItemStack> fallback,int x,int y,float scale){
        if(!models||scale<=0)return;
        if(nativeProfiles&&speciesId!=null&&!speciesId.isBlank()){
            String key=speciesId+"|"+String.join("|",new java.util.TreeSet<>(aspects));''','''    private void drawPokemonPortrait(GuiGraphics g,String speciesId,java.util.Collection<String> aspects,
            java.util.function.Supplier<ItemStack> fallback,int x,int y,float scale){
        drawPokemonPortrait(g,speciesId,aspects,appearanceKey(speciesId,aspects),fallback,x,y,scale);
    }
    private void drawPokemonPortrait(GuiGraphics g,String speciesId,java.util.Collection<String> aspects,String key,
            java.util.function.Supplier<ItemStack> fallback,int x,int y,float scale){
        if(!models||scale<=0)return;
        if(nativeProfiles&&speciesId!=null&&!speciesId.isBlank()){''')
# Resolve species and allocate pose state only on cache misses, not once per draw.
swap('''                var id=ResourceLocation.tryParse(speciesId);
                var species=id==null?null:PokemonSpecies.getByIdentifier(id);
                if(species!=null){
                    var profile=nativePortraits.get(key);
                    if(profile==null){
                        if(nativePortraits.size()>=256)nativePortraits.remove(nativePortraits.keySet().iterator().next());
                        profile=new NativePortrait(new com.cobblemon.mod.common.pokemon.RenderablePokemon(species,new java.util.HashSet<>(aspects),ItemStack.EMPTY),
                            new com.cobblemon.mod.common.client.render.models.blockbench.FloatingState());
                        nativePortraits.put(key,profile);
                    }''','''                var profile=nativePortraits.get(key);
                if(profile==null){
                    var id=ResourceLocation.tryParse(speciesId);
                    var species=id==null?null:PokemonSpecies.getByIdentifier(id);
                    if(species!=null){
                        if(nativePortraits.size()>=256)nativePortraits.remove(nativePortraits.keySet().iterator().next());
                        profile=new NativePortrait(new com.cobblemon.mod.common.pokemon.RenderablePokemon(species,new java.util.HashSet<>(aspects),ItemStack.EMPTY),
                            new com.cobblemon.mod.common.client.render.models.blockbench.FloatingState());
                        nativePortraits.put(key,profile);
                    }
                }
                if(profile!=null){''')
# The party already computed a canonical appearance key for the fallback.
swap('drawPokemonPortrait(g,pokemon.getSpecies().getResourceIdentifier().toString(),pokemon.getAspects(),\n                    ()->partyPortraits.computeIfAbsent','drawPokemonPortrait(g,pokemon.getSpecies().getResourceIdentifier().toString(),pokemon.getAspects(),k,\n                    ()->partyPortraits.computeIfAbsent')
# Cache the last inspected row, invalidated whenever filters/data are reapplied.
swap('private UUID inspectedId,rangeAnchor;','private UUID inspectedId,rangeAnchor;\n    private PokemonRow inspectedCache;')
swap('PokemonRow hovered=shown.get(idx);inspectedId=hovered.id();return hovered;','PokemonRow hovered=shown.get(idx);inspectedId=hovered.id();inspectedCache=hovered;return hovered;')
swap('''PokemonRow p=inspectedId==null?null:shown.stream().filter(row->row.id().equals(inspectedId)).findFirst().orElse(null);
        if(p!=null)return p;
        inspectedId=null;
        return shown.isEmpty()?null:shown.getFirst();''','''if(inspectedCache!=null&&inspectedCache.id().equals(inspectedId))return inspectedCache;
        if(inspectedId!=null){
            for(var row:shown)if(row.id().equals(inspectedId)){inspectedCache=row;return row;}
        }
        inspectedId=null;inspectedCache=null;
        return shown.isEmpty()?null:shown.getFirst();''')
swap('private void apply(boolean reset){rangeAnchor=null;region=', 'private void apply(boolean reset){rangeAnchor=null;inspectedCache=null;appearanceKeys.clear();region=')
# No changes to Pokemon storage, server permissions or rendering quality settings.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc12','0.1.0-rc13'))
print('NEXUS RC13 bounded appearance and inspection caches applied')
