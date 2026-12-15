from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Cobblemon's existing localized descriptions and form-specific egg groups.
# Standard nature modifiers, not changes to raw IVs or EVs.
swap('    private String ellipsize(String value,int maxWidth){','''    private record NatureEffect(String up,String down){}
    private NatureEffect natureEffect(String nature){
        return switch(nature.toLowerCase(Locale.ROOT)){
            case "lonely"->new NatureEffect("ATQ","DEF");
            case "brave"->new NatureEffect("ATQ","VIT");
            case "adamant"->new NatureEffect("ATQ","AS");
            case "naughty"->new NatureEffect("ATQ","DS");
            case "bold"->new NatureEffect("DEF","ATQ");
            case "relaxed"->new NatureEffect("DEF","VIT");
            case "impish"->new NatureEffect("DEF","AS");
            case "lax"->new NatureEffect("DEF","DS");
            case "timid"->new NatureEffect("VIT","ATQ");
            case "hasty"->new NatureEffect("VIT","DEF");
            case "jolly"->new NatureEffect("VIT","AS");
            case "naive"->new NatureEffect("VIT","DS");
            case "modest"->new NatureEffect("AS","ATQ");
            case "mild"->new NatureEffect("AS","DEF");
            case "quiet"->new NatureEffect("AS","VIT");
            case "rash"->new NatureEffect("AS","DS");
            case "calm"->new NatureEffect("DS","ATQ");
            case "gentle"->new NatureEffect("DS","DEF");
            case "sassy"->new NatureEffect("DS","VIT");
            case "careful"->new NatureEffect("DS","AS");
            case "hardy","docile","serious","bashful","quirky"->new NatureEffect("","");
            default->null;
        };
    }
    private String fullNatureStat(String stat){
        return switch(stat){case "ATQ"->"Attaque";case "DEF"->"Défense";
            case "AS"->"Attaque Spéciale";case "DS"->"Défense Spéciale";
            case "VIT"->"Vitesse";default->stat;};
    }
    private void natureModifiers(GuiGraphics g,String nature,int x,int y,int w){
        var e=natureEffect(nature);
        if(e==null){line(g,"Effet inconnu",x,y,w,MUTED);return;}
        if(e.up().isEmpty()){line(g,"Neutre",x,y,w,MUTED);return;}
        String up="+"+e.up()+" 10%",down="-"+e.down()+" 10%";
        if(font.width(up)+font.width(down)+5>w){up="+"+e.up();down="-"+e.down();}
        line(g,up,x,y,w,GREEN);
        int nx=x+font.width(up)+5;
        line(g,down,nx,y,Math.max(1,x+w-nx),0xffed9691);
    }
    private String eggGroupNames(PokemonRow p){
        if(p.eggGroups().isEmpty())return "Non renseigné";
        return p.eggGroups().stream().map(v->localized("egg_group",v)).collect(java.util.stream.Collectors.joining(" / "));
    }
    private String abilityDescription(String ability){
        String key="cobblemon.ability."+ability.toLowerCase(Locale.ROOT)+".desc";
        return Component.translatableWithFallback(key,"Description indisponible pour ce talent.").getString();
    }
    private void addWrappedTip(List<Component> tip,String value){
        for(String paragraph:value.split("\\\\n")){
            String rest=paragraph.trim();
            while(!rest.isEmpty()){
                String part=font.plainSubstrByWidth(rest,220);
                if(part.isEmpty())break;
                if(part.length()<rest.length()){
                    int space=part.lastIndexOf(' ');
                    if(space>0)part=part.substring(0,space);
                }
                tip.add(Component.literal(part));
                rest=rest.substring(part.length()).trim();
            }
        }
    }
    private void inspectorInfoTooltip(GuiGraphics g,PokemonRow p,int mx,int my,int kind){
        List<Component> tip=new ArrayList<>();
        if(kind==1){
            tip.add(Component.literal("Nature : "+localized("nature",p.nature())));
            var e=natureEffect(p.nature());
            if(e==null)tip.add(Component.literal("Effet inconnu"));
            else if(e.up().isEmpty())tip.add(Component.literal("Neutre : aucune statistique modifiée"));
            else{
                tip.add(Component.literal("+10 % "+fullNatureStat(e.up())).withStyle(net.minecraft.ChatFormatting.GREEN));
                tip.add(Component.literal("-10 % "+fullNatureStat(e.down())).withStyle(net.minecraft.ChatFormatting.RED));
            }
            tip.add(Component.literal("Modificateur de statistiques, pas d’IV ni d’EV."));
        }else if(kind==2){
            tip.add(Component.literal(localized("ability",p.ability())+(p.hiddenTalent()?" • Talent caché":"")));
            addWrappedTip(tip,abilityDescription(p.ability()));
        }else if(kind==3){
            tip.add(Component.literal("Groupes d’œufs"));
            for(String group:p.eggGroups())tip.add(Component.literal(localized("egg_group",group)));
            if(p.eggGroups().isEmpty())tip.add(Component.literal("Non renseigné"));
        }
        if(!tip.isEmpty())g.renderComponentTooltip(font,tip,mx,my);
    }
    private String ellipsize(String value,int maxWidth){''')
# Keep the entire data section visible at minimum supported inspector height.
# Two-column IV layout in mid-height windows gives room to breeding info.
swap('boolean shortPanel=h<278;','boolean shortPanel=h<310;')
swap('int reserved=20+25+10+rows*rowGap+18+(shortPanel?28:40)+7;',
     'int reserved=20+25+10+rows*rowGap+18+(shortPanel?28:40)+7+35;')
swap('''        int left=x+7,right=x+w-7,contentW=w-14;
        g.enableScissor''','''        int left=x+7,right=x+w-7,contentW=w-14;
        int hoverInfo=0;
        g.enableScissor''')
swap('''            if(shortPanel){
                line(g,ellipsize("Nature : "+localized("nature",p.nature()),contentW),left,info,contentW,TEXT);
                abilityLine(g,"Talent : "+localized("ability",p.ability()),left,info+13,contentW,p.hiddenTalent());
            }else{
                line(g,"Nature",left,info,contentW,MUTED);
                line(g,ellipsize(localized("nature",p.nature()),contentW),left,info+10,contentW,TEXT);
                line(g,"Talent",left,info+21,contentW,MUTED);
                abilityLine(g,localized("ability",p.ability()),left,info+31,contentW,p.hiddenTalent());
            }
        }finally{g.disableScissor();}
    }''','''            int natureY=info,talentY,eggY;
            if(shortPanel){
                line(g,ellipsize("Nature : "+localized("nature",p.nature()),contentW),left,info,contentW,TEXT);
                natureModifiers(g,p.nature(),left,info+11,contentW);
                talentY=info+24;
                abilityLine(g,"Talent : "+localized("ability",p.ability()),left,talentY,contentW,p.hiddenTalent());
                eggY=talentY+14;
            }else{
                line(g,"Nature",left,info,contentW,MUTED);
                line(g,ellipsize(localized("nature",p.nature()),contentW),left,info+10,contentW,TEXT);
                natureModifiers(g,p.nature(),left,info+21,contentW);
                talentY=info+34;
                line(g,"Talent",left,talentY,contentW,MUTED);
                abilityLine(g,localized("ability",p.ability()),left,talentY+10,contentW,p.hiddenTalent());
                eggY=talentY+23;
            }
            line(g,"Groupes d’œufs",left,eggY,contentW,MUTED);
            line(g,ellipsize(eggGroupNames(p),contentW),left,eggY+10,contentW,TEXT);
            if(mx>=left&&mx<right){
                if(my>=natureY&&my<talentY)hoverInfo=1;
                else if(my>=talentY&&my<eggY)hoverInfo=2;
                else if(my>=eggY&&my<eggY+21)hoverInfo=3;
            }
        }finally{g.disableScissor();}
        if(hoverInfo!=0)inspectorInfoTooltip(g,p,mx,my,hoverInfo);
    }''')
p.write_text(s)
# Validate every supported height including the transition between layouts.
for h in range(194,1001):
    short=h<310
    rows=3 if short else 6
    rowgap=13 if short else 14
    reserved=20+25+10+rows*rowgap+18+(28 if short else 40)+7+35
    portrait=max(0,min(92,h-reserved))
    info=20+portrait+27+11+rows*rowgap+1+18
    bottom=info+(38 if short else 57)+19
    assert bottom<=h-1,(h,bottom)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc31','0.1.0-rc32'))
print('NEXUS RC32 egg groups, nature stat modifiers, localized ability descriptions and hover details')
