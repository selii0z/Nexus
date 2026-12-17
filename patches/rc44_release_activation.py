from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

p=root/'src/main/java/fr/nexus/Nexus.java'
s=p.read_text()
swap('e.registrar("18")','e.registrar("19")')
swap('        r.playToServer(ReleaseRequest.TYPE,ReleaseRequest.CODEC,','''        r.playToClient(ReleaseResult.TYPE,ReleaseResult.CODEC,(p,ctx)->ctx.enqueueWork(()->NexusScreen.receiveReleaseResult(p)));
        r.playToServer(ReleaseRequest.TYPE,ReleaseRequest.CODEC,''')
# Enable confirmed releases by default. Keep an optional admin kill switch.
# Existing exact UUID/slot checks, preflight, events and protection checks remain.
swap('if(!Files.isRegularFile(favoritePath(player).getParent().getParent().resolve("enable-experimental-releases.txt"))){player.sendSystemMessage(Component.literal("NEXUS : libérations expérimentales désactivées sur ce monde."));return;}',
     'if(Files.exists(favoritePath(player).getParent().getParent().resolve("disable-releases.txt"))){releaseResult(player,request,0,0,"Libérations désactivées par l’administrateur.");return;}')
swap('if(prior!=null&&now-prior<2_000_000_000L){player.sendSystemMessage(Component.literal("NEXUS : demande trop rapide."));return;}',
     'if(prior!=null&&now-prior<2_000_000_000L){releaseResult(player,request,0,0,"Demande trop rapide : réessaie dans quelques secondes.");return;}')
swap('if(seen.size()>=4096||!seen.add(request.token())){player.sendSystemMessage(Component.literal("NEXUS : demande déjà utilisée ou limite de session atteinte."));return;}',
     'if(seen.size()>=4096||!seen.add(request.token())){releaseResult(player,request,0,0,"Demande déjà utilisée ou limite de session atteinte.");return;}')
swap('''            player.sendSystemMessage(Component.literal("NEXUS : "+released+" libéré(s), "+denied+" refusé(s) par Cobblemon ou un autre mod."));
        }catch(IOException|RuntimeException ex){player.sendSystemMessage(Component.literal("NEXUS : arrêt après "+released+" libération(s) confirmée(s). "+ex.getMessage()));}''',
     '''            releaseResult(player,request,released,denied,denied==0?"":"Refus par Cobblemon ou un autre mod.");
        }catch(IOException|RuntimeException ex){releaseResult(player,request,released,denied,"Opération arrêtée : "+Objects.toString(ex.getMessage(),"erreur serveur"));}''')
swap('    public record ReleaseRequest(UUID token,int threshold,List<MovePlan.Entry> entries,int hours,boolean hatchOnly)',
     '''    private void releaseResult(ServerPlayer player,ReleaseRequest request,int released,int denied,String reason){
        String message=released+" / "+request.entries().size()+" relâchés • "+denied+" refusés"+(reason.isEmpty()?"":" • "+reason);
        message=bounded(message);
        player.sendSystemMessage(Component.literal("NEXUS : "+message));
        PacketDistributor.sendToPlayer(player,new ReleaseResult(request.token(),message));
    }
    public record ReleaseResult(UUID token,String message) implements CustomPacketPayload{
        public static final Type<ReleaseResult> TYPE=new Type<>(ResourceLocation.fromNamespaceAndPath(ID,"release_result"));
        public static final StreamCodec<RegistryFriendlyByteBuf,ReleaseResult> CODEC=StreamCodec.of(
            (b,p)->{b.writeUUID(p.token());b.writeUtf(p.message(),256);},
            b->new ReleaseResult(b.readUUID(),b.readUtf(256)));
        @Override public Type<ReleaseResult> type(){return TYPE;}
    }
    public record ReleaseRequest(UUID token,int threshold,List<MovePlan.Entry> entries,int hours,boolean hatchOnly)''')
p.write_text(s)
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
swap('    private String notice="";','''    private UUID pendingReleaseToken;
    private String notice="";
    private void sendConfirmedRelease(Nexus.ReleaseRequest request){
        pendingReleaseToken=request.token();
        notice="Demande envoyée • en attente du résultat serveur.";
        PacketDistributor.sendToServer(request);
    }
    public static void receiveReleaseResult(Nexus.ReleaseResult result){
        if(Minecraft.getInstance().screen instanceof NexusScreen s&&result.token().equals(s.pendingReleaseToken)){
            s.pendingReleaseToken=null;s.notice=result.message();s.cleanupSource=null;
        }
    }''')
swap('if(ok&&confirmationFresh(opened)){PacketDistributor.sendToServer(req);notice="Demande de nettoyage envoyée.";cleanupSource=null;cleanupSelection.clear();cleanupReview=false;cleanupPage=0;}',
     'if(ok&&confirmationFresh(opened)){sendConfirmedRelease(req);cleanupSource=null;cleanupSelection.clear();cleanupReview=false;cleanupPage=0;}')
swap('if(ok&&confirmationFresh(opened)){PacketDistributor.sendToServer(request);notice="Demande de libération envoyée au serveur de test.";}',
     'if(ok&&confirmationFresh(opened)){sendConfirmedRelease(request);}')
swap('Pokémon actifs ou avec objet refusés par le serveur. Expérimental, désactivé par défaut. Confirmation valable 20 s.',
     'Pokémon actifs ou avec objet refusés par le serveur. Confirmation valable 20 s.')
# Don't change other experimental operations (moves/transfers).
s=s.replace('Les libérations nécessitent l’activation serveur expérimentale.','Libérations confirmées uniquement.')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc43','0.1.0-rc44'))
print('NEXUS RC44: releases enabled by default, all preflight safeguards retained, explicit server result in GUI')
