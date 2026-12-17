from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

p=root/'src/main/java/fr/nexus/core/CleanupFilter.java'
s=p.read_text()
swap('    public static final int ALL_IV=63,LOW_IV=15;', '''    public static final int ALL_IV=63,LOW_IV=15;
    public static final java.util.List<String> NATURES=java.util.List.of(
        "adamant","bashful","bold","brave","calm","careful","docile","gentle","hardy",
        "hasty","impish","jolly","lax","lonely","mild","modest","naive","naughty",
        "quiet","quirky","rash","relaxed","sassy","serious","timid");
    public static final int ALL_NATURES=(1<<25)-1;
    public static int toggle(int current,int bit,int all){
        if(Integer.bitCount(bit)!=1||(bit&all)!=bit)throw new IllegalArgumentException("Invalid filter choice");
        // First individual click from an unrestricted filter starts a selection.
        return current==all?bit:current^bit;
    }
    public static boolean natureMatches(int mask,String raw){
        if(mask==ALL_NATURES)return true;
        String key=raw==null?"":raw.toLowerCase(Locale.ROOT);
        key=key.substring(key.lastIndexOf(':')+1);
        int i=NATURES.indexOf(key);
        return i>=0&&(mask&(1<<i))!=0;
    }''')
p.write_text(s)
p=root/'tests/AcquisitionLogTest.java'
s=p.read_text()
swap('        System.out.println("AcquisitionLogTest passed");','''        int iv=CleanupFilter.toggle(CleanupFilter.ALL_IV,1,CleanupFilter.ALL_IV);
        iv=CleanupFilter.toggle(iv,2,CleanupFilter.ALL_IV);
        assert iv==3&&CleanupFilter.ivMatches(iv,0)&&CleanupFilter.ivMatches(iv,1)&&!CleanupFilter.ivMatches(iv,2);
        iv=CleanupFilter.toggle(iv,1,CleanupFilter.ALL_IV);
        iv=CleanupFilter.toggle(iv,2,CleanupFilter.ALL_IV);
        assert iv==0&&!CleanupFilter.ivMatches(iv,0);
        int timid=1<<CleanupFilter.NATURES.indexOf("timid"),modest=1<<CleanupFilter.NATURES.indexOf("modest");
        int nature=CleanupFilter.toggle(CleanupFilter.ALL_NATURES,timid,CleanupFilter.ALL_NATURES);
        nature=CleanupFilter.toggle(nature,modest,CleanupFilter.ALL_NATURES);
        assert CleanupFilter.natureMatches(nature,"timid")&&CleanupFilter.natureMatches(nature,"cobblemon:modest");
        assert !CleanupFilter.natureMatches(nature,"adamant")&&!CleanupFilter.natureMatches(0,"timid");
        assert CleanupFilter.natureMatches(CleanupFilter.ALL_NATURES,"unknown");
        assert CleanupFilter.NATURES.size()==25&&new HashSet<>(CleanupFilter.NATURES).size()==25;
        System.out.println("AcquisitionLogTest passed");''')
p.write_text(s)

p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
swap('private String cleanupQuery="",cleanupNature="",cleanupAbility="";','''private String cleanupQuery="",cleanupAbility="";
    private int cleanupNatureMask=fr.nexus.core.CleanupFilter.ALL_NATURES,cleanupNaturePage=0;
    private boolean cleanupNatureOpen=false;''')
swap('''        return Integer.numberOfTrailingZeros(cleanupIVMask)+" IV exacts";''','''        if(cleanupIVMask==0)return "Aucun IV sélectionné";
        var labels=new ArrayList<String>();
        for(int i=0;i<6;i++)if((cleanupIVMask&(1<<i))!=0)labels.add(Integer.toString(i));
        return String.join(", ",labels)+" IV exacts";''')
swap('cleanupQuery=cleanupNature=cleanupAbility="";','''cleanupQuery=cleanupAbility="";
        cleanupNatureMask=fr.nexus.core.CleanupFilter.ALL_NATURES;cleanupNatureOpen=false;cleanupNaturePage=0;''')
swap('''    private void chooseCleanupIV(int mask){
        cleanupIVMask=mask;resetCleanupFilter();rebuildWidgets();
    }''','''    private void chooseCleanupIV(int mask){
        cleanupIVMask=mask;resetCleanupFilter();rebuildWidgets();
    }
    private void toggleCleanupIV(int bit){
        chooseCleanupIV(fr.nexus.core.CleanupFilter.toggle(cleanupIVMask,bit,fr.nexus.core.CleanupFilter.ALL_IV));
    }
    private String cleanupNatureLabel(){
        return cleanupNatureMask==fr.nexus.core.CleanupFilter.ALL_NATURES?"Toutes les natures":
            cleanupNatureMask==0?"Aucune nature":Integer.bitCount(cleanupNatureMask)+" nature(s)";
    }
    private int natureCols(){return width>=650?5:width>=380?3:2;}
    private int natureRows(){return Math.max(1,(height-125)/24);}
    private int naturePages(){return Math.max(1,(25+natureRows()*natureCols()-1)/(natureRows()*natureCols()));}
    private void openCleanupNatures(){
        cleanupNatureOpen=true;cleanupNaturePage=0;rebuildWidgets();
    }
    private void closeCleanupNatures(){cleanupNatureOpen=false;rebuildWidgets();}
    private void setCleanupNatures(int mask){
        cleanupNatureMask=mask;resetCleanupFilter();rebuildWidgets();
    }
    private void initCleanupNatures(){
        int half=Math.max(1,(width-28)/2);
        btn("Retour au nettoyage",12,29,width-24,this::closeCleanupNatures);
        btn("Toutes les natures",12,55,half,()->setCleanupNatures(fr.nexus.core.CleanupFilter.ALL_NATURES));
        btn("Tout décocher",16+half,55,half,()->setCleanupNatures(0));
        int cols=natureCols(),pageSize=natureRows()*cols,w=Math.max(1,(width-24-(cols-1)*3)/cols);
        cleanupNaturePage=Math.max(0,Math.min(cleanupNaturePage,naturePages()-1));
        var all=fr.nexus.core.CleanupFilter.NATURES;
        var order=new ArrayList<String>(all);
        order.sort(Comparator.comparing(n->localized("nature",n),java.text.Collator.getInstance(Locale.FRENCH)));
        for(int i=0;i<pageSize&&cleanupNaturePage*pageSize+i<order.size();i++){
            String key=order.get(cleanupNaturePage*pageSize+i);final int bit=1<<all.indexOf(key);
            boolean on=cleanupNatureMask!=fr.nexus.core.CleanupFilter.ALL_NATURES&&(cleanupNatureMask&bit)!=0;
            btn((on?"✓ ":"")+localized("nature",key),12+(i%cols)*(w+3),82+(i/cols)*24,w,
                ()->setCleanupNatures(fr.nexus.core.CleanupFilter.toggle(cleanupNatureMask,bit,fr.nexus.core.CleanupFilter.ALL_NATURES)));
        }
        btn("Préc.",12,height-42,48,()->{cleanupNaturePage=Math.max(0,cleanupNaturePage-1);rebuildWidgets();});
        btn("Suiv.",64,height-42,48,()->{cleanupNaturePage=Math.min(naturePages()-1,cleanupNaturePage+1);rebuildWidgets();});
        btn("Appliquer",Math.max(120,width/2),height-42,Math.max(1,width-Math.max(120,width/2)-12),this::closeCleanupNatures);
    }
    private void renderCleanupNatures(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,"NATURES À RELÂCHER","");
        line(g,cleanupNatureLabel()+" • Page "+(cleanupNaturePage+1)+"/"+naturePages(),118,height-35,Math.max(1,width/2-122),ACCENT);
        sectionFooter(g,"Coche les natures à relâcher. Toutes = sans filtre ; aucune = aucun candidat.");
        super.render(g,mx,my,delta);
    }''')
swap('+(cleanupNature.isBlank()?"":" • Nature "+cleanupNature)', '+(cleanupNatureMask==fr.nexus.core.CleanupFilter.ALL_NATURES?"":" • "+cleanupNatureLabel())')
swap('''            .filter(p->fr.nexus.core.CleanupFilter.exact(cleanupNature,p.nature(),localized("nature",p.nature())))''',
     '''            .filter(p->fr.nexus.core.CleanupFilter.natureMatches(cleanupNatureMask,p.nature()))''')
swap('''    private void initCleanup(){
        refreshCleanup();''','''    private void initCleanup(){
        if(cleanupNatureOpen){initCleanupNatures();return;}
        refreshCleanup();''')
swap('''            var ivBtn=btn((cleanupIVMask==m?"✓ ":"")+ivLabels[i],12+i*(iw+2),107,iw,()->chooseCleanupIV(m));''',
     '''            final boolean preset=i==0||i==7;
            boolean selected=preset?cleanupIVMask==m:cleanupIVMask!=fr.nexus.core.CleanupFilter.ALL_IV&&(cleanupIVMask&m)!=0;
            var ivBtn=btn((selected?"✓ ":"")+ivLabels[i],12+i*(iw+2),107,iw,()->{
                if(preset)chooseCleanupIV(m);else toggleCleanupIV(m);
            });''')
swap('''        var n=smoothField(14+fw,133,fw,20,Component.literal("Nature"));
        n.setMaxLength(80);n.setValue(cleanupNature);n.setHint(Component.literal("Nature exacte"));
        n.setResponder(v->{if(!cleanupNature.equals(v)){cleanupNature=v;resetCleanupFilter();}});addRenderableWidget(n);''',
     '''        btn("Nature : "+cleanupNatureLabel(),14+fw,133,fw,this::openCleanupNatures);''')
swap('''    private void renderCleanup(GuiGraphics g,int mx,int my,float delta){
        refreshCleanup();''','''    private void renderCleanup(GuiGraphics g,int mx,int my,float delta){
        if(cleanupNatureOpen){renderCleanupNatures(g,mx,my,delta);return;}
        refreshCleanup();''')
swap('''        if(smartOpen&&cleanupOpen){
            if(button==0''','''        if(smartOpen&&cleanupOpen){
            if(cleanupNatureOpen)return super.mouseClicked(x,y,button);
            if(button==0''')
# Keep the entire chosen filter in the confirmation rather than count alone.
swap('''    private String cleanupFilterSummary(){''','''    private String cleanupNatureSummary(){
        if(cleanupNatureMask==fr.nexus.core.CleanupFilter.ALL_NATURES)return "Toutes les natures";
        if(cleanupNatureMask==0)return "Aucune nature";
        var names=new ArrayList<String>();
        var all=fr.nexus.core.CleanupFilter.NATURES;
        for(int i=0;i<all.size();i++)if((cleanupNatureMask&(1<<i))!=0)names.add(localized("nature",all.get(i)));
        return String.join(", ",names);
    }
    private String cleanupFilterSummary(){''')
swap('''+(cleanupNatureMask==fr.nexus.core.CleanupFilter.ALL_NATURES?"":" • "+cleanupNatureLabel())''',
     '''+(cleanupNatureMask==fr.nexus.core.CleanupFilter.ALL_NATURES?"":" • Natures : "+cleanupNatureSummary())''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc45','0.1.0-rc46'))
print('NEXUS RC46: multi-select exact IV and 25 localized nature choices; empty selections match nothing; reviewed UUID release unchanged')
