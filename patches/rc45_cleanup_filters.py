from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Exact IV counts, not a minimum: choosing 2 never includes 3/4/5 IV.
# These filters narrow the preview only; existing protected release checks and
# the immutable list of explicitly reviewed UUIDs stay unchanged.
(root/'src/main/java/fr/nexus/core/CleanupFilter.java').write_text('''package fr.nexus.core;

import java.util.Locale;

public final class CleanupFilter {
    private CleanupFilter(){}
    public static final int ALL_IV=63,LOW_IV=15;
    public static boolean ivMatches(int mask,int perfect){
        return perfect>=0&&perfect<=5&&(mask&(1<<perfect))!=0;
    }
    public static boolean sexMatches(int sex,String gender){
        String g=gender==null?"":gender.toUpperCase(Locale.ROOT);
        return switch(sex){
            case 0->true;
            case 1->g.equals("MALE");
            case 2->g.equals("FEMALE");
            case 3->g.equals("GENDERLESS")||g.equals("NONE")||g.equals("SEXLESS");
            default->false;
        };
    }
    public static boolean exact(String query,String... values){
        String q=StorageView.normalize(query).trim();
        if(q.isEmpty())return true;
        for(String v:values)if(v!=null&&StorageView.normalize(v).trim().equals(q))return true;
        return false;
    }
}
''')
p=root/'tests/AcquisitionLogTest.java'
s=p.read_text()
swap('        System.out.println("AcquisitionLogTest passed");','''        assert CleanupFilter.ivMatches(1<<2,2);
        assert !CleanupFilter.ivMatches(1<<2,1)&&!CleanupFilter.ivMatches(1<<2,3);
        assert !CleanupFilter.ivMatches(1<<2,4)&&!CleanupFilter.ivMatches(1<<2,5);
        for(int i=0;i<6;i++)assert CleanupFilter.ivMatches(CleanupFilter.LOW_IV,i)==(i<=3);
        assert !CleanupFilter.ivMatches(CleanupFilter.ALL_IV,6);
        assert CleanupFilter.sexMatches(1,"MALE")&&!CleanupFilter.sexMatches(1,"FEMALE");
        assert CleanupFilter.sexMatches(2,"FEMALE")&&!CleanupFilter.sexMatches(2,"MALE");
        assert CleanupFilter.sexMatches(3,"GENDERLESS")&&!CleanupFilter.sexMatches(3,"MALE");
        assert CleanupFilter.exact("tarsal","Tarsal","ralts");
        assert !CleanupFilter.exact("tarsal","Kirlia","kirlia");
        assert CleanupFilter.exact(" Timide ","timid","Timide");
        assert CleanupFilter.exact("","anything");
        System.out.println("AcquisitionLogTest passed");''')
p.write_text(s)

p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
swap('private String cleanupQuery="";','''private String cleanupQuery="",cleanupNature="",cleanupAbility="";
    private int cleanupIVMask=fr.nexus.core.CleanupFilter.ALL_IV,cleanupSex=0;
    private static final String[] CLEANUP_SEX={"Tous","Mâles","Femelles","Asexués"};
    private String cleanupIVLabel(){
        if(cleanupIVMask==fr.nexus.core.CleanupFilter.ALL_IV)return "0 à 5 IV";
        if(cleanupIVMask==fr.nexus.core.CleanupFilter.LOW_IV)return "0 à 3 IV";
        return Integer.numberOfTrailingZeros(cleanupIVMask)+" IV exacts";
    }
    private void resetCleanupCriteria(){
        cleanupQuery=cleanupNature=cleanupAbility="";
        cleanupIVMask=fr.nexus.core.CleanupFilter.ALL_IV;cleanupSex=0;
        resetCleanupFilter();
    }
    private void chooseCleanupIV(int mask){
        cleanupIVMask=mask;resetCleanupFilter();rebuildWidgets();
    }
    private String cleanupFilterSummary(){
        return (cleanupQuery.isBlank()?"Toutes espèces":cleanupQuery)+" • "+cleanupIVLabel()+" • "+CLEANUP_SEX[cleanupSex]
            +(cleanupNature.isBlank()?"":" • Nature "+cleanupNature)
            +(cleanupAbility.isBlank()?"":" • Talent "+cleanupAbility);
    }''')
swap('cleanupOpen=true;quickSortOpen=false;smartOpen=true;cleanupPage=0;cleanupQuery="";cleanupReview=false;cleanupSelection.clear();',
     'cleanupOpen=true;quickSortOpen=false;smartOpen=true;resetCleanupCriteria();')
swap('private static final int CLEANUP_TOP=164,CLEANUP_STEP=28;','private static final int CLEANUP_TOP=216,CLEANUP_STEP=28;')
swap('private int cleanupRows(){return Math.max(1,(height-208)/CLEANUP_STEP);}',
     'private int cleanupRows(){return Math.max(1,(height-CLEANUP_TOP-44)/CLEANUP_STEP);}')
swap('''        String q=StorageView.normalize(cleanupQuery);
        cleanupCandidates=data.stream()''','''        cleanupCandidates=data.stream()''')
swap('''            .filter(p->p.perfect()<protectionThreshold)
            .filter(p->StorageView.normalize(name(p)).contains(q)||StorageView.normalize(p.fallback()).contains(q))''',
     '''            .filter(p->p.perfect()<protectionThreshold)
            .filter(p->fr.nexus.core.CleanupFilter.ivMatches(cleanupIVMask,p.perfect()))
            .filter(p->fr.nexus.core.CleanupFilter.sexMatches(cleanupSex,p.gender()))
            .filter(p->fr.nexus.core.CleanupFilter.exact(cleanupQuery,name(p),p.fallback(),p.speciesId(),p.speciesId().substring(p.speciesId().lastIndexOf(':')+1)))
            .filter(p->fr.nexus.core.CleanupFilter.exact(cleanupNature,p.nature(),localized("nature",p.nature())))
            .filter(p->fr.nexus.core.CleanupFilter.exact(cleanupAbility,p.ability(),localized("ability",p.ability())))''')
swap('edit.setHint(Component.literal("Espèce (facultatif)"));','edit.setHint(Component.literal("Espèce exacte : Tarsal, Malosse…"));')
swap('''        int third=Math.max(1,(width-32)/3);
        btn("Sélectionner un lot",12,107,third,()->{''','''        // Visible, single-click exact IV filter, plus a breeding-preservation preset.
        int iw=Math.max(1,(width-38)/8);
        int[] masks={63,1,2,4,8,16,32,15};
        String[] ivLabels={"Tous IV","0 IV","1 IV","2 IV","3 IV","4 IV","5 IV","0–3 IV"};
        for(int i=0;i<8;i++){
            final int m=masks[i];
            var ivBtn=btn((cleanupIVMask==m?"✓ ":"")+ivLabels[i],12+i*(iw+2),107,iw,()->chooseCleanupIV(m));
            ivBtn.setTooltip(net.minecraft.client.gui.components.Tooltip.create(Component.literal(
                i==7?"Relâcher les candidats de 0 à 3 IV : conserve les 4/5 IV.":i==0?"Tous les IV non protégés.":"Exactement "+(i-1)+" IV parfaits.")));
        }
        int fw=Math.max(1,(width-30)/4);
        btn("Sexe : "+CLEANUP_SEX[cleanupSex],12,133,fw,()->{cleanupSex=(cleanupSex+1)%4;resetCleanupFilter();rebuildWidgets();});
        var n=smoothField(14+fw,133,fw,20,Component.literal("Nature"));
        n.setMaxLength(80);n.setValue(cleanupNature);n.setHint(Component.literal("Nature exacte"));
        n.setResponder(v->{if(!cleanupNature.equals(v)){cleanupNature=v;resetCleanupFilter();}});addRenderableWidget(n);
        var t=smoothField(16+2*fw,133,fw,20,Component.literal("Talent"));
        t.setMaxLength(80);t.setValue(cleanupAbility);t.setHint(Component.literal("Talent exact"));
        t.setResponder(v->{if(!cleanupAbility.equals(v)){cleanupAbility=v;resetCleanupFilter();}});addRenderableWidget(t);
        btn("Réinitialiser filtres",18+3*fw,133,fw,()->{resetCleanupCriteria();rebuildWidgets();});
        int third=Math.max(1,(width-32)/3);
        btn("Sélectionner un lot",12,159,third,()->{''')
swap('btn("Tout décocher",16+third,107,third,','btn("Tout décocher",16+third,159,third,')
swap('btn("Vérifier / tous",20+2*third,107,third,','btn("Vérifier / tous",20+2*third,159,third,')
swap('''+(cleanupQuery.isBlank()?"toutes espèces":cleanupQuery)+". Favoris, shiny, 6 IV, dossiers, objets, dates inconnues et Pokémon spéciaux protégés.''',
     '''+cleanupFilterSummary()+". Favoris, shiny, 6 IV, dossiers, objets, dates inconnues et Pokémon spéciaux protégés.''')
swap('''+"TOUS LES CANDIDATS"),12,133,width-24,ACCENT);'''.replace('+"TOUS','+"TOUS'), '''+"TOUS LES CANDIDATS"),12,185,width-24,ACCENT);''') if False else None
swap('''"TOUS LES CANDIDATS"),12,133,width-24,ACCENT);''','''"TOUS LES CANDIDATS"),12,185,width-24,ACCENT);''')
swap('''line(g,"Favoris, shiny, "+protectionThreshold+"+ IV, dossiers, objets, actifs et dates inconnues protégés.",12,146,width-24,MUTED);''',
     '''line(g,cleanupFilterSummary()+" • Protections actives : favoris, shiny, "+protectionThreshold+"+ IV, dossiers, objets, actifs, dates inconnues.",12,198,width-24,MUTED);''')
swap('"Aucun candidat : les anciens Pokémon sans date restent protégés."','"Aucun candidat pour ces filtres. Les Pokémon protégés restent exclus."')
# Avoid changing cleanup filters with a stale pending release: its request is
# already immutable, and new actions wait for a result in the current screen.
swap('''    private void confirmCleanup(){
        if(loading)''','''    private void confirmCleanup(){
        if(pendingReleaseToken!=null){notice="Une libération est déjà en cours.";return;}
        if(loading)''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc44','0.1.0-rc45'))
print('NEXUS RC45: exact IV, species, sex, nature and ability cleanup filters; existing release and protection checks unchanged')
