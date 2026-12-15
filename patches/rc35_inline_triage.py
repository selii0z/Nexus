from pathlib import Path
import re,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# A focused sorting toolbar, not another screen. Existing advanced filters,
# folder operations and protection checks remain intact.
swap('private boolean smartOpen=false,quickSortOpen=false;',
     'private boolean smartOpen=false,quickSortOpen=false,quickTriage=false;')
a=s.index('    private void openQuickSort(){')
b=s.index('    private void quickSort(',a)
s=s[:a]+'''    private void openQuickSort(){
        quickTriage=true;quickSortQuery=query;quickSort(0,true);
    }
    private void leaveQuickTriage(){
        quickTriage=false;advanced=false;rebuildWidgets();
    }
    private void triageIV(int threshold){
        if(minimum==threshold&&sort==StorageView.Sort.IV)return;
        selection.clear();rangeAnchor=null;
        minimum=threshold;mask=0;sort=StorageView.Sort.IV;
        apply(true);rebuildWidgets();
    }
'''+s[b:]
# Set the routine mode whenever a quick-sort preset is applied.
swap('advanced=false;compact=false;gridMode=0;\n        apply(true);rebuildWidgets();',
     'advanced=false;compact=false;gridMode=0;quickTriage=true;\n        apply(true);rebuildWidgets();')
# Preserve the main search box and all footer controls. Replace only the
# four filter buttons in the quick mode. The normal mode keeps its originals.
a=s.index('        btn("Filtres • "+minimum+"+ IV",toolbarX(12),toolbarY(54),bw,this::openQuickFilters);')
b=s.index('\n',s.index('toolbarY(54),bw,this::openViews);',a))
old=s[a:b]
assert old.count('toolbarY(54)')==4,old
s=s[:a]+'''        if(quickTriage&&!advanced){
            int[] thresholds={0,4,5,6};
            for(int i=0;i<4;i++){
                final int iv=thresholds[i];
                String text=iv==0?"Tous IV":iv==6?"6 IV parfaits":iv+" IV et plus";
                btn((minimum==iv?"✓ ":"")+text,toolbarX(12+i*(bw+2)),toolbarY(54),bw,()->triageIV(iv));
            }
        }else{
'''+old+'''
        }'''+s[b:]
# In quick mode the first two bulk buttons are page-scoped selection and
# the folder browser. Retain the old options outside quick mode.
a=s.index('        if(!advanced){',s.index('    @Override protected void init(){'))
b=s.index('        }else{',a)
part=s[a:b]
m=re.search(r'(?m)^([ \t]*)btn\("Tout sélectionner",[^\n]*?;',part)
# Callbacks contain semicolons, so preserve the entire source line.
lines=part.splitlines()
matches=[i for i,l in enumerate(lines) if 'selectionToolbarX(' in l and 'toolbarY(102)' in l]
assert len(matches)==4,matches
i,j=matches[:2]
assert 'selection.select(shown' in lines[i] and 'protectedForRelease' in lines[j]
indent=lines[i][:len(lines[i])-len(lines[i].lstrip())]
lines[i]=indent+'''if(quickTriage){
                btn("Sélectionner page",selectionToolbarX(12,rw),toolbarY(102),rw,()->{
                    selection.select(currentPageRows(),false);rangeAnchor=null;updateSummary();
                });
                btn("Ranger sélection",selectionToolbarX(14+rw,rw),toolbarY(102),rw,()->{
                    if(selection.inScope(shown).isEmpty()){notice="Sélectionne d’abord les Pokémon à ranger.";return;}
                    organizing=true;folderAdvanced=false;rebuildWidgets();
                });
            }else{
'''+lines[i]
lines[j]=lines[j]+'\n'+indent+'}'
s=s[:a]+'\n'.join(lines)+('\n' if part.endswith('\n') else '')+s[b:]
# Visible one-click way back to ordinary storage. Keep all other menus.
s=s.replace('btn("Stockage",14,52,108,()->{advanced=false;rebuildWidgets();});',
            'btn("Stockage",14,52,108,this::leaveQuickTriage);',1)
swap('btn("Tri rapide",14,74,108,this::openQuickSort);',
     'btn(quickTriage?"✓ Tri rapide":"Tri rapide",14,74,108,this::openQuickSort);')
# The previous guided screen stays in the source but is not the routine
# path. Add a direct return to normal toolbar in small-window navigation.
s=s.replace('btn("Tri rapide",12+tabW,28,tabW-2,this::openQuickSort);',
            'btn(quickTriage?"Stockage":"Tri rapide",12+tabW,28,tabW-2,()->{if(quickTriage)leaveQuickTriage();else openQuickSort();});')
# Folder opening should show its contents without the prior quick preset.
swap('organizing=false;folderAdvanced=false;advanced=false;\n        apply(true);rebuildWidgets();',
     'organizing=false;folderAdvanced=false;advanced=false;quickTriage=false;\n        apply(true);rebuildWidgets();')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc34','0.1.0-rc35'))
print('NEXUS RC35: inline IV presets, page selection, direct folder assignment and normal-toolbar fallback')
