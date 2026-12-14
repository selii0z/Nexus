from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
swap('    public NexusScreen(){super(Component.literal("NEXUS"));}', '''    private boolean prefsLoaded=false,prefsWritable=true;
    private java.nio.file.Path prefsPath(){
        var mc=Minecraft.getInstance();
        return mc.gameDirectory.toPath().resolve("config/nexus/display").resolve(mc.player.getUUID()+".properties");
    }
    private void loadDisplayPrefs(){
        if(prefsLoaded||Minecraft.getInstance().player==null)return;
        prefsLoaded=true;
        try{
            var path=prefsPath();if(!java.nio.file.Files.exists(path))return;
            var props=new Properties();
            try(var in=java.nio.file.Files.newInputStream(path)){props.load(in);}
            int mode=Integer.parseInt(props.getProperty("mode","0"));
            int pageIndex=Integer.parseInt(props.getProperty("pageSizeIndex","0"));
            if(mode<0||mode>3||pageIndex<0||pageIndex>=SIZES.length)throw new IllegalArgumentException("Invalid display preference");
            compact=mode==3;gridMode=compact?0:mode;sizeIndex=pageIndex;
            models=Boolean.parseBoolean(props.getProperty("models","true"));
        }catch(Exception e){prefsWritable=false;notice="Préférences illisibles : affichage par défaut.";}
    }
    private void saveDisplayPrefs(){
        if(!prefsLoaded||!prefsWritable||Minecraft.getInstance().player==null)return;
        try{
            var path=prefsPath();java.nio.file.Files.createDirectories(path.getParent());
            var props=new Properties();props.setProperty("mode",""+(compact?3:gridMode));
            props.setProperty("pageSizeIndex",""+sizeIndex);props.setProperty("models",""+models);
            var temp=java.nio.file.Files.createTempFile(path.getParent(),"display-",".tmp");
            try{
                try(var out=java.nio.file.Files.newOutputStream(temp)){props.store(out,"NEXUS display settings");}
                try{java.nio.file.Files.move(temp,path,java.nio.file.StandardCopyOption.REPLACE_EXISTING,java.nio.file.StandardCopyOption.ATOMIC_MOVE);}
                catch(java.nio.file.AtomicMoveNotSupportedException e){java.nio.file.Files.move(temp,path,java.nio.file.StandardCopyOption.REPLACE_EXISTING);}
            }finally{java.nio.file.Files.deleteIfExists(temp);}
        }catch(Exception e){notice="Impossible d’enregistrer les préférences d’affichage.";}
    }
    public NexusScreen(){super(Component.literal("NEXUS"));}''')
swap('    @Override protected void init(){\n        zoneButton=null;scrollingBar=false;', '    @Override protected void init(){\n        loadDisplayPrefs();zoneButton=null;scrollingBar=false;')
swap('compact=mode==3;gridMode=compact?0:mode;viewsOpen=false;scroll=0;rebuildWidgets();','compact=mode==3;gridMode=compact?0:mode;viewsOpen=false;scroll=0;saveDisplayPrefs();rebuildWidgets();')
swap('sizeIndex=(sizeIndex+1)%SIZES.length;region=0;apply(true);rebuildWidgets();','sizeIndex=(sizeIndex+1)%SIZES.length;region=0;apply(true);saveDisplayPrefs();rebuildWidgets();')
swap('models=!models;rebuildWidgets();','models=!models;saveDisplayPrefs();rebuildWidgets();')
# Explicit fast filters in a separate screen; original advanced text inputs remain available.
swap('    private boolean viewsOpen=false;', '''    private boolean viewsOpen=false, quickFiltersOpen=false;
    private void openQuickFilters(){quickFiltersOpen=true;rebuildWidgets();}
    private void closeQuickFilters(){quickFiltersOpen=false;rebuildWidgets();}
    private void resetSearchFilters(){
        query=nature=ability=group="";onlyFavorites=false;goalFilter=false;smartCategory=SmartViews.Category.ALL;folderFilter=null;
        minimum=mask=region=0;sex=StorageView.Sex.ALL;shiny=StorageView.Shiny.ALL;sort=StorageView.Sort.POSITION;
        apply(true);rebuildWidgets();
    }
    private void initQuickFilters(){
        btn("Retour",12,29,100,this::closeQuickFilters);
        btn("Réinitialiser",width-112,29,100,this::resetSearchFilters);
        int bw=Math.max(1,(width-36)/7);
        for(int i=0;i<7;i++){final int value=i;btn((minimum==i?"✓ ":"")+i+" IV",12+i*(bw+2),68,bw,()->{minimum=value;apply(true);rebuildWidgets();});}
        int sw=Math.max(1,(width-34)/6);
        for(int i=0;i<6;i++){final int index=i;btn(((mask&(1<<i))!=0?"✓ ":"")+LABELS[i],12+i*(sw+2),106,sw,()->{mask^=1<<index;apply(true);rebuildWidgets();});}
        int cw=Math.max(1,(width-28)/3);
        String[] sl={"Tous","Shiny","Non shiny"};
        var vals=new StorageView.Shiny[]{StorageView.Shiny.ALL,StorageView.Shiny.ONLY,StorageView.Shiny.EXCLUDE};
        for(int i=0;i<3;i++){final int k=i;btn((shiny==vals[k]?"✓ ":"")+sl[k],12+i*(cw+2),144,cw,()->{shiny=vals[k];apply(true);rebuildWidgets();});}
        int fw=Math.max(1,(width-30)/4);
        var sexes=StorageView.Sex.values();String[] names={"Tous","Mâle","Femelle","Asexué"};
        for(int i=0;i<4;i++){final int k=i;btn((sex==sexes[k]?"✓ ":"")+names[k],12+i*(fw+2),182,fw,()->{sex=sexes[k];apply(true);rebuildWidgets();});}
        if(height>=280){
            field("Nature",nature,12,220,cw,v->nature=v);
            field("Talent",ability,14+cw,220,cw,v->ability=v);
            field("Groupe œuf",group,16+cw*2,220,cw,v->group=v);
        }
    }
    private void renderQuickFilters(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,"FILTRES RAPIDES","");
        line(g,"IV PARFAITS MINIMUM",12,56,width-24,ACCENT);
        line(g,"STATISTIQUES OBLIGATOIRES À 31",12,94,width-24,ACCENT);
        line(g,"CHROMATIQUE",12,132,width-24,ACCENT);
        line(g,"SEXE",12,170,width-24,ACCENT);
        if(height>=280)line(g,"NATURE / TALENT / GROUPE D’ŒUFS",12,208,width-24,ACCENT);
        sectionFooter(g,shown.size()+" résultat(s) • les filtres se cumulent");
        super.render(g,mx,my,delta);
    }''')
# The IV threshold button opens the chooser, instead of requiring six successive clicks.
swap('()->{minimum=(minimum+1)%7;apply(true);rebuildWidgets();});','this::openQuickFilters);')
swap('        if(viewsOpen){initViews();return;}','        if(quickFiltersOpen){initQuickFilters();return;}\n        if(viewsOpen){initViews();return;}')
swap('        if(viewsOpen){renderViews(g,mx,my,delta);return;}','        if(quickFiltersOpen){renderQuickFilters(g,mx,my,delta);return;}\n        if(viewsOpen){renderViews(g,mx,my,delta);return;}')
swap('if(viewsOpen||smartOpen||teamOpen||detailsOpen)return super.mouseClicked','if(quickFiltersOpen||viewsOpen||smartOpen||teamOpen||detailsOpen)return super.mouseClicked')
swap('if(viewsOpen||smartOpen||teamOpen)return super.mouseScrolled','if(quickFiltersOpen||viewsOpen||smartOpen||teamOpen)return super.mouseScrolled')
swap('&&!viewsOpen&&height>top+46','&&!viewsOpen&&!quickFiltersOpen&&height>top+46')
# Resolve the exact enum name from the actual source, rather than assuming it.
core=(root/'src/main/java/fr/nexus/core/StorageView.java').read_text()
import re
m=re.search(r'enum Shiny\s*\{([^}]+)\}',core)
assert m
vals=[x.strip() for x in m.group(1).split(',')]
other=[x for x in vals if x not in ('ALL','ONLY')]
assert len(other)==1 and re.fullmatch(r'[A-Z_]+',other[0]), vals
s=s.replace('StorageView.Shiny.EXCLUDE', 'StorageView.Shiny.'+other[0])
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-dev19','0.1.0-dev20'))
print('NEXUS DEV20 display preferences and direct filter selection applied')
