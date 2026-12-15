from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Store only the real held item's registry id in each server-authoritative
# PC row. No inventory mutations and no arbitrary item components.
p=root/'src/main/java/fr/nexus/core/PokemonRow.java'
s=p.read_text()
swap('String folder, boolean hiddenTalent) {','String folder, boolean hiddenTalent, String heldItemId) {')
swap('    public int perfect(){','''    public PokemonRow(UUID id,int box,int slot,String speciesKey,String fallback,int level,String gender,boolean shiny,List<Integer> ivs,String nature,String ability,List<String> eggGroups,boolean favorite,String speciesId,List<String> aspects,String folder,boolean hiddenTalent){
        this(id,box,slot,speciesKey,fallback,level,gender,shiny,ivs,nature,ability,eggGroups,favorite,speciesId,aspects,folder,hiddenTalent,"");
    }
    public int perfect(){''')
p.write_text(s)
p=root/'src/main/java/fr/nexus/Nexus.java'
s=p.read_text()
swap('e.registrar("15")','e.registrar("16")')
swap('organization.folder(p.getUuid()),talentType(p)==PokemonDetails.Talent.HIDDEN));',
     'organization.folder(p.getUuid()),talentType(p)==PokemonDetails.Talent.HIDDEN,p.heldItem().isEmpty()?"":net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(p.heldItem().getItem()).toString()));')
swap('b.writeBoolean(row.hiddenTalent());}','b.writeBoolean(row.hiddenTalent());b.writeUtf(row.heldItemId(),256);}')
swap('speciesId,aspects,b.readUtf(32),b.readBoolean()));','speciesId,aspects,b.readUtf(32),b.readBoolean(),b.readUtf(256)));')
p.write_text(s)
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
swap('    private int parentPickRows(){return Math.max(1,(height-108)/24);}','''    private static final int PARENT_PICK_STEP=36,PARTNER_STEP=30;
    private ItemStack heldPreview(PokemonRow p){
        if(p==null||p.heldItemId().isEmpty())return ItemStack.EMPTY;
        var id=ResourceLocation.tryParse(p.heldItemId());
        if(id==null)return ItemStack.EMPTY;
        var item=net.minecraft.core.registries.BuiltInRegistries.ITEM.get(id);
        return new ItemStack(item);
    }
    private void drawHeldPreview(GuiGraphics g,PokemonRow p,int x,int y,int w,int mx,int my){
        if(w<18)return;
        softTile(g,x,y,18,18,0xff152228);
        var stack=heldPreview(p);
        if(!stack.isEmpty())g.renderItem(stack,x+1,y+1);
        else line(g,"—",x+5,y+5,10,MUTED);
        String label=p.heldItemId().isEmpty()?"Aucun objet":stack.isEmpty()?p.heldItemId():stack.getHoverName().getString();
        if(w>=42)line(g,label,x+22,y+5,w-24,p.heldItemId().isEmpty()?MUTED:ACCENT);
    }
    private int parentPickRows(){return Math.max(1,(height-108)/PARENT_PICK_STEP);}''')
swap('''            int y=66+i*24;
            if(y+22>height-42)break;
            PokemonRow p=parentChoices.get(parentPickPage*rows+i);
            softTile(g,12,y,width-24,22,mx>=12&&mx<width-12&&my>=y&&my<y+22?0xff30484f:0xff233238);
            if(models)portraitAt(g,p,15,y+1,1.125f);
            int x=models?38:16;
            genderIcon(g,p,x,y+7);
            line(g,name(p)+" • "+p.perfect()+"/6 IV • "+localized("nature",p.nature())+" • "+localized("ability",p.ability())+" • Boîte "+(p.box()+1)+", case "+(p.slot()+1),x+10,y+6,width-x-26,p.perfect()==6?GREEN:TEXT);''',
     '''            int y=66+i*PARENT_PICK_STEP;
            if(y+PARENT_PICK_STEP-2>height-42)break;
            PokemonRow p=parentChoices.get(parentPickPage*rows+i);
            softTile(g,12,y,width-24,PARENT_PICK_STEP-2,mx>=12&&mx<width-12&&my>=y&&my<y+PARENT_PICK_STEP-2?0xff30484f:0xff233238);
            portraitAt(g,p,15,y+2,1.875f);
            int x=50,itemW=Math.min(170,Math.max(58,(width-24)/3)),ix=width-12-itemW;
            genderIcon(g,p,x,y+6);
            line(g,name(p)+" • "+p.perfect()+"/6 IV"+(p.shiny()?" • Shiny":""),x+12,y+5,Math.max(1,ix-x-18),p.shiny()?GOLD:p.perfect()==6?GREEN:TEXT);
            line(g,localized("nature",p.nature())+" • "+localized("ability",p.ability())+" • B"+(p.box()+1)+" / "+(p.slot()+1),x+12,y+19,Math.max(1,ix-x-18),MUTED);
            drawHeldPreview(g,p,ix,y+8,itemW-4,mx,my);''')
swap('int row=(int)(y-66)/24,index=parentPickPage*parentPickRows()+row;',
     'int row=(int)(y-66)/PARENT_PICK_STEP,index=parentPickPage*parentPickRows()+row;')
swap('((int)(y-66)%24)<22','((int)(y-66)%PARENT_PICK_STEP)<PARENT_PICK_STEP-2')
# Parent cards: reserve right area for real item, below Choose button.
swap('''        if(models)portraitAt(g,p,x+6,y+6,40/16f);
        genderIcon(g,p,x+40,y+6);''',
     '''        portraitAt(g,p,x+6,y+6,40/16f);
        int itemW=w>=200?Math.min(140,Math.max(68,w/3)):22;
        int infoW=Math.max(1,w-60-itemW-6);
        drawHeldPreview(g,p,x+w-itemW-5,y+27,itemW,-1,-1);
        genderIcon(g,p,x+40,y+6);''')
swap('line(g,localized("nature",p.nature()),x+54,y+30,w-60,MUTED);',
     'line(g,localized("nature",p.nature()),x+54,y+30,infoW,MUTED);')
swap('abilityLine(g,localized("ability",p.ability()),x+54,y+41,w-60,p.hiddenTalent());',
     'abilityLine(g,localized("ability",p.ability()),x+54,y+41,infoW,p.hiddenTalent());')
# Suggested partners: same real item preview and actual Pokemon miniature.
swap('private int partnerRows(){return Math.max(1,(height-204-geneticsShift()-breedBand())/16);}',
     'private int partnerRows(){return Math.max(1,(height-204-geneticsShift()-breedBand())/PARTNER_STEP);}')
a=s.index('    private void renderGenetics(')
b=s.index('    private String compatibilityLabel',a)
part=s[a:b]
assert '186+shift+breedBand()+i*16' in part
part=part.replace('186+shift+breedBand()+i*16','186+shift+breedBand()+i*PARTNER_STEP').replace('if(y+15>height-18)break;','if(y+PARTNER_STEP-2>height-18)break;')
# Resize row background and selection borders by inspecting all row
# coordinates in this isolated loop.
i=part.index('int y=186+shift+breedBand()+i*PARTNER_STEP')
j=part.index('line(g,label,28,y+3,width-48,c.pokemon().perfect()==6?GREEN:TEXT);',i)
k=j+len('line(g,label,28,y+3,width-48,c.pokemon().perfect()==6?GREEN:TEXT);')
loop=part[i:k]
loop=loop.replace('y+15','y+PARTNER_STEP-2').replace('y+16','y+PARTNER_STEP').replace('y+14','y+PARTNER_STEP-3')
loop=loop.replace('genderIcon(g,c.pokemon(),17,y+3);','''portraitAt(g,c.pokemon(),15,y+1,1.625f);
            int itemW=Math.min(160,Math.max(58,(width-24)/4)),ix=width-12-itemW;
            genderIcon(g,c.pokemon(),45,y+9);''')
loop=loop.replace('line(g,label,28,y+3,width-48,c.pokemon().perfect()==6?GREEN:TEXT);','''line(g,label,57,y+9,Math.max(1,ix-63),c.pokemon().perfect()==6?GREEN:TEXT);
            drawHeldPreview(g,c.pokemon(),ix,y+5,itemW-4,mx,my);''')
part=part[:i]+loop+part[k:]
s=s[:a]+part+s[b:]
swap('int row=(int)(y-186-geneticsShift()-breedBand())/16',
     'int row=(int)(y-186-geneticsShift()-breedBand())/PARTNER_STEP')
# Correct singular and distinguish unsupported held items from empty ones.
swap('line(g,"Sur "+n+" œufs : au moins un 6 IV = "+pct(fr.nexus.core.BreedingOdds.atLeastOne(r.p6(),n)),lx,y+128,w-12,ACCENT);',
     'line(g,"Sur "+n+(n==1?" œuf":" œufs")+" : au moins un 6 IV = "+pct(fr.nexus.core.BreedingOdds.atLeastOne(r.p6(),n)),lx,y+128,w-12,ACCENT);')
swap('if(simButtonA!=null&&simA==-1)simButtonA.setMessage(Component.literal("A : Réel ("+itemLabel(r.realA())+")"));',
     'if(simButtonA!=null&&simA==-1)simButtonA.setMessage(Component.literal("A : Réel ("+(r.realA()==0&&!a.heldItemId().isEmpty()?"Sans effet IV/nature":itemLabel(r.realA()))+")"));')
swap('if(simButtonB!=null&&simB==-1)simButtonB.setMessage(Component.literal("B : Réel ("+itemLabel(r.realB())+")"));',
     'if(simButtonB!=null&&simB==-1)simButtonB.setMessage(Component.literal("B : Réel ("+(r.realB()==0&&!b.heldItemId().isEmpty()?"Sans effet IV/nature":itemLabel(r.realB()))+")"));')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc38','0.1.0-rc39'))
print('NEXUS RC39: server-authoritative held item IDs, real item icons and Pokemon portraits in parent selection and suggestions')
