from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# A continuous 1..1000 egg slider with exact keyboard increments.
# Batch size affects only local binomial odds; don't rebuild the screen or
# invalidate the server's parent/item result while dragging.
swap('''                btn("Lot : "+breedBatch+" œufs",22+2*ww,yy,ww,()->{
                    breedBatch=switch(breedBatch){case 38->100;case 100->300;default->38;};rebuildWidgets();
                });''','''                addRenderableWidget(new BreedBatchSlider(22+2*ww,yy,ww,20));''')
swap('    private String itemLabel(int i){','''    private final class BreedBatchSlider extends net.minecraft.client.gui.components.AbstractSliderButton {
        BreedBatchSlider(int x,int y,int w,int h){
            super(x,y,w,h,Component.literal("Lot : "+breedBatch+" œufs"),(breedBatch-1)/999.0);
            setTooltip(net.minecraft.client.gui.components.Tooltip.create(Component.literal(
                "Glisser : 1 à 1 000 œufs • flèches : ±1 • Maj + flèches : ±10")));
        }
        @Override protected void updateMessage(){
            setMessage(Component.literal("Lot : "+breedBatch+" œufs"));
        }
        @Override protected void applyValue(){
            breedBatch=Math.max(1,Math.min(1000,1+(int)Math.round(value*999)));
            updateMessage();
        }
        @Override public boolean keyPressed(int key,int scanCode,int modifiers){
            if(isFocused()&&active&&(key==org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT||key==org.lwjgl.glfw.GLFW.GLFW_KEY_RIGHT)){
                int delta=(key==org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT?-1:1)*(Screen.hasShiftDown()?10:1);
                breedBatch=Math.max(1,Math.min(1000,breedBatch+delta));
                value=(breedBatch-1)/999.0;
                updateMessage();
                return true;
            }
            return super.keyPressed(key,scanCode,modifiers);
        }
        @Override public void renderWidget(GuiGraphics g,int mx,int my,float delta){
            int x=getX(),y=getY(),w=getWidth(),h=getHeight();
            int track=Math.max(1,w-12);
            softTile(g,x,y,w,h,isHoveredOrFocused()?0xff30484f:0xff233238);
            g.drawCenteredString(NexusScreen.this.font,ellipsize("Lot : "+breedBatch+" œufs",w-8),x+w/2,y+2,TEXT);
            g.fill(x+6,y+h-5,x+6+track,y+h-3,0xff496168);
            int k=(int)Math.round((track-2)*value);
            g.fill(x+6,y+h-5,x+7+k,y+h-3,ACCENT);
            g.fill(x+4+k,y+h-7,x+8+k,y+h-1,ACCENT);
        }
    }
    private String itemLabel(int i){''')
p.write_text(s)
# Every integer quantity survives conversion to slider fraction.
for n in range(1,1001):
    assert 1+round((n-1)/999.0*999)==n
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc37','0.1.0-rc38'))
print('NEXUS RC38: continuous 1–1000 egg slider with exact arrow-key adjustment and local recalculation')
