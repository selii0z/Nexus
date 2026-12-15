from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/core/Selection.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

swap('public void reconcile(List<PokemonRow> rows){var live=new HashSet<UUID>();for(var p:rows)live.add(p.id());ids.retainAll(live);}', '''public int reconcile(List<PokemonRow> rows){
        int before=ids.size();
        var live=new HashSet<UUID>();for(var p:rows)live.add(p.id());ids.retainAll(live);
        return before-ids.size();
    }
    /** Only selected entries in the current filtered result, never hidden entries. */
    public List<PokemonRow> inScope(List<PokemonRow> visible){
        return visible.stream().filter(p->ids.contains(p.id())).toList();
    }''')
swap('public Summary summary(List<PokemonRow> all,List<PokemonRow> visible){int selected=0,protectedCount=0,hidden=0;var shown=new HashSet<UUID>();for(var p:visible)shown.add(p.id());for(var p:all)if(ids.contains(p.id())){selected++;if(protectedPokemon(p))protectedCount++;if(!shown.contains(p.id()))hidden++;}return new Summary(selected,protectedCount,selected-protectedCount,hidden);}', '''public Summary summary(List<PokemonRow> all,List<PokemonRow> visible){return summary(all,visible,6);}
    public Summary summary(List<PokemonRow> all,List<PokemonRow> visible,int threshold){
        if(threshold<3||threshold>6)throw new IllegalArgumentException("Seuil de protection invalide");
        int selected=0,protectedCount=0,hidden=0;
        var shown=new HashSet<UUID>();for(var p:visible)shown.add(p.id());
        for(var p:all)if(ids.contains(p.id())){
            selected++;
            if(ReleasePlan.protectedPokemon(p.shiny(),p.favorite(),p.perfect(),threshold))protectedCount++;
            if(!shown.contains(p.id()))hidden++;
        }
        return new Summary(selected,protectedCount,selected-protectedCount,hidden);
    }''')
p.write_text(s)

p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
swap('private void updateSummary(){var base=selection.summary(data,shown);int protectedCount=(int)data.stream().filter(p->selection.contains(p.id())&&protectedForRelease(p)).count();summary=new Selection.Summary(base.selected(),protectedCount,base.selected()-protectedCount,base.hidden());}', 'private void updateSummary(){summary=selection.summary(data,shown,protectionThreshold);}')
swap('capacity=p.capacity();loading=false;selection.reconcile(data);apply(false);','''capacity=p.capacity();loading=false;
            int missing=selection.reconcile(data);
            apply(false);
            if(missing>0)notice=(notice.isEmpty()?"":notice+" • ")+missing+" Pokémon absents retirés de la sélection.";''')
# Never silently act on entries outside the active filter. This does not change virtual folders.
swap('''    private void previewMove(){
        if(loading)return;
        var entries=data.stream().filter(p->selection.contains(p.id())).map(this::entry).toList();''','''    private boolean confirmationFresh(long opened){
        if(System.nanoTime()-opened>20_000_000_000L||loading){
            notice="Confirmation expirée : actualisation du PC. Recommence après chargement.";
            ticks=0;
            PacketDistributor.sendToServer(new Nexus.Refresh(completedSnapshot));
            return false;
        }
        return true;
    }
    private void previewMove(){
        if(loading)return;
        var entries=selection.inScope(shown).stream().map(this::entry).toList();''')
swap('''            var request=new Nexus.MoveRequest(size,dest,entries);
            Minecraft.getInstance().setScreen(new ConfirmScreen(ok->{Minecraft.getInstance().setScreen(this);if(ok){PacketDistributor.sendToServer(request);notice="Demande envoyée au serveur de test.";}},Component.literal("Déplacer "+plan.steps().size()+" Pokémon ?"),Component.literal("Zone "+dest+" • "+size+" places • "+summary.hidden()+" sélectionnés hors filtre. Aucun remplacement. Fonction expérimentale désactivée par défaut.")));''','''            var request=new Nexus.MoveRequest(size,dest,entries);
            long opened=System.nanoTime();
            Minecraft.getInstance().setScreen(new ConfirmScreen(ok->{
                Minecraft.getInstance().setScreen(this);
                if(ok&&confirmationFresh(opened)){PacketDistributor.sendToServer(request);notice="Demande envoyée au serveur de test.";}
            },Component.literal("Déplacer "+plan.steps().size()+" Pokémon ?"),
              Component.literal("Zone "+dest+" • "+plan.free()+" places libres • "+plan.alreadyThere()+" déjà sur place • "+summary.hidden()+" hors filtre exclus. Aucun remplacement. Expérimental, désactivé par défaut. Confirmation valable 20 s.")));''')
swap('var entries=shown.stream().filter(p->selection.contains(p.id())&&!protectedForRelease(p)).map(this::entry).toList();','var entries=selection.inScope(shown).stream().filter(p->!protectedForRelease(p)).map(this::entry).toList();')
swap('''        var request=new Nexus.ReleaseRequest(UUID.randomUUID(),protectionThreshold,entries);
        Minecraft.getInstance().setScreen(new ConfirmScreen(ok->{Minecraft.getInstance().setScreen(this);if(ok){PacketDistributor.sendToServer(request);notice="Demande de libération envoyée au serveur de test.";}},Component.literal("Relâcher définitivement "+entries.size()+" Pokémon ?"),Component.literal("Action irréversible. Seuls les résultats filtrés et non protégés seront concernés. Shiny, favoris et "+protectionThreshold+"+ IV protégés. Le serveur refuse aussi les Pokémon actifs ou tenant un objet. Fonction expérimentale désactivée par défaut.")));''','''        var request=new Nexus.ReleaseRequest(UUID.randomUUID(),protectionThreshold,entries);
        long opened=System.nanoTime();
        int excluded=summary.selected()-entries.size();
        Minecraft.getInstance().setScreen(new ConfirmScreen(ok->{
            Minecraft.getInstance().setScreen(this);
            if(ok&&confirmationFresh(opened)){PacketDistributor.sendToServer(request);notice="Demande de libération envoyée au serveur de test.";}
        },Component.literal("Relâcher définitivement "+entries.size()+" Pokémon ?"),
          Component.literal("Action irréversible. "+excluded+" sélectionnés exclus (hors filtre ou protégés). Shiny, favoris et "+protectionThreshold+"+ IV protégés. Pokémon actifs ou avec objet refusés par le serveur. Expérimental, désactivé par défaut. Confirmation valable 20 s.")));''')
# Don't allow old view data to be used during a multi-chunk refresh.
swap('if(p.index()==0){pendingAck=null;snapshotId=p.token();','if(p.index()==0){loading=true;pendingAck=null;snapshotId=p.token();')
p.write_text(s)

p=root/'src/main/java/fr/nexus/Nexus.java'
s=p.read_text()
swap('var p=pc.get(source);if(p==null||!p.getUuid().equals(step.source().id())||pc.get(target)!=null)throw new IllegalStateException("Stockage modifié pendant le déplacement");','''var p=pc.get(source);
                if(p==null||!p.getUuid().equals(step.source().id())||pc.get(target)!=null||
                   !(p.getState() instanceof com.cobblemon.mod.common.pokemon.activestate.InactivePokemonState))
                    throw new IllegalStateException("Stockage ou état du Pokémon modifié pendant le déplacement");''')
# Server already checks real player PC, UUID+position, release protection, held items and events.
# Keep both opt-in files required and all existing packet schemas.
p.write_text(s)

p=root/'tests/SelectionTest.java'
s=p.read_text()
swap('  s.toggle(a.id());assert !s.contains(a.id());s.clear();assert s.size()==0;','''  s.toggle(a.id());assert !s.contains(a.id());s.clear();assert s.size()==0;
  var four=new PokemonRow(UUID.randomUUID(),0,10,"","Gobou",1,"MALE",false,List.of(31,31,31,31,20,20),"adamant","torrent",List.of("WATER_1"),false);
  var mixed=List.of(a,b,c,d,four);
  s.select(mixed,false);
  assert s.inScope(List.of(four,a)).equals(List.of(four,a));
  assert s.inScope(List.of()).isEmpty();
  assert s.summary(mixed,List.of(a,four),4).equals(new Selection.Summary(5,4,1,3));
  assert s.summary(mixed,List.of(a,four),6).equals(new Selection.Summary(5,3,2,3));
  assert s.reconcile(List.of(moved,d,four))==2;
  assert s.contains(moved.id())&&s.size()==3;
  assert s.reconcile(List.of(moved,d,four))==0;
  assert s.inScope(List.of(a)).size()==1;
  s.clear();''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc13','0.1.0-rc14'))
print('NEXUS RC14 selection scope and mutation preflight hardened')
