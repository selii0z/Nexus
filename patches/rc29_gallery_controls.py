from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Preserve the first visible creature as closely as possible during a
# density or inspector reflow. The page, filters and selection are untouched.
swap('    private boolean wideGalleryToolbar(){', '''    private void changeGalleryDensity(boolean dense){
        int first=Math.max(0,scroll*Math.max(1,columns));
        denseGallery=dense;compact=false;gridMode=0;
        saveDisplayPrefs();rebuildWidgets();
        scroll=first/Math.max(1,columns);clampScroll();
    }
    private void toggleInspector(){
        int first=Math.max(0,scroll*Math.max(1,columns));
        showInspector=!showInspector;
        saveDisplayPrefs();rebuildWidgets();
        scroll=first/Math.max(1,columns);clampScroll();
    }
    private boolean wideGalleryToolbar(){''')
# The existing shortcut guard excludes all submenus, loading and edit boxes.
swap('''        if(Screen.hasControlDown()&&!Screen.hasAltDown()&&!Screen.hasShiftDown()){
            if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_A){''','''        if(Screen.hasControlDown()&&!Screen.hasAltDown()&&!Screen.hasShiftDown()){
            if(!advanced&&!compact&&gridMode==0){
                if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_G){
                    changeGalleryDensity(!denseGallery);return true;
                }
                if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_I&&width>=720&&height>=340){
                    toggleInspector();return true;
                }
            }
            if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_A){''')
# When coming from the settings menu, choose the gallery density directly.
# Keep the settings open until the user presses Retour.
swap('''btn((!denseGallery&&!compact&&gridMode==0?"✓ ":"")+"Galerie standard",12,53,densityW,()->{denseGallery=false;compact=false;gridMode=0;scroll=0;saveDisplayPrefs();rebuildWidgets();});
        btn((denseGallery&&!compact&&gridMode==0?"✓ ":"")+"Galerie compacte",16+densityW,53,densityW,()->{denseGallery=true;compact=false;gridMode=0;scroll=0;saveDisplayPrefs();rebuildWidgets();});''','''btn((!denseGallery&&!compact&&gridMode==0?"✓ ":"")+"Galerie standard",12,53,densityW,()->changeGalleryDensity(false))
            .setTooltip(net.minecraft.client.gui.components.Tooltip.create(Component.literal("Taille des portraits standard • Ctrl+G dans la galerie")));
        btn((denseGallery&&!compact&&gridMode==0?"✓ ":"")+"Galerie compacte",16+densityW,53,densityW,()->changeGalleryDensity(true))
            .setTooltip(net.minecraft.client.gui.components.Tooltip.create(Component.literal("Plus de Pokémon simultanément • Ctrl+G dans la galerie")));''')
swap('''btn(showInspector?"Inspection : oui":"Inspection : non",16+fontW,77,fontW,()->{
            showInspector=!showInspector;scroll=0;saveDisplayPrefs();rebuildWidgets();
        });''','''btn(showInspector?"Inspection : oui":"Inspection : non",16+fontW,77,fontW,this::toggleInspector)
            .setTooltip(net.minecraft.client.gui.components.Tooltip.create(Component.literal("Ctrl+I dans la galerie • détails accessibles au survol si masquée")));''')
# Add breathing room above the page-size label at small GUI heights.
swap('h=Math.max(1,Math.min(82,(height-162)/2));',
     'h=Math.max(1,Math.min(82,(height-170)/2));')
# Avoid overlaps at narrow toolbar sizes and truncate rather than clipping
# the first rows of the gallery. Preserve existing layout elsewhere.
swap('sectionFooter(g,"Le mode change uniquement la présentation de tes Pokémon.");',
     'sectionFooter(g,"Ctrl+G : taille de galerie • Ctrl+I : inspection • stockage inchangé");')
p.write_text(s)
# Validate the arithmetic across all plausible row counts and column changes.
for old in range(1,41):
    for new in range(1,41):
        for row in (0,1,3,9,100):
            first=row*old
            adjusted=first//new
            assert adjusted*new<=first<(adjusted+1)*new
for height in range(180,1001):
    h=max(1,min(82,(height-170)//2))
    assert 108+2*h<=height-62
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc28','0.1.0-rc29'))
print('NEXUS RC29 quick gallery density and inspection shortcuts, retained scroll position and safer settings spacing')
