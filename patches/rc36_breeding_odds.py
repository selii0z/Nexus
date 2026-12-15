from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
core=root/'src/main/java/fr/nexus/core/BreedingOdds.java'
core.write_text('''package fr.nexus.core;

import java.util.List;

/** Exact RC2 calcStats distribution: distinct uniform inherited slots,
 * independent fair parent draws, and uniform 0..31 non-inherited IVs. */
public final class BreedingOdds {
    private BreedingOdds(){}
    public static final int NONE=0,KNOT=1,STONE=2,FIRST_POWER=3,LAST_POWER=8,REAL=-1;
    public static double[] ivs(List<Integer> a,List<Integer> b,int itemA,int itemB){
        if(a.size()!=6||b.size()!=6||itemA<0||itemA>8||itemB<0||itemB>8)
            throw new IllegalArgumentException("Invalid breeding inputs");
        double[] out=new double[7];
        int inherited=(itemA==KNOT||itemB==KNOT)?5:3;
        boolean pa=itemA>=FIRST_POWER,pb=itemB>=FIRST_POWER;
        if(pa&&pb){
            branch(a,b,inherited,itemA-FIRST_POWER,0,.5,out);
            branch(a,b,inherited,itemB-FIRST_POWER,1,.5,out);
        }else if(pa)branch(a,b,inherited,itemA-FIRST_POWER,0,1,out);
        else if(pb)branch(a,b,inherited,itemB-FIRST_POWER,1,1,out);
        else branch(a,b,inherited,-1,-1,1,out);
        return out;
    }
    private static void branch(List<Integer>a,List<Integer>b,int n,int forced,int source,double weight,double[]out){
        int count=0;
        for(int mask=0;mask<64;mask++)if(Integer.bitCount(mask)==n&&(forced<0||(mask&(1<<forced))!=0))count++;
        for(int mask=0;mask<64;mask++){
            if(Integer.bitCount(mask)!=n||(forced>=0&&(mask&(1<<forced))==0))continue;
            double[] d=new double[7];d[0]=1;
            for(int i=0;i<6;i++){
                double p=i==forced?((source==0?a:b).get(i)==31?1:0):
                    (mask&(1<<i))!=0?((a.get(i)==31?1:0)+(b.get(i)==31?1:0))*.5:1.0/32;
                for(int k=i+1;k>=0;k--)d[k]=d[k]*(1-p)+(k==0?0:d[k-1]*p);
            }
            for(int k=0;k<=6;k++)out[k]+=d[k]*weight/count;
        }
    }
    public static double nature(String target,String a,String b,int itemA,int itemB,int natureCount){
        int n=(itemA==STONE?1:0)+(itemB==STONE?1:0);
        if(n==0)return 1.0/Math.max(1,natureCount);
        return ((itemA==STONE&&target.equals(a)?1:0)+(itemB==STONE&&target.equals(b)?1:0))/(double)n;
    }
    public static int multiplier(long count){
        return count>=750?64:count>=500?32:count>=300?16:count>=200?8:count>=100?4:count>=50?2:1;
    }
    public static double shinyFinal(int denominator,int multiplier){
        if(denominator<1)return 0;
        return Math.min(1,multiplier/(double)denominator);
    }
}
''')
(root/'tests/BreedingOddsTest.java').write_text('''import fr.nexus.core.BreedingOdds;
import java.util.*;
public class BreedingOddsTest {
    static void near(double a,double b){assert Math.abs(a-b)<1e-10:a+" != "+b;}
    public static void main(String[] args){
        var zero=Collections.nCopies(6,0);var all=Collections.nCopies(6,31);
        var d=BreedingOdds.ivs(zero,all,2,1);
        near(d[6],1.0/1024);near(d[5],.03515625);near(d[4],.1611328125);
        near(BreedingOdds.ivs(all,all,0,1)[6],1.0/32);
        near(BreedingOdds.ivs(all,all,0,0)[6],1.0/32768);
        near(BreedingOdds.ivs(zero,all,1,3)[6],1.0/512);
        near(BreedingOdds.ivs(zero,all,3,1)[6],0);
        for(int a=0;a<9;a++)for(int b=0;b<9;b++){
            double[] x=BreedingOdds.ivs(zero,all,a,b),y=BreedingOdds.ivs(all,zero,b,a);
            near(Arrays.stream(x).sum(),1);
            for(int i=0;i<7;i++)near(x[i],y[i]);
        }
        near(BreedingOdds.nature("timid","hardy","timid",1,2,25),1);
        near(BreedingOdds.nature("timid","hardy","timid",2,2,25),.5);
        near(BreedingOdds.nature("timid","hardy","timid",0,1,25),.04);
        assert BreedingOdds.multiplier(49)==1&&BreedingOdds.multiplier(50)==2;
        assert BreedingOdds.multiplier(749)==32&&BreedingOdds.multiplier(750)==64;
        near(BreedingOdds.shinyFinal(1024,64),.0625);
        near(BreedingOdds.shinyFinal(32,64),1);
        System.out.println("BreedingOddsTest passed");
    }
}
''')
# Live server adapter: no change to Pokemon, items, eggs, inventory or counters.
# Use the actual installed Cobbreeding compatibility/form resolver by reflection.
(root/'src/main/java/fr/nexus/BreedingSimulation.java').write_text('''package fr.nexus;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.CobblemonItems;
import com.cobblemon.mod.common.api.Priority;
import com.cobblemon.mod.common.api.abilities.PotentialAbility;
import com.cobblemon.mod.common.api.pokemon.Natures;
import com.cobblemon.mod.common.api.pokemon.stats.Stats;
import com.cobblemon.mod.common.pokemon.FormData;
import com.cobblemon.mod.common.pokemon.Pokemon;
import fr.nexus.core.BreedingOdds;
import java.util.*;
import java.nio.file.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.storage.LevelResource;

final class BreedingSimulation {
    private BreedingSimulation(){}
    private static final Stats[] STATS={Stats.HP,Stats.ATTACK,Stats.DEFENCE,Stats.SPECIAL_ATTACK,Stats.SPECIAL_DEFENCE,Stats.SPEED};
    static int held(Pokemon p){
        var i=p.heldItem().getItem();
        if(i==CobblemonItems.DESTINY_KNOT)return 1;
        if(i==CobblemonItems.EVERSTONE)return 2;
        if(i==CobblemonItems.POWER_WEIGHT)return 3;
        if(i==CobblemonItems.POWER_BRACER)return 4;
        if(i==CobblemonItems.POWER_BELT)return 5;
        if(i==CobblemonItems.POWER_LENS)return 6;
        if(i==CobblemonItems.POWER_BAND)return 7;
        if(i==CobblemonItems.POWER_ANKLET)return 8;
        return 0;
    }
    static String trainer(Pokemon p){
        if(p.getOriginalTrainer()!=null)return p.getOriginalTrainer();
        var owner=p.getOwnerPlayer();
        return owner==null?null:owner.getStringUUID();
    }
    static Object config()throws ReflectiveOperationException{
        Class<?> c=Class.forName("ludichat.cobbreeding.Cobbreeding");
        return c.getMethod("getConfig").invoke(c.getField("INSTANCE").get(null));
    }
    private static boolean flag(Object config,String method)throws ReflectiveOperationException{
        return Boolean.TRUE.equals(config.getClass().getMethod(method).invoke(config));
    }
    private static float factor(Map<?,?> m,String k){
        Object v=m.get(k);return v instanceof Number n?n.floatValue():1f;
    }
    private record Talent(String key,double chance,double hidden){}
    private static Talent talent(Pokemon source,FormData baby,boolean hidden,boolean forced){
        // Ferroseed has a separate blank-ability fallback in RC2.
        if(baby.getSpecies().showdownId().equals("ferroseed"))return new Talent("",-1,-1);
        var ability=source.getAbility();
        if(ability.getForced()&&forced)return new Talent(ability.getName(),1,-1);
        Priority priority=ability.getPriority();int index=ability.getIndex();
        if(index<0){
            priority=Priority.LOWEST;index=0;
            outer:for(var e:source.getForm().getAbilities().getMapping().entrySet()){
                for(int i=0;i<e.getValue().size();i++)if(e.getValue().get(i).getTemplate().equals(ability.getTemplate())){
                    priority=e.getKey();index=i;break outer;
                }
            }
        }
        var pool=baby.getAbilities().getMapping();
        List<PotentialAbility> preferred=pool.getOrDefault(priority,List.of());
        PotentialAbility main=index>=0&&index<preferred.size()?preferred.get(index):preferred.isEmpty()?null:preferred.getFirst();
        if(main==null){
            var fallback=pool.getOrDefault(Priority.LOWEST,List.of());
            if(!fallback.isEmpty())main=fallback.getFirst();
        }
        if(main==null)return new Talent("",-1,-1);
        var template=main.getTemplate();
        var alternatives=new ArrayList<PotentialAbility>();
        for(var list:pool.values())for(var a:list)
            if((hidden||a.getPriority()!=Priority.LOW)&&!a.getTemplate().equals(template))alternatives.add(a);
        double chance=alternatives.isEmpty()?1:priority==Priority.LOW?.6:.8;
        // Ambiguous templates shared by normal/hidden slots cannot be
        // assigned a unique hidden type by name alone.
        var normalKeys=new HashSet<String>();var hiddenKeys=new HashSet<String>();
        for(var list:pool.values())for(var a:list)
            (a.getPriority()==Priority.LOW?hiddenKeys:normalKeys).add(a.getTemplate().getName());
        var shared=new HashSet<>(hiddenKeys);shared.retainAll(normalKeys);
        double hp=shared.isEmpty()?(hiddenKeys.contains(template.getName())?chance:0):-1;
        if(hp>=0&&!alternatives.isEmpty())for(var a:alternatives)
            if(hiddenKeys.contains(a.getTemplate().getName()))hp+=(1-chance)/alternatives.size();
        return new Talent(template.getName(),chance,hp);
    }
    static Nexus.BreedReply calculate(ServerPlayer player,Nexus.BreedRequest req,Pokemon a,Pokemon b)throws Exception{
        Object cfg=config();
        Class<?> util=Class.forName("ludichat.cobbreeding.BreedingUtilities");
        // This method only finds possible egg forms and pairs; never calls chooseEgg.
        // Disable the rare random Ditto+Ditto branch instead of consuming RNG.
        if(a.getSpecies().showdownId().equals("ditto")&&b.getSpecies().showdownId().equals("ditto"))
            return Nexus.BreedReply.error(req.token(),"Deux Métamorph : simulation non prise en charge.");
        var possible=(Collection<?>)util.getMethod("getPossibleEggs",List.class).invoke(null,List.of(a,b));
        if(possible.isEmpty())return Nexus.BreedReply.error(req.token(),"Ce couple ne peut pas produire d’œuf selon Cobbreeding.");
        int realA=held(a),realB=held(b);
        int ia=req.itemA()<0?realA:req.itemA(),ib=req.itemB()<0?realB:req.itemB();
        var d=BreedingOdds.ivs(Arrays.stream(STATS).map(st->Objects.requireNonNullElse(a.getIvs().get(st),0)).toList(),
            Arrays.stream(STATS).map(st->Objects.requireNonNullElse(b.getIvs().get(st),0)).toList(),ia,ib);
        String na=a.getNature().getName().getPath(),nb=b.getNature().getName().getPath();
        double ca=BreedingOdds.nature(na,na,nb,ia,ib,Natures.all().size());
        double cb=BreedingOdds.nature(nb,na,nb,ia,ib,Natures.all().size());
        // Multiple baby forms (Nidoran/Volbeat/etc.): don't invent a single
        // gender, talent or species-specific streak. IV/nature remain exact.
        if(possible.size()!=1)return new Nexus.BreedReply(req.token(),"","",na,nb,"",d[4],d[5],d[6],ca,cb,-1,-1,-1,-1,-1,-1,1,realA,realB,false,"Plusieurs espèces/formes possibles : détails d’éclosion non calculés.");
        var e=(Map.Entry<?,?>)possible.iterator().next();
        var baby=(FormData)e.getKey();
        var pair=(kotlin.Pair<?,?>)((List<?>)e.getValue()).getFirst();
        var first=(Pokemon)pair.getFirst();var second=(Pokemon)pair.getSecond();
        Pokemon source=second.getSpecies().showdownId().equals("ditto")?first:second;
        var t=talent(source,baby,flag(cfg,"getHiddenAbilitiesEnabled"),flag(cfg,"getForcedAbilitiesEnabled"));
        var m=(Map<?,?>)cfg.getClass().getMethod("getShinyMethod").invoke(cfg);
        float rate=Cobblemon.INSTANCE.getConfig().getShinyRate();
        rate/=factor(m,"always");
        if(a.getShiny())rate/=factor(m,"crystal");
        if(b.getShiny())rate/=factor(m,"crystal");
        boolean masuda=!Objects.equals(trainer(a),trainer(b));
        if(masuda)rate/=factor(m,"masuda");
        int denominator=Float.isFinite(rate)?Math.max(1,(int)rate):0;
        // Read the same per-player streak file as the uploaded Genetics RC2.
        // If a server uses a different jar/does not expose this class, don't
        // silently assume its pity mechanic exists.
        boolean pity;
        try{Class.forName("fr.pasture.genetics.Genetics");pity=true;}catch(ClassNotFoundException ex){pity=false;}
        long streak=pity?0:-1;
        if(pity){
            Path file=player.getServer().getWorldPath(LevelResource.ROOT).resolve("data").resolve("pasture_genetics").resolve(player.getUUID()+".properties");
            if(Files.exists(file)){
                var props=new Properties();
                try(var in=Files.newInputStream(file)){props.load(in);}
                streak=Math.max(0,Long.parseLong(props.getProperty("streak."+baby.getSpecies().showdownId(),"0")));
            }
        }
        int mult=streak>=0?BreedingOdds.multiplier(streak):1;
        double base=denominator>0?1.0/denominator:0;
        double fin=denominator>0?BreedingOdds.shinyFinal(denominator,mult):0;
        return new Nexus.BreedReply(req.token(),"",baby.getSpecies().getResourceIdentifier().getPath(),na,nb,t.key(),
            d[4],d[5],d[6],ca,cb,t.chance(),t.hidden(),baby.getMaleRatio(),base,fin,streak,mult,realA,realB,masuda,"Estimation avant éclosion ; série au moment du calcul.");
    }
}
''')
p=root/'src/main/java/fr/nexus/Nexus.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
swap('var r=e.registrar("14");','''var r=e.registrar("15");
        r.playToServer(BreedRequest.TYPE,BreedRequest.CODEC,(p,ctx)->ctx.enqueueWork(()->{if(ctx.player() instanceof ServerPlayer player)breed(player,p);}));
        r.playToClient(BreedReply.TYPE,BreedReply.CODEC,(p,ctx)->ctx.enqueueWork(()->NexusScreen.receiveBreed(p)));''')
swap('    private void details(ServerPlayer player,DetailsRequest req){','''    private final Map<UUID,Long> lastBreed=new HashMap<>();
    private void breed(ServerPlayer player,BreedRequest req){
        long now=System.nanoTime();Long prior=lastBreed.get(player.getUUID());
        if(prior!=null&&now-prior<200_000_000L)return;
        lastBreed.put(player.getUUID(),now);
        BreedReply reply;
        try{
            var pc=Cobblemon.INSTANCE.getStorage().getPC(player);
            var pair=new ArrayList<Pokemon>();
            if(req.a().id().equals(req.b().id()))throw new IllegalArgumentException("Same parent");
            for(var e:List.of(req.a(),req.b())){
                int pos=e.position();if(pos<0||pos>=pc.getBoxes().size()*30)throw new IllegalArgumentException("Position");
                var p=pc.get(new PCPosition(pos/30,pos%30));
                if(p==null||!p.getUuid().equals(e.id()))throw new IllegalArgumentException("Stale parent");
                pair.add(p);
            }
            if(req.itemA()<-1||req.itemA()>8||req.itemB()<-1||req.itemB()>8)throw new IllegalArgumentException("Item");
            reply=BreedingSimulation.calculate(player,req,pair.get(0),pair.get(1));
        }catch(Exception|LinkageError ex){reply=BreedReply.error(req.token(),"Simulation indisponible : vérifie Cobbreeding et actualise le PC.");}
        PacketDistributor.sendToPlayer(player,reply);
    }
    public record BreedRequest(UUID token,MovePlan.Entry a,MovePlan.Entry b,int itemA,int itemB) implements CustomPacketPayload{
        public static final Type<BreedRequest> TYPE=new Type<>(ResourceLocation.fromNamespaceAndPath(ID,"breed_request"));
        public static final StreamCodec<RegistryFriendlyByteBuf,BreedRequest> CODEC=StreamCodec.of((buf,p)->{
            buf.writeUUID(p.token());for(var e:List.of(p.a(),p.b())){buf.writeUUID(e.id());buf.writeVarInt(e.position());}
            buf.writeInt(p.itemA());buf.writeInt(p.itemB());
        },buf->new BreedRequest(buf.readUUID(),new MovePlan.Entry(buf.readUUID(),buf.readVarInt()),
            new MovePlan.Entry(buf.readUUID(),buf.readVarInt()),buf.readInt(),buf.readInt()));
        @Override public Type<BreedRequest> type(){return TYPE;}
    }
    public record BreedReply(UUID token,String error,String baby,String natureA,String natureB,String talent,
        double p4,double p5,double p6,double chanceA,double chanceB,double talentChance,double hiddenChance,double male,
        double shinyBase,double shinyFinal,long streak,int mult,int realA,int realB,boolean masuda,String note) implements CustomPacketPayload{
        public static BreedReply error(UUID token,String error){return new BreedReply(token,error,"","","","",0,0,0,-1,-1,-1,-1,-1,-1,-1,-1,1,0,0,false,"");}
        public static final Type<BreedReply> TYPE=new Type<>(ResourceLocation.fromNamespaceAndPath(ID,"breed_reply"));
        public static final StreamCodec<RegistryFriendlyByteBuf,BreedReply> CODEC=StreamCodec.of((b,p)->{
            b.writeUUID(p.token());for(String s:List.of(p.error(),p.baby(),p.natureA(),p.natureB(),p.talent()))b.writeUtf(s,256);
            for(double d:new double[]{p.p4(),p.p5(),p.p6(),p.chanceA(),p.chanceB(),p.talentChance(),p.hiddenChance(),p.male(),p.shinyBase(),p.shinyFinal()})b.writeDouble(d);
            b.writeLong(p.streak());b.writeVarInt(p.mult());b.writeVarInt(p.realA());b.writeVarInt(p.realB());b.writeBoolean(p.masuda());b.writeUtf(p.note(),256);
        },b->new BreedReply(b.readUUID(),b.readUtf(256),b.readUtf(256),b.readUtf(256),b.readUtf(256),b.readUtf(256),
            b.readDouble(),b.readDouble(),b.readDouble(),b.readDouble(),b.readDouble(),b.readDouble(),b.readDouble(),b.readDouble(),b.readDouble(),b.readDouble(),
            b.readLong(),b.readVarInt(),b.readVarInt(),b.readVarInt(),b.readBoolean(),b.readUtf(256)));
        @Override public Type<BreedReply> type(){return TYPE;}
    }
    private void details(ServerPlayer player,DetailsRequest req){''')
# remove rate-limit entries on logout
swap('lastDetails.remove(e.getEntity().getUUID());','lastDetails.remove(e.getEntity().getUUID());lastBreed.remove(e.getEntity().getUUID());')
p.write_text(s)
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
swap('    private UUID geneticA,geneticB;','''    private UUID geneticA,geneticB;
    private static final String[] BREED_ITEMS={"Réel","Aucun","Nœud Destin","Pierre Stase","Poids Pouvoir","Poignée Pouvoir","Ceinture Pouvoir","Lentille Pouvoir","Bandeau Pouvoir","Chaîne Pouvoir"};
    private int simA=-1,simB=-1,breedTicks=0;
    private String breedSent="";
    private UUID breedToken;
    private Nexus.BreedReply breedReply;
    private Button simButtonA,simButtonB;
    private String itemLabel(int i){return BREED_ITEMS[Math.max(0,Math.min(9,i+1))];}
    private int breedBand(){return height>=340&&width>=440?106:0;}
    private String pct(double n){
        if(!Double.isFinite(n)||n<0)return "—";
        return String.format(Locale.FRANCE,n>0&&n<.001?"%.4f %%":"%.2f %%",100*n);
    }
    private String chance(double n){return n>0&&n<=1?pct(n)+" (1/"+Math.max(1,Math.round(1/n))+")":pct(n);}
    private void cycleBreedItem(boolean a){
        if(a)simA=simA>=8?-1:simA+1;else simB=simB>=8?-1:simB+1;
        breedSent="";breedReply=null;breedTicks=0;
        if(simButtonA!=null)simButtonA.setMessage(Component.literal("A : "+itemLabel(simA)));
        if(simButtonB!=null)simButtonB.setMessage(Component.literal("B : "+itemLabel(simB)));
    }
    private void tickBreed(){
        if(!genetics||parentPicker!=0||profilesOpen||breedBand()==0){breedSent="";breedTicks=0;breedReply=null;return;}
        var a=geneticRow(geneticA);var b=geneticRow(geneticB);
        if(a==null||b==null){breedSent="";breedReply=null;breedTicks=0;return;}
        String key=a.id()+":"+a.box()+":"+a.slot()+"|"+b.id()+":"+b.box()+":"+b.slot()+"|"+simA+":"+simB;
        if(!key.equals(breedSent)){
            breedReply=null;
            // Throttle rapid clicks; always request the newest configuration.
            if(++breedTicks<5)return;
        }else if(++breedTicks<100)return;
        breedTicks=0;breedSent=key;breedToken=UUID.randomUUID();
        PacketDistributor.sendToServer(new Nexus.BreedRequest(breedToken,entry(a),entry(b),simA,simB));
    }
    public static void receiveBreed(Nexus.BreedReply p){
        if(Minecraft.getInstance().screen instanceof NexusScreen s&&s.genetics&&s.parentPicker==0&&p.token().equals(s.breedToken)){
            var a=s.geneticRow(s.geneticA);var b=s.geneticRow(s.geneticB);
            if(a==null||b==null)return;
            String key=a.id()+":"+a.box()+":"+a.slot()+"|"+b.id()+":"+b.box()+":"+b.slot()+"|"+s.simA+":"+s.simB;
            if(key.equals(s.breedSent))s.breedReply=p;
        }
    }
    private void renderBreed(GuiGraphics g){
        if(breedBand()==0)return;
        int y=174+geneticsShift(),w=width-24,cw=(w-14)/2;
        panel(g,12,y,w,breedBand()-3,EDGE);
        line(g,"PROBABILITÉS PAR ŒUF • OBJETS SIMULÉS, AUCUNE MODIFICATION",18,y+4,w-12,ACCENT);
        var r=breedReply;
        if(r==null){line(g,geneticA==null||geneticB==null?"Choisis les deux parents.":"Calcul des chances avec le serveur…",18,y+40,w-12,MUTED);return;}
        if(!r.error().isEmpty()){line(g,r.error(),18,y+40,w-12,GOLD);return;}
        if(simButtonA!=null&&simA==-1)simButtonA.setMessage(Component.literal("A : Réel ("+itemLabel(r.realA())+")"));
        if(simButtonB!=null&&simB==-1)simButtonB.setMessage(Component.literal("B : Réel ("+itemLabel(r.realB())+")"));
        int lx=18,rx=18+cw+8;
        line(g,"6 IV : "+chance(r.p6())+"  |  5 IV : "+pct(r.p5())+"  |  4 IV : "+pct(r.p4()),lx,y+39,w-12,GREEN);
        String nature=localized("nature",r.natureA())+" "+pct(r.chanceA());
        if(!r.natureA().equals(r.natureB()))nature+=" / "+localized("nature",r.natureB())+" "+pct(r.chanceB());
        line(g,"Nature : "+nature,lx,y+52,cw,TEXT);
        line(g,"Talent : "+(r.talent().isEmpty()?"—":localized("ability",r.talent())+" "+pct(r.talentChance())),rx,y+52,cw,TEXT);
        String baby=r.baby().isEmpty()?"Plusieurs possibles":Component.translatableWithFallback("cobblemon.species."+r.baby()+".name",r.baby()).getString();
        line(g,"Bébé : "+baby+(r.male()<0?"": " • M "+pct(r.male())+" / F "+pct(1-r.male())),lx,y+65,cw,TEXT);
        line(g,"Talent caché : "+pct(r.hiddenChance()),rx,y+65,cw,GOLD);
        line(g,"Shiny : "+chance(r.shinyFinal())+" • Base "+chance(r.shinyBase()),lx,y+78,cw,GOLD);
        line(g,(r.streak()<0?"Série indisponible":r.streak()+" œufs sans shiny • ×"+r.mult())+(r.masuda()?" • Masuda":""),rx,y+78,cw,MUTED);
        line(g,r.note()+" • IV : valeurs exactes, pas cumulées.",lx,y+91,w-12,MUTED);
    }''')
swap('private int partnerRows(){return Math.max(1,(height-204-geneticsShift())/16);}',
     'private int partnerRows(){return Math.max(1,(height-204-geneticsShift()-breedBand())/16);}')
swap('    private void initGenetics(){\\n        if(parentPicker!=0){initParentPicker();return;}', '''    private void initGenetics(){
        if(parentPicker!=0){initParentPicker();return;}
        simButtonA=simButtonB=null;
        if(breedBand()>0){
            int bw=Math.max(1,(width-44)/2),y=174+geneticsShift()+16;
            simButtonA=btn("A : "+itemLabel(simA),18,y,bw,()->cycleBreedItem(true));
            simButtonB=btn("B : "+itemLabel(simB),22+bw,y,bw,()->cycleBreedItem(false));
        }'''.replace('\\\\n','\\n')) if False else None
swap('''    private void initGenetics(){
        if(parentPicker!=0){initParentPicker();return;}''','''    private void initGenetics(){
        if(parentPicker!=0){initParentPicker();return;}
        simButtonA=simButtonB=null;
        if(breedBand()>0){
            int bw=Math.max(1,(width-44)/2),y=174+geneticsShift()+16;
            simButtonA=btn("A : "+itemLabel(simA),18,y,bw,()->cycleBreedItem(true));
            simButtonB=btn("B : "+itemLabel(simB),22+bw,y,bw,()->cycleBreedItem(false));
        }''')
# Move the partner header, rows and mouse hits by the same amount.
a=s.index('    private void renderGenetics(')
b=s.index('    private String compatibilityLabel',a)
part=s[a:b]
assert '12,174+shift,' in part and '186+shift+i*16' in part
part=part.replace('12,174+shift,','12,174+shift+breedBand(),').replace('186+shift+i*16','186+shift+breedBand()+i*16')
idx=part.index('        g.drawString(font,font.plainSubstrByWidth("Partenaires estimés')
part=part[:idx]+'''        renderBreed(g);
'''+part[idx:]
s=s[:a]+part+s[b:]
swap('y>=186+geneticsShift()&&y<height-18){int row=(int)(y-186-geneticsShift())/16',
     'y>=186+geneticsShift()+breedBand()&&y<height-18){int row=(int)(y-186-geneticsShift()-breedBand())/16')
swap('public void tick(){super.tick();','public void tick(){super.tick();tickBreed();')
# A change of parent invalidates stale results immediately, even before tick.
# Existing picker and click handlers will refresh the context next tick.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc35','0.1.0-rc36'))
print('NEXUS RC36 live read-only breeding simulation and exact IV probability tests')
