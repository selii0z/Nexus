from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Accept any whole-hour duration from 1 to 168, including on the server.
p=root/'src/main/java/fr/nexus/core/AcquisitionLog.java'
s=p.read_text()
swap('Set.of(1,24,48,168).contains(hours)','hours>=1&&hours<=168')
p.write_text(s)
p=root/'src/main/java/fr/nexus/Nexus.java'
s=p.read_text()
swap('if(!Set.of(0,1,24,48,168).contains(hours))','if(hours<0||hours>168)')
# Same protocol fields, wider validated duration. New version avoids mixing clients.
swap('e.registrar("17")','e.registrar("18")')
p.write_text(s)
# Explicit selection: refreshing eligibility may only remove IDs, never
# silently add a replacement. Selecting a lot always requires user action.
(root/'src/main/java/fr/nexus/core/CleanupSelection.java').write_text('''package fr.nexus.core;
import java.util.*;

public final class CleanupSelection {
    private final Set<UUID> ids=new LinkedHashSet<>();
    public int size(){return ids.size();}
    public boolean contains(UUID id){return ids.contains(id);}
    public void clear(){ids.clear();}
    public boolean toggle(UUID id,int limit){
        if(ids.remove(id))return true;
        if(ids.size()>=limit)return false;
        ids.add(id);return true;
    }
    public void selectLot(List<PokemonRow> eligible,int limit){
        ids.clear();
        eligible.stream().limit(limit).map(PokemonRow::id).forEach(ids::add);
    }
    public int reconcile(List<PokemonRow> eligible){
        int before=ids.size();
        var live=new HashSet<UUID>();
        for(var p:eligible)live.add(p.id());
        ids.retainAll(live);return before-ids.size();
    }
    public List<PokemonRow> selected(List<PokemonRow> eligible){
        return eligible.stream().filter(p->ids.contains(p.id())).toList();
    }
}
''')
p=root/'tests/AcquisitionLogTest.java'
s=p.read_text()
swap('        assert AcquisitionLog.recent(d,now,1,true);','''        assert AcquisitionLog.recent(d,now,1,true);
        assert AcquisitionLog.recent(d,now,17,true);
        assert AcquisitionLog.recent(d,now,168,true);
        assert !AcquisitionLog.recent(d,now,169,true);
        assert !AcquisitionLog.recent(d,now,0,true);''')
swap('        assert !AcquisitionLog.eligible(protectedRow,now,24,true);','''        assert !AcquisitionLog.eligible(protectedRow,now,24,true);
        var other=new PokemonRow(UUID.randomUUID(),0,1,"","Malosse",1,"MALE",false,List.of(31,31,31,31,20,20),"","",List.of(),false,"",List.of(),"",false,"",now,true,true);
        var sel=new CleanupSelection();
        sel.selectLot(List.of(p,other),1);
        assert sel.size()==1&&sel.contains(p.id());
        assert !sel.toggle(other.id(),1);
        assert sel.toggle(p.id(),1)&&sel.size()==0;
        assert sel.toggle(other.id(),1);
        assert sel.selected(List.of(p,other)).equals(List.of(other));
        assert sel.reconcile(List.of(p))==1&&sel.size()==0;
        // A newly eligible Pokemon must not replace a vanished selection.
        assert sel.selected(List.of(p)).isEmpty();
        sel.selectLot(List.of(p,other),480);
        assert sel.toggle(other.id(),480)&&sel.selected(List.of(p,other)).equals(List.of(p));''')
p.write_text(s)

p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
swap('private boolean cleanupOpen=false,cleanupHatches=true;',
     '''private boolean cleanupOpen=false,cleanupHatches=true,cleanupReview=false;
    private final fr.nexus.core.CleanupSelection cleanupSelection=new fr.nexus.core.CleanupSelection();''')
swap('cleanupOpen=true;quickSortOpen=false;smartOpen=true;cleanupPage=0;cleanupQuery="";',
     'cleanupOpen=true;quickSortOpen=false;smartOpen=true;cleanupPage=0;cleanupQuery="";cleanupReview=false;cleanupSelection.clear();')
swap('cleanupOpen=false;smartOpen=false;cleanupSource=null;rebuildWidgets();',
     'cleanupOpen=false;smartOpen=false;cleanupSource=null;cleanupReview=false;cleanupSelection.clear();rebuildWidgets();')
swap('private int cleanupRows(){return Math.max(1,(height-192)/22);}',
     '''private static final int CLEANUP_TOP=164,CLEANUP_STEP=28;
    private int cleanupRows(){return Math.max(1,(height-208)/CLEANUP_STEP);}
    private List<PokemonRow> cleanupVisible(){
        return cleanupReview?cleanupSelection.selected(cleanupCandidates):cleanupCandidates;
    }
    private int cleanupPages(){
        return Math.max(1,(cleanupVisible().size()+cleanupRows()-1)/cleanupRows());
    }
    private void resetCleanupFilter(){
        cleanupSelection.clear();cleanupReview=false;invalidateCleanup();
    }
    private void updateCleanupHours(int hours){
        if(hours==cleanupHours)return;
        cleanupHours=hours;resetCleanupFilter();
    }
    private final class CleanupHoursSlider extends net.minecraft.client.gui.components.AbstractSliderButton{
        CleanupHoursSlider(int x,int y,int w,int h){
            super(x,y,w,h,Component.literal("Dernières "+cleanupHours+" h"),(cleanupHours-1)/167.0);
            setTooltip(net.minecraft.client.gui.components.Tooltip.create(Component.literal(
                "Glisser : 1 à 168 heures • flèches : ±1 h • Maj + flèches : ±24 h")));
        }
        @Override protected void updateMessage(){
            setMessage(Component.literal("Dernières "+cleanupHours+(cleanupHours==1?" heure":" heures")));
        }
        @Override protected void applyValue(){
            updateCleanupHours(Math.max(1,Math.min(168,1+(int)Math.round(value*167))));
            updateMessage();
        }
        @Override public boolean keyPressed(int key,int scanCode,int modifiers){
            if(isFocused()&&active&&(key==org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT||key==org.lwjgl.glfw.GLFW.GLFW_KEY_RIGHT)){
                int delta=(key==org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT?-1:1)*(Screen.hasShiftDown()?24:1);
                updateCleanupHours(Math.max(1,Math.min(168,cleanupHours+delta)));
                value=(cleanupHours-1)/167.0;updateMessage();return true;
            }
            return super.keyPressed(key,scanCode,modifiers);
        }
        @Override public void renderWidget(GuiGraphics g,int mx,int my,float delta){
            int x=getX(),y=getY(),w=getWidth(),h=getHeight(),track=Math.max(1,w-12);
            softTile(g,x,y,w,h,isHoveredOrFocused()?0xff30484f:0xff233238);
            g.drawCenteredString(NexusScreen.this.font,"Dernières "+cleanupHours+(cleanupHours==1?" heure":" heures"),x+w/2,y+2,TEXT);
            g.fill(x+6,y+h-5,x+6+track,y+h-3,0xff496168);
            int k=(int)Math.round(Math.max(0,track-2)*value);
            g.fill(x+6,y+h-5,x+7+k,y+h-3,ACCENT);
            g.fill(x+4+k,y+h-7,x+8+k,y+h-1,ACCENT);
        }
    }''')
swap('''        cleanupSource=data;cleanupCacheTime=now;
        cleanupPage=Math.min(cleanupPage,Math.max(0,(cleanupCandidates.size()-1)/cleanupRows()));''',
     '''        cleanupSource=data;cleanupCacheTime=now;
        int removed=cleanupSelection.reconcile(cleanupCandidates);
        if(removed>0)notice=removed+" Pokémon devenus inéligibles, retirés de la sélection.";
        cleanupPage=Math.min(cleanupPage,cleanupPages()-1);''')
swap('''        int w=Math.max(1,(width-30)/4);
        int[] periods={1,24,48,168};String[] names={"1 heure","24 heures","48 heures","7 jours"};
        for(int i=0;i<4;i++){final int h=periods[i];btn((cleanupHours==h?"✓ ":"")+names[i],12+i*(w+2),55,w,()->{cleanupHours=h;invalidateCleanup();rebuildWidgets();});}''',
     '''        addRenderableWidget(new CleanupHoursSlider(12,55,width-24,20));''')
swap('edit.setResponder(v->{cleanupQuery=v;invalidateCleanup();});addRenderableWidget(edit);',
     'edit.setResponder(v->{if(!cleanupQuery.equals(v)){cleanupQuery=v;resetCleanupFilter();}});addRenderableWidget(edit);')
swap('cleanupHatches=!cleanupHatches;invalidateCleanup();rebuildWidgets();',
     'cleanupHatches=!cleanupHatches;resetCleanupFilter();rebuildWidgets();')
swap('''        btn("<",12,height-42,28,()->cleanupPage=Math.max(0,cleanupPage-1));
        btn(">",46,height-42,28,()->{refreshCleanup();cleanupPage=Math.min(Math.max(0,(cleanupCandidates.size()-1)/cleanupRows()),cleanupPage+1);});
        btn("Relâcher le lot (max. 480)",Math.max(80,width/2),height-42,Math.max(1,width-Math.max(80,width/2)-12),this::confirmCleanup);''',
     '''        int third=Math.max(1,(width-32)/3);
        btn("Sélectionner un lot",12,107,third,()->{
            refreshCleanup();cleanupSelection.selectLot(cleanupCandidates,ReleasePlan.MAX_BATCH);cleanupReview=false;cleanupPage=0;
        });
        btn("Tout décocher",16+third,107,third,()->{cleanupSelection.clear();cleanupReview=false;cleanupPage=0;});
        btn("Vérifier / tous",20+2*third,107,third,()->{
            if(!cleanupReview&&cleanupSelection.size()==0){notice="Sélectionne d’abord les Pokémon à vérifier.";return;}
            cleanupReview=!cleanupReview;cleanupPage=0;
        });
        btn("<",12,height-42,28,()->cleanupPage=Math.max(0,cleanupPage-1));
        btn(">",46,height-42,28,()->{refreshCleanup();cleanupPage=Math.min(cleanupPages()-1,cleanupPage+1);});
        btn("Relâcher la sélection…",Math.max(80,width/2),height-42,Math.max(1,width-Math.max(80,width/2)-12),this::confirmCleanup);''')
swap('''        cleanupSource=null;refreshCleanup();
        var batch=cleanupCandidates.stream().limit(ReleasePlan.MAX_BATCH).map(this::entry).toList();
        if(batch.isEmpty()){notice="Aucun Pokémon éligible.";return;}''',
     '''        int before=cleanupSelection.size();
        cleanupSource=null;refreshCleanup();
        if(cleanupSelection.size()!=before){notice="Sélection modifiée : vérifie-la de nouveau.";return;}
        if(!cleanupReview){notice="Clique sur Vérifier / tous pour contrôler la sélection avant de relâcher.";return;}
        var batch=cleanupSelection.selected(cleanupCandidates).stream().map(this::entry).toList();
        if(batch.isEmpty()){notice="Aucun Pokémon sélectionné.";return;}
        if(batch.size()>ReleasePlan.MAX_BATCH){notice="Sélection trop grande.";return;}''')
swap('if(ok&&confirmationFresh(opened)){PacketDistributor.sendToServer(req);notice="Demande de nettoyage envoyée.";cleanupSource=null;}',
     'if(ok&&confirmationFresh(opened)){PacketDistributor.sendToServer(req);notice="Demande de nettoyage envoyée.";cleanupSource=null;cleanupSelection.clear();cleanupReview=false;cleanupPage=0;}')
swap('"Les "+batch.size()+" premiers de la liste, toutes pages confondues. "',
     '"Uniquement les "+batch.size()+" Pokémon cochés dans ta sélection vérifiée. "')
a=s.index('    private void renderCleanup(GuiGraphics')
b=s.index('    private void initSmart(){',a)
s=s[:a]+'''    private void renderCleanup(GuiGraphics g,int mx,int my,float delta){
        refreshCleanup();
        sectionHeader(g,"NETTOYAGE DU PC","");
        var visible=cleanupVisible();
        int count=cleanupCandidates.size(),selected=cleanupSelection.size();
        line(g,count+" éligibles • "+selected+" sélectionnés / "+ReleasePlan.MAX_BATCH+" max. • "+(cleanupReview?"VÉRIFICATION : uniquement les cochés":"TOUS LES CANDIDATS"),12,133,width-24,ACCENT);
        line(g,"Favoris, shiny, "+protectionThreshold+"+ IV, dossiers, objets, actifs et dates inconnues protégés.",12,146,width-24,MUTED);
        for(int i=0;i<cleanupRows();i++){
            int idx=cleanupPage*cleanupRows()+i,y=CLEANUP_TOP+i*CLEANUP_STEP;
            if(idx>=visible.size()||y+CLEANUP_STEP-2>height-46)break;
            var p=visible.get(idx);boolean checked=cleanupSelection.contains(p.id());
            softTile(g,12,y,width-24,CLEANUP_STEP-2,checked?0xff30484f:0xff233238);
            panel(g,16,y+7,12,12,checked?ACCENT:EDGE);
            if(checked)line(g,"✓",18,y+8,10,GREEN);
            portraitAt(g,p,34,y+2,1.375f);
            genderIcon(g,p,60,y+5);
            String date=java.time.Instant.ofEpochMilli(p.acquiredAt()).atZone(java.time.ZoneId.systemDefault())
                .format(java.time.format.DateTimeFormatter.ofPattern("dd/MM HH:mm"));
            line(g,name(p)+" • "+p.perfect()+"/6 IV • "+localized("nature",p.nature())+" • "+localized("ability",p.ability())+" • "+date+" • B"+(p.box()+1)+"/"+(p.slot()+1),72,y+4,width-90,TEXT);
            line(g,"PV "+p.ivs().get(0)+" / ATQ "+p.ivs().get(1)+" / DEF "+p.ivs().get(2)+" / AS "+p.ivs().get(3)+" / DS "+p.ivs().get(4)+" / VIT "+p.ivs().get(5),72,y+15,width-90,MUTED);
        }
        if(visible.isEmpty())line(g,cleanupReview?"Aucun Pokémon coché.":"Aucun candidat : les anciens Pokémon sans date restent protégés.",12,CLEANUP_TOP+5,width-24,MUTED);
        line(g,"Page "+(cleanupPage+1)+"/"+cleanupPages(),80,height-35,Math.max(1,width/2-84),TEXT);
        sectionFooter(g,notice.isEmpty()?"Clique sur un Pokémon pour le cocher ou le retirer. Aucun ajout automatique.":notice);
        super.render(g,mx,my,delta);
    }
'''+s[b:]
swap('    @Override public boolean mouseClicked(double x,double y,int button){','''    @Override public boolean mouseClicked(double x,double y,int button){
        if(smartOpen&&cleanupOpen){
            if(button==0&&x>=12&&x<width-12&&y>=CLEANUP_TOP&&y<height-46){
                refreshCleanup();
                int row=(int)(y-CLEANUP_TOP)/CLEANUP_STEP,index=cleanupPage*cleanupRows()+row;
                var visible=cleanupVisible();
                if(row<cleanupRows()&&((int)(y-CLEANUP_TOP)%CLEANUP_STEP)<CLEANUP_STEP-2&&index<visible.size()){
                    if(!cleanupSelection.toggle(visible.get(index).id(),ReleasePlan.MAX_BATCH))
                        notice="480 Pokémon maximum par lot.";
                    cleanupPage=Math.min(cleanupPage,cleanupPages()-1);
                    return true;
                }
            }
            return super.mouseClicked(x,y,button);
        }''')
# Keep the release protocol opt-in, immutable confirmed IDs, and all existing protections.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc41','0.1.0-rc42'))
print('NEXUS RC42: 1–168 h slider, explicit protected selection, review-only release and no auto replacement')
