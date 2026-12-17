from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Explicit event journal. An old Pokemon never receives a fabricated date.
(root/'src/main/java/fr/nexus/core/AcquisitionLog.java').write_text('''package fr.nexus.core;
import java.io.*;
import java.nio.file.*;
import java.util.*;

public final class AcquisitionLog {
    private AcquisitionLog(){}
    public record Date(long time,boolean hatched){}
    public static final Date UNKNOWN=new Date(0,false);
    public static void append(Path file,UUID id,long time,boolean hatched)throws IOException{
        if(time<=0)throw new IllegalArgumentException("Invalid time");
        Files.createDirectories(file.getParent());
        Files.writeString(file,id+" "+time+" "+(hatched?"H":"C")+"\\n",
            StandardOpenOption.CREATE,StandardOpenOption.APPEND);
    }
    public static Map<UUID,Date> load(Path file)throws IOException{
        var dates=new HashMap<UUID,Date>();
        if(!Files.exists(file))return dates;
        try(var in=Files.newBufferedReader(file)){
            for(String line;(line=in.readLine())!=null;){
                if(line.isBlank())continue;
                String[] parts=line.split(" ");
                if(parts.length!=3||(!parts[2].equals("H")&&!parts[2].equals("C")))throw new IOException("Journal invalide");
                UUID id=UUID.fromString(parts[0]);long time=Long.parseLong(parts[1]);
                if(time<=0)throw new IOException("Date invalide");
                // Keep the first known acquisition for a UUID, including replays.
                dates.putIfAbsent(id,new Date(time,parts[2].equals("H")));
            }
        }catch(IllegalArgumentException ex){throw new IOException("Journal invalide",ex);}
        return dates;
    }
    public static boolean recent(Date date,long now,int hours,boolean hatchOnly){
        return Set.of(1,24,48,168).contains(hours)&&date.time()>0&&date.time()<=now
            &&now-date.time()<=hours*3_600_000L&&(!hatchOnly||date.hatched());
    }
    public static boolean specialAspects(Collection<String> aspects){
        return aspects.stream().map(a->a.toLowerCase(Locale.ROOT)).anyMatch(a->
            a.contains("astral")||a.contains("shiny")||a.contains("legendary")||
            a.contains("mythical")||a.contains("ultra_beast")||a.contains("special"));
    }
    public static boolean eligible(PokemonRow p,long now,int hours,boolean hatchOnly){
        return p.releaseSafe()&&!p.favorite()&&!p.shiny()&&p.perfect()<6
            &&p.folder().isEmpty()&&p.heldItemId().isEmpty()&&!specialAspects(p.aspects())
            &&recent(new Date(p.acquiredAt(),p.hatched()),now,hours,hatchOnly);
    }
}
''')
p=root/'src/main/java/fr/nexus/core/PokemonRow.java'
s=p.read_text()
swap('boolean hiddenTalent, String heldItemId) {','boolean hiddenTalent, String heldItemId, long acquiredAt, boolean hatched, boolean releaseSafe) {')
swap('    public int perfect(){','''    public PokemonRow(UUID id,int box,int slot,String speciesKey,String fallback,int level,String gender,boolean shiny,List<Integer> ivs,String nature,String ability,List<String> eggGroups,boolean favorite,String speciesId,List<String> aspects,String folder,boolean hiddenTalent,String heldItemId){
        this(id,box,slot,speciesKey,fallback,level,gender,shiny,ivs,nature,ability,eggGroups,favorite,speciesId,aspects,folder,hiddenTalent,heldItemId,0,false,false);
    }
    public int perfect(){''')
p.write_text(s)
(root/'tests/AcquisitionLogTest.java').write_text('''import fr.nexus.core.*;
import java.nio.file.*;
import java.util.*;
public class AcquisitionLogTest {
    public static void main(String[] args)throws Exception{
        var dir=Files.createTempDirectory("nexus-dates");
        var path=dir.resolve("events.txt");var id=UUID.randomUUID();
        long now=1_800_000_000_000L;
        assert AcquisitionLog.load(path).isEmpty();
        AcquisitionLog.append(path,id,now-3600000,true);
        AcquisitionLog.append(path,id,now,false);
        var d=AcquisitionLog.load(path).get(id);
        assert d.hatched()&&d.time()==now-3600000;
        assert AcquisitionLog.recent(d,now,1,true);
        assert !AcquisitionLog.recent(d,now+1,1,true);
        assert !AcquisitionLog.recent(AcquisitionLog.UNKNOWN,now,168,false);
        assert !AcquisitionLog.recent(new AcquisitionLog.Date(now+1,true),now,24,true);
        assert !AcquisitionLog.recent(new AcquisitionLog.Date(now,false),now,24,true);
        assert AcquisitionLog.recent(new AcquisitionLog.Date(now,false),now,24,false);
        var p=new PokemonRow(id,0,0,"","Malosse",1,"MALE",false,List.of(31,31,31,31,20,20),"","",List.of(),false,"",List.of(),"",false,"",now,true,true);
        assert AcquisitionLog.eligible(p,now,24,true);
        var protectedRow=new PokemonRow(id,0,0,"","Malosse",1,"MALE",false,List.of(31,31,31,31,31,31),"","",List.of(),false,"",List.of(),"",false,"",now,true,true);
        assert !AcquisitionLog.eligible(protectedRow,now,24,true);
        assert AcquisitionLog.specialAspects(List.of("pokeastral"));
        Files.writeString(path,"broken",StandardOpenOption.APPEND);
        try{AcquisitionLog.load(path);throw new AssertionError("corrupt journal accepted");}catch(java.io.IOException expected){}
        Files.delete(path);Files.delete(dir);
        System.out.println("AcquisitionLogTest passed");
    }
}
''')
p=root/'src/main/java/fr/nexus/Nexus.java'
s=p.read_text()
swap('e.registrar("16")','e.registrar("17")')
swap('NeoForge.EVENT_BUS.addListener(this::logout);}', '''NeoForge.EVENT_BUS.addListener(this::logout);
        CobblemonEvents.HATCH_EGG_POST.subscribe((java.util.function.Consumer<com.cobblemon.mod.common.api.events.pokemon.HatchEggEvent.Post>)ev->recordAcquisition(ev.getPlayer(),ev.getPokemon(),true));
        CobblemonEvents.POKEMON_CAPTURED.subscribe((java.util.function.Consumer<com.cobblemon.mod.common.api.events.pokemon.PokemonCapturedEvent>)ev->recordAcquisition(ev.getPlayer(),ev.getPokemon(),false));
    }''')
swap('    private Path organizationPath(ServerPlayer player){','''    private Path acquisitionPath(ServerPlayer player){return favoritePath(player).getParent().getParent().resolve("acquisitions").resolve(player.getUUID()+".txt");}
    private void recordAcquisition(ServerPlayer player,Pokemon p,boolean hatched){
        try{fr.nexus.core.AcquisitionLog.append(acquisitionPath(player),p.getUuid(),System.currentTimeMillis(),hatched);}
        catch(IOException ex){player.sendSystemMessage(Component.literal("NEXUS : date non enregistrée ; ce Pokémon restera protégé du nettoyage."));}
    }
    private boolean releaseSafe(Pokemon p,Organization org){
        return org.folder(p.getUuid()).isEmpty()&&p.heldItem().isEmpty()
            &&p.getState() instanceof com.cobblemon.mod.common.pokemon.activestate.InactivePokemonState
            &&p.getTradeable()&&!p.isLegendary()&&!p.isMythical()&&!p.isUltraBeast()
            &&!fr.nexus.core.AcquisitionLog.specialAspects(p.getAspects());
    }
    private Path organizationPath(ServerPlayer player){''')
# Server-authoritative dates and protection in every snapshot.
swap('List<PokemonRow> rows=new ArrayList<>();int boxes=pc.getBoxes().size();','''Map<UUID,fr.nexus.core.AcquisitionLog.Date> acquired;
        try{acquired=fr.nexus.core.AcquisitionLog.load(acquisitionPath(player));}
        catch(IOException ex){acquired=Map.of();}
        List<PokemonRow> rows=new ArrayList<>();int boxes=pc.getBoxes().size();''')
swap('String key=p.getSpecies().getTranslatedName().getContents() instanceof net.minecraft.network.chat.contents.TranslatableContents tr?tr.getKey():"";\n            rows.add', '''String key=p.getSpecies().getTranslatedName().getContents() instanceof net.minecraft.network.chat.contents.TranslatableContents tr?tr.getKey():"";
            var date=acquired.getOrDefault(p.getUuid(),fr.nexus.core.AcquisitionLog.UNKNOWN);
            rows.add''')
swap('p.heldItem().getItem()).toString()));','p.heldItem().getItem()).toString(),date.time(),date.hatched(),releaseSafe(p,organization)));')
swap('b.writeUtf(row.heldItemId(),256);}','b.writeUtf(row.heldItemId(),256);b.writeLong(row.acquiredAt());b.writeBoolean(row.hatched());b.writeBoolean(row.releaseSafe());}')
swap('speciesId,aspects,b.readUtf(32),b.readBoolean(),b.readUtf(256)));','speciesId,aspects,b.readUtf(32),b.readBoolean(),b.readUtf(256),b.readLong(),b.readBoolean(),b.readBoolean()));')
# Extend the existing confirmed release request. Old manual release remains
# opt-in; date-based cleanup always requires a valid recorded acquisition.
swap('public record ReleaseRequest(UUID token,int threshold,List<MovePlan.Entry> entries) implements CustomPacketPayload {','''public record ReleaseRequest(UUID token,int threshold,List<MovePlan.Entry> entries,int hours,boolean hatchOnly) implements CustomPacketPayload {
        public ReleaseRequest(UUID token,int threshold,List<MovePlan.Entry> entries){this(token,threshold,entries,0,false);}''')
swap('''for(var e:p.entries){b.writeUUID(e.id());b.writeVarInt(e.position());}},b->{UUID token=b.readUUID();int threshold=b.readVarInt(),n=b.readVarInt();''','''for(var e:p.entries){b.writeUUID(e.id());b.writeVarInt(e.position());}b.writeVarInt(p.hours());b.writeBoolean(p.hatchOnly());},b->{UUID token=b.readUUID();int threshold=b.readVarInt(),n=b.readVarInt();''')
swap('return new ReleaseRequest(token,threshold,List.copyOf(entries));','''int hours=b.readVarInt();boolean hatchOnly=b.readBoolean();if(!Set.of(0,1,24,48,168).contains(hours))throw new IllegalArgumentException("Invalid period");return new ReleaseRequest(token,threshold,List.copyOf(entries),hours,hatchOnly);''')
swap('    private void release(ServerPlayer player,ReleaseRequest request){','''    private void checkCleanup(ServerPlayer player,Pokemon p,ReleaseRequest req,Map<UUID,fr.nexus.core.AcquisitionLog.Date> dates,Organization org){
        if(!releaseSafe(p,org))throw new IllegalArgumentException("Pokémon rangé, actif, spécial ou équipé : opération arrêtée.");
        if(req.hours()>0&&!fr.nexus.core.AcquisitionLog.recent(dates.getOrDefault(p.getUuid(),fr.nexus.core.AcquisitionLog.UNKNOWN),System.currentTimeMillis(),req.hours(),req.hatchOnly()))
            throw new IllegalArgumentException("Date inconnue ou hors période : opération arrêtée.");
    }
    private void release(ServerPlayer player,ReleaseRequest request){''')
swap('''            var plan=ReleasePlan.plan(capacity,request.threshold(),live,request.entries());
            for(var entry:plan){''','''            var plan=ReleasePlan.plan(capacity,request.threshold(),live,request.entries());
            var dates=request.hours()>0?fr.nexus.core.AcquisitionLog.load(acquisitionPath(player)):Map.<UUID,fr.nexus.core.AcquisitionLog.Date>of();
            var org=Organization.load(organizationPath(player));
            // Full preflight, before any deletion.
            for(var entry:plan){int i=entry.position();var p=pc.get(new PCPosition(i/30,i%30));
                if(p==null||!p.getUuid().equals(entry.id()))throw new IllegalArgumentException("Sélection périmée");
                checkCleanup(player,p,request,dates,org);
            }
            for(var entry:plan){''')
swap('''                if(!pc.remove(pos)||pc.get(pos)!=null)throw new IllegalStateException("Libération non confirmée");''','''                checkCleanup(player,p,request,dates,Organization.load(organizationPath(player)));
                if(!pc.remove(pos)||pc.get(pos)!=null)throw new IllegalStateException("Libération non confirmée");''')
p.write_text(s)
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
# Reuse existing secondary view routing, no new screen or packet type.
swap('    private void initSmart(){','''    private boolean cleanupOpen=false,cleanupHatches=true;
    private int cleanupHours=24,cleanupPage=0;
    private String cleanupQuery="";
    private List<PokemonRow> cleanupSource=null,cleanupCandidates=List.of();
    private long cleanupCacheTime=0;
    private void openCleanup(){
        cleanupOpen=true;quickSortOpen=false;smartOpen=true;cleanupPage=0;cleanupQuery="";
        cleanupSource=null;rebuildWidgets();
    }
    private void closeCleanup(){
        cleanupOpen=false;smartOpen=false;cleanupSource=null;rebuildWidgets();
    }
    private int cleanupRows(){return Math.max(1,(height-192)/22);}
    private void invalidateCleanup(){cleanupSource=null;cleanupPage=0;}
    private void refreshCleanup(){
        long now=System.currentTimeMillis();
        if(cleanupSource==data&&now-cleanupCacheTime<1000&&now>=cleanupCacheTime)return;
        String q=StorageView.normalize(cleanupQuery);
        cleanupCandidates=data.stream()
            .filter(p->fr.nexus.core.AcquisitionLog.eligible(p,now,cleanupHours,cleanupHatches))
            .filter(p->p.perfect()<protectionThreshold)
            .filter(p->StorageView.normalize(name(p)).contains(q)||StorageView.normalize(p.fallback()).contains(q))
            .sorted(Comparator.comparingLong(PokemonRow::acquiredAt).reversed().thenComparingInt(PokemonRow::box).thenComparingInt(PokemonRow::slot))
            .toList();
        cleanupSource=data;cleanupCacheTime=now;
        cleanupPage=Math.min(cleanupPage,Math.max(0,(cleanupCandidates.size()-1)/cleanupRows()));
    }
    private void initCleanup(){
        refreshCleanup();
        int half=Math.max(1,(width-28)/2);
        btn("Retour stockage",12,29,half,this::closeCleanup);
        btn("Actualiser",16+half,29,half,()->{PacketDistributor.sendToServer(new Nexus.Refresh());invalidateCleanup();});
        int w=Math.max(1,(width-30)/4);
        int[] periods={1,24,48,168};String[] names={"1 heure","24 heures","48 heures","7 jours"};
        for(int i=0;i<4;i++){final int h=periods[i];btn((cleanupHours==h?"✓ ":"")+names[i],12+i*(w+2),55,w,()->{cleanupHours=h;invalidateCleanup();rebuildWidgets();});}
        var edit=smoothField(12,81,half,20,Component.literal("Espèce"));
        edit.setMaxLength(100);edit.setValue(cleanupQuery);edit.setHint(Component.literal("Espèce (facultatif)"));
        edit.setResponder(v->{cleanupQuery=v;invalidateCleanup();});addRenderableWidget(edit);
        btn(cleanupHatches?"Éclosions uniquement":"Éclosions + captures",16+half,81,half,()->{cleanupHatches=!cleanupHatches;invalidateCleanup();rebuildWidgets();});
        btn("<",12,height-42,28,()->cleanupPage=Math.max(0,cleanupPage-1));
        btn(">",46,height-42,28,()->{refreshCleanup();cleanupPage=Math.min(Math.max(0,(cleanupCandidates.size()-1)/cleanupRows()),cleanupPage+1);});
        btn("Relâcher le lot (max. 480)",Math.max(80,width/2),height-42,Math.max(1,width-Math.max(80,width/2)-12),this::confirmCleanup);
    }
    private void confirmCleanup(){
        if(loading){notice="Attends la fin de l’actualisation.";return;}
        cleanupSource=null;refreshCleanup();
        var batch=cleanupCandidates.stream().limit(ReleasePlan.MAX_BATCH).map(this::entry).toList();
        if(batch.isEmpty()){notice="Aucun Pokémon éligible.";return;}
        var req=new Nexus.ReleaseRequest(UUID.randomUUID(),protectionThreshold,batch,cleanupHours,cleanupHatches);
        long opened=System.nanoTime();
        Minecraft.getInstance().setScreen(new ConfirmScreen(ok->{
            Minecraft.getInstance().setScreen(this);
            if(ok&&confirmationFresh(opened)){PacketDistributor.sendToServer(req);notice="Demande de nettoyage envoyée.";cleanupSource=null;}
        },Component.literal("Relâcher définitivement "+batch.size()+" Pokémon ?"),
        Component.literal("Les "+batch.size()+" premiers de la liste, toutes pages confondues. "+cleanupHours+" h • "+(cleanupHatches?"éclosions":"éclosions et captures")+" • "+(cleanupQuery.isBlank()?"toutes espèces":cleanupQuery)+". Favoris, shiny, 6 IV, dossiers, objets, dates inconnues et Pokémon spéciaux protégés. Action irréversible. Confirmation valable 20 s.")));
    }
    private void renderCleanup(GuiGraphics g,int mx,int my,float delta){
        refreshCleanup();
        sectionHeader(g,"NETTOYAGE DU PC","");
        int count=cleanupCandidates.size(),batch=Math.min(count,ReleasePlan.MAX_BATCH);
        line(g,count+" éligibles • prochain lot : "+batch+" • "+(count-batch)+" restants après ce lot",12,108,width-24,ACCENT);
        line(g,"Favoris, shiny, "+protectionThreshold+"+ IV, dossiers, objets, actifs, dates inconnues protégés.",12,121,width-24,MUTED);
        line(g,"Dates enregistrées depuis installation • rien n’est relâché sans confirmation.",12,134,width-24,MUTED);
        for(int i=0;i<cleanupRows();i++){
            int idx=cleanupPage*cleanupRows()+i,y=148+i*22;
            if(idx>=count||y+20>height-46)break;
            var p=cleanupCandidates.get(idx);
            softTile(g,12,y,width-24,20,idx<batch?0xff30484f:0xff233238);
            portraitAt(g,p,15,y+1,1.125f);
            String date=java.time.Instant.ofEpochMilli(p.acquiredAt()).atZone(java.time.ZoneId.systemDefault())
                .format(java.time.format.DateTimeFormatter.ofPattern("dd/MM HH:mm"));
            line(g,name(p)+" • "+p.perfect()+"/6 IV • "+localized("nature",p.nature())+" • "+date+" • B"+(p.box()+1)+"/"+(p.slot()+1),38,y+6,width-56,TEXT);
        }
        if(count==0)line(g,"Aucun candidat : les anciens Pokémon sans date restent protégés.",12,151,width-24,MUTED);
        line(g,"Page "+(cleanupPage+1)+"/"+Math.max(1,(count+cleanupRows()-1)/cleanupRows()),80,height-35,Math.max(1,width/2-84),TEXT);
        sectionFooter(g,notice.isEmpty()?"Les libérations nécessitent l’activation serveur expérimentale.":notice);
        super.render(g,mx,my,delta);
    }
    private void initSmart(){
        if(cleanupOpen){initCleanup();return;}''')
swap('    private void renderSmart(GuiGraphics g,int mx,int my,float delta){','''    private void renderSmart(GuiGraphics g,int mx,int my,float delta){
        if(cleanupOpen){renderCleanup(g,mx,my,delta);return;}''')
# Put cleanup in the primary navigation. Profiles remain in Genetics.
swap('btn("Profils",14,140,108,this::openProfiles);','btn("Nettoyage",14,140,108,this::openCleanup);')
swap('btn("Profils",12+3*tabW,28,tabW-2,this::openProfiles);','btn("Nettoyage",12+3*tabW,28,tabW-2,this::openCleanup);')
# Also protect classified/equipped/special Pokemon in ordinary releases.
swap('private boolean protectedForRelease(PokemonRow p){return ReleasePlan.protectedPokemon(p.shiny(),p.favorite(),p.perfect(),protectionThreshold);}',
     'private boolean protectedForRelease(PokemonRow p){return !p.releaseSafe()||ReleasePlan.protectedPokemon(p.shiny(),p.favorite(),p.perfect(),protectionThreshold);}')
swap('private void updateSummary(){summary=selection.summary(data,shown,protectionThreshold);}',
     '''private void updateSummary(){var base=selection.summary(data,shown,protectionThreshold);
        int protectedCount=(int)data.stream().filter(p->selection.contains(p.id())&&protectedForRelease(p)).count();
        summary=new Selection.Summary(base.selected(),protectedCount,base.selected()-protectedCount,base.hidden());}''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc40','0.1.0-rc41'))
print('NEXUS RC41: real capture/hatch timestamps, protected cleanup preview, confirmed batches and server preflight')
