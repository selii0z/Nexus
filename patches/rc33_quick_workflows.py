from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Explicit sorting workflow, no automatic release or real storage movement.
# Keep the existing smart views available from the advanced menu.
# renderSmart is followed by organization fields, so replace only initSmart
# and use a guarded render path; retain original smart view as advanced mode.
swap('private boolean smartOpen=false;', 'private boolean smartOpen=false,quickSortOpen=false;\n    private String quickSortQuery="";')
swap('    private void initSmart(){','''    private void openQuickSort(){
        quickSortQuery=query;quickSortOpen=true;smartOpen=true;rebuildWidgets();
    }
    private void quickSort(int iv,boolean keepQuery){
        String species=keepQuery?quickSortQuery:"";
        selection.clear();rangeAnchor=null;
        query=species;nature=ability=group="";minimum=iv;mask=region=0;
        onlyFavorites=goalFilter=false;folderFilter=null;sex=StorageView.Sex.ALL;
        shiny=StorageView.Shiny.ALL;sort=StorageView.Sort.IV;
        smartCategory=SmartViews.Category.ALL;smartOpen=false;quickSortOpen=false;
        advanced=false;compact=false;gridMode=0;
        apply(true);rebuildWidgets();
    }
    private void initQuickSort(){
        btn("Retour stockage",12,29,Math.max(1,(width-28)/2),()->{smartOpen=false;quickSortOpen=false;rebuildWidgets();});
        btn("Tout afficher",16+(width-28)/2,29,Math.max(1,(width-28)/2),()->quickSort(0,false));
        var edit=smoothField(12,65,width-24,20,Component.literal("Espèce"));
        edit.setMaxLength(100);edit.setValue(quickSortQuery);edit.setHint(Component.literal("Espèce (facultatif) : Blizzi, Gobou..."));
        edit.setResponder(v->quickSortQuery=v);addRenderableWidget(edit);
        int w=Math.max(1,(width-28)/2);
        btn("Meilleurs IV d'abord",12,103,w,()->quickSort(0,true));
        btn("6 IV parfaits",16+w,103,w,()->quickSort(6,true));
        btn("5 IV et plus",12,127,w,()->quickSort(5,true));
        btn("4 IV et plus",16+w,127,w,()->quickSort(4,true));
        btn("Mes dossiers PvP",12,165,w,()->{smartOpen=false;quickSortOpen=false;organizing=true;rebuildWidgets();});
        btn("Boîtes automatiques",16+w,165,w,()->{quickSortOpen=false;openSmart();});
    }
    private void renderQuickSort(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,"TRI RAPIDE","");
        line(g,"1. Cherche une espèce ou laisse vide pour tout le PC.",12,54,width-24,MUTED);
        line(g,"2. Choisis les IV que tu veux afficher.",12,92,width-24,MUTED);
        line(g,"3. Sélectionne tes Pokémon et ouvre Dossiers pour les classer.",12,154,width-24,MUTED);
        line(g,"Aucune libération ni déplacement automatique.",12,196,width-24,ACCENT);
        sectionFooter(g,"Les filtres affichent les Pokémon déjà éclos et stockés.");
        super.render(g,mx,my,delta);
    }
    private void initSmart(){
        if(quickSortOpen){initQuickSort();return;}''')
swap('    private void renderSmart(GuiGraphics g,int mx,int my,float delta){','''    private void renderSmart(GuiGraphics g,int mx,int my,float delta){
        if(quickSortOpen){renderQuickSort(g,mx,my,delta);return;}''')
# Main navigation: make quick sorting the obvious entry point.
import re
s,n=re.subn(r'btn\("(?:Boîtes auto|Boîtes intelligentes)",14,74,108,this::openSmart\);','btn("Tri rapide",14,74,108,this::openQuickSort);',s)
assert n==1,n
# Narrow screen uses the existing short automatic-category tab.
for old in ['btn("Auto",12+tabW,28,tabW-2,this::openSmart);','btn("Boîtes auto",12+tabW,28,tabW-2,this::openSmart);']:
    if old in s:s=s.replace(old,'btn("Tri rapide",12+tabW,28,tabW-2,this::openQuickSort);',1);break
# Clarify existing bulk actions; folder assignment is virtual and server-validated.
s=s.replace('btn("Tout le filtre",','btn("Tout sélectionner",')
s=s.replace('btn("Non protégés",','btn("Sélect. non protégés",')
s=s.replace('btn("Classer sélection",','btn("Ajouter au dossier",')
s=s.replace('btn("Retirer classement",','btn("Retirer du dossier",')
s=s.replace('btn("Afficher dossier",','btn("Ouvrir dossier",')
# Make the genetic parent cards actionable rather than requiring users to
# return to storage. Direct picker is read-only and has its own search.
swap('private boolean genetics=false;', '''private boolean genetics=false;
    private int parentPicker=0,parentPickPage=0;
    private String parentPickQuery="";
    private List<PokemonRow> parentChoices=List.of();
    private int parentPickRows(){return Math.max(1,(height-100)/24);}
    private void refreshParentChoices(){
        String q=StorageView.normalize(parentPickQuery);
        PokemonRow a=geneticRow(geneticA);
        parentChoices=data.stream()
            .filter(p->StorageView.normalize(name(p)).contains(q)||StorageView.normalize(p.fallback()).contains(q))
            .filter(p->parentPicker!=2||a==null||Genetics.compatibility(a,p)==Genetics.Compatibility.COMPATIBLE)
            .sorted(Comparator.comparingInt(PokemonRow::perfect).reversed().thenComparing(Comparator.comparingInt(PokemonRow::total).reversed()))
            .toList();
        parentPickPage=Math.max(0,Math.min(parentPickPage,StorageView.pages(parentChoices.size(),parentPickRows())-1));
    }
    private void openParentPicker(int slot){
        parentPicker=slot;parentPickPage=0;parentPickQuery="";refreshParentChoices();rebuildWidgets();
    }
    private void closeParentPicker(){parentPicker=0;rebuildWidgets();}
    private void chooseParent(PokemonRow p){
        if(parentPicker==1){geneticA=p.id();geneticB=null;}
        else if(parentPicker==2)geneticB=p.id();
        parentPicker=0;partnerPage=0;updateGenetics();rebuildWidgets();
    }
    private void initParentPicker(){
        btn("Retour génétique",12,29,100,this::closeParentPicker);
        var edit=smoothField(116,29,Math.max(1,width-128),20,Component.literal("Espèce"));
        edit.setMaxLength(100);edit.setValue(parentPickQuery);edit.setHint(Component.literal("Chercher une espèce"));
        edit.setResponder(v->{parentPickQuery=v;parentPickPage=0;refreshParentChoices();});addRenderableWidget(edit);
        btn("<",12,height-42,28,()->parentPickPage=Math.max(0,parentPickPage-1));
        btn(">",width-40,height-42,28,()->parentPickPage=Math.min(StorageView.pages(parentChoices.size(),parentPickRows())-1,parentPickPage+1));
    }
    private void renderParentPicker(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,parentPicker==1?"CHOISIR PARENT A":"CHOISIR PARENT B","");
        line(g,parentChoices.size()+" Pokémon • "+(parentPicker==2&&geneticA!=null?"Compatibles estimés":"Meilleurs IV en premier"),12,54,width-24,ACCENT);
        int rows=parentPickRows();
        for(int i=0;i<rows&&parentPickPage*rows+i<parentChoices.size();i++){
            int y=66+i*24;
            if(y+22>height-42)break;
            PokemonRow p=parentChoices.get(parentPickPage*rows+i);
            softTile(g,12,y,width-24,22,mx>=12&&mx<width-12&&my>=y&&my<y+22?0xff30484f:0xff233238);
            if(models)portraitAt(g,p,15,y+1,1.125f);
            int x=models?38:16;
            genderIcon(g,p,x,y+7);
            line(g,name(p)+" • "+p.perfect()+"/6 IV • "+localized("nature",p.nature())+" • "+localized("ability",p.ability())+" • Boîte "+(p.box()+1)+", case "+(p.slot()+1),x+10,y+6,width-x-26,p.perfect()==6?GREEN:TEXT);
        }
        g.drawCenteredString(font,"Page "+(parentPickPage+1)+" / "+StorageView.pages(parentChoices.size(),rows),width/2,height-36,MUTED);
        sectionFooter(g,"Clique sur un Pokémon • aucun déplacement réel");
        super.render(g,mx,my,delta);
    }''')
# Fit picker rows to the same render and input region.
swap('private int parentPickRows(){return Math.max(1,(height-100)/24);}',
     'private int parentPickRows(){return Math.max(1,(height-108)/24);}')
swap('    private void initGenetics(){','''    private void initGenetics(){
        if(parentPicker!=0){initParentPicker();return;}
        if(geneticsShift()>0&&width>=440){
            int pw=(width-28)/2;
            btn("Choisir A",12+pw-84,53,80,()->openParentPicker(1));
            btn("Choisir B",16+2*pw-84,53,80,()->openParentPicker(2));
        }''')
swap('    private void renderGenetics(GuiGraphics g,int mx,int my,float delta){','''    private void renderGenetics(GuiGraphics g,int mx,int my,float delta){
        if(parentPicker!=0){renderParentPicker(g,mx,my,delta);return;}''')
swap('    @Override public boolean mouseClicked(double x,double y,int button){','''    @Override public boolean mouseClicked(double x,double y,int button){
        if(genetics&&parentPicker!=0){
            if(button==0&&x>=12&&x<width-12&&y>=66&&y<height-42){
                int row=(int)(y-66)/24,index=parentPickPage*parentPickRows()+row;
                if(row<parentPickRows()&&((int)(y-66)%24)<22&&index<parentChoices.size()){
                    chooseParent(parentChoices.get(index));return true;
                }
            }
            return super.mouseClicked(x,y,button);
        }''')
# Explicit parent selection instruction in empty cards.
s=s.replace('line(g,"Aucun Pokémon",x+54,y+20,w-60,MUTED);','line(g,"Clique sur Choisir "+tag,x+54,y+20,w-60,MUTED);')
# No inheritance percentages: Cobbreeding rules have not been verified.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc32','0.1.0-rc33'))
print('NEXUS RC33: guided quick sorting and direct parent selection; no automatic mutations')
