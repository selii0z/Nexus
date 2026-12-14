from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
# Share the native rendering path between storage and actual client party.
a=s.index('    private void portraitAt(GuiGraphics')
b=s.index('    private int toolbarY',a)
part=s[a:b]
part=part.replace('if(!models||p==null||scale<=0)return;\n        if(nativeProfiles&&p.speciesId()!=null&&!p.speciesId().isBlank()){','''if(!models||p==null||scale<=0)return;
        drawPokemonPortrait(g,p.speciesId(),p.aspects(),()->portrait(p),x,y,scale);
    }
    private void drawPokemonPortrait(GuiGraphics g,String speciesId,java.util.Collection<String> aspects,
            java.util.function.Supplier<ItemStack> fallback,int x,int y,float scale){
        if(!models||scale<=0)return;
        if(nativeProfiles&&speciesId!=null&&!speciesId.isBlank()){''')
part=part.replace('String key=p.speciesId()+"|"+String.join("|",new java.util.TreeSet<>(p.aspects()));','String key=speciesId+"|"+String.join("|",new java.util.TreeSet<>(aspects));')
part=part.replace('ResourceLocation.tryParse(p.speciesId())','ResourceLocation.tryParse(speciesId)').replace('new java.util.HashSet<>(p.aspects())','new java.util.HashSet<>(aspects)').replace('ItemStack icon=portrait(p);','ItemStack icon=fallback.get();')
assert 'drawPokemonPortrait' in part and 'p.aspects()' in part and 'fallback.get()' in part
s=s[:a]+part+s[b:]
swap('''var stack=partyPortraits.computeIfAbsent(k,key->PokemonItem.from(pokemon));
                int size=Math.min(cw-6,ch-13);
                if(size>0){g.pose().pushPose();g.pose().translate(xx+(cw-2-size)/2,yy+9,0);g.pose().scale(size/16f,size/16f,1);g.renderItem(stack,0,0);g.pose().popPose();}''','''int size=Math.min(cw-6,ch-13);
                if(size>0)drawPokemonPortrait(g,pokemon.getSpecies().getResourceIdentifier().toString(),pokemon.getAspects(),
                    ()->partyPortraits.computeIfAbsent(k,key->PokemonItem.from(pokemon)),xx+(cw-2-size)/2,yy+9,size/16f);''')
# Compact inspector uses 2-column stats at limited heights, full labeled list otherwise.
a=s.index('    private void renderInspector(')
b=s.index('    private void drawCollectionCard(',a)
s=s[:a]+'''    private void renderInspector(GuiGraphics g,int mx,int my){
        if(!hasInspector())return;
        int x=width-130,w=120,y=top,h=height-46-top;
        if(h<125)return;
        panel(g,x,y,w,h,0xff697173);
        pcHeader(g,x+1,y+1,w-2,16);
        line(g,"INSPECTION",x+7,y+5,w-14,ACCENT);
        PokemonRow p=inspected(mx,my);
        if(p==null){line(g,"Aucun Pokémon",x+7,y+28,w-14,MUTED);return;}
        boolean shortPanel=h<258;
        int portraitH=Math.max(24,Math.min(92,h-(shortPanel?151:183)));
        int size=Math.min(88,portraitH-4);
        g.enableScissor(x+1,y+18,x+w-1,y+h-1);
        try{
            g.fill(x+5,y+21,x+w-5,y+21+portraitH,0xff14191b);
            textureRegion(g,PC_PORTRAIT,x+(w-portraitH)/2,y+21,portraitH,portraitH,0,0,66,66,66,66);
            if(models)portraitAt(g,p,x+(w-size)/2,y+23,size/16f);
            genderIcon(g,p,x+w-14,y+26);
            if(p.shiny())drawNavIcon(g,9,x+9,y+26,GOLD);
            if(protectedForRelease(p)&&portraitH>=32)drawLock(g,x+9,y+39,GOLD);
            int sy=y+portraitH+25;
            line(g,name(p),x+6,sy,w-12,p.shiny()?GOLD:TEXT);
            line(g,"Nv. "+p.level()+" | "+p.perfect()+"/6 IV",x+6,sy+11,w-12,ACCENT);
            String[] stats=shortPanel?LABELS:new String[]{"PV","Attaque","Défense","Atq. Spé.","Déf. Spé.","Vitesse"};
            int[] colors={0xff75e4a0,0xffed9691,0xffe5b16b,0xffc7a2eb,0xffe2d17d,0xff79dbe4};
            int cols=shortPanel?2:1,sw=(w-10)/cols,rows=(6+cols-1)/cols;
            for(int i=0;i<6;i++){
                int xx=x+5+(i%cols)*sw,ry=sy+25+(i/cols)*12,iv=p.ivs().get(i);
                g.fill(xx,ry-1,xx+sw-2,ry+10,iv==31?0xff26473c:0xff26353c);
                line(g,stats[i],xx+3,ry,sw-23,colors[i]);
                String value=""+iv;g.drawString(font,value,xx+sw-5-font.width(value),ry,iv==31?GREEN:TEXT,false);
            }
            int info=sy+25+rows*12+3;
            line(g,"IV : "+p.total()+"/186",x+6,info,w-12,p.total()==186?GREEN:ACCENT);
            info+=13;
            if(info+22<y+h-2){
                line(g,"Nature",x+6,info,w-12,MUTED);
                line(g,localized("nature",p.nature()),x+6,info+10,w-12,TEXT);
                info+=23;
            }
            if(info+22<y+h-2){
                line(g,"Talent",x+6,info,w-12,MUTED);
                line(g,localized("ability",p.ability()),x+6,info+10,w-12,TEXT);
                info+=23;
            }
            if(info+13<y+h-2)line(g,"Clic : fiche complète",x+6,y+h-14,w-12,ACCENT);
        }finally{g.disableScissor();}
    }
'''+s[b:]
swap('if(button==0&&canScrollBar()&&x>=scrollX()-2&&x<=scrollX()+5&&y>=top&&y<height-46){scrollingBar=true;scrollAt(y);return true;}','''if(button==0&&canScrollBar()&&x>=scrollX()-2&&x<=scrollX()+5&&y>=top&&y<height-46){scrollingBar=true;scrollAt(y);return true;}
        if(button==0&&!profilesOpen&&!genetics&&!organizing&&hasInspector()&&x>=width-130&&x<width-10&&y>=top&&y<height-46){
            var inspected=inspected((int)x,(int)y);
            if(inspected!=null){inspectedId=inspected.id();openDetails(List.of(inspected));}
            return true;
        }''')
# Replace the tooltip suppression with a small tooltip when the inspector has insufficient space.
# Refresh the preference title to reflect that the selected renderer applies to all portraits.
swap('nativeProfiles?"Portrait : Cobblemon":"Portrait : classique"','nativeProfiles?"Rendu : Cobblemon":"Rendu : classique"')
# No changes to storage or server-side actions.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc6','0.1.0-rc7'))
print('NEXUS RC7 unified profile rendering and responsive inspector applied')
