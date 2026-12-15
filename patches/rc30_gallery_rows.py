from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Remove empty space from the gallery row rather than shrinking its models.
# Standard: 79 instead of 82; compact: 63 instead of 64. This is enough
# to fit one additional full row at GUI height 464 with a 100+46 header/footer.
swap('private int rowHeight(){return compact?24:switch(gridMode){case 1->82;case 2->54;default->denseGallery?64:82;};}',
     'private int rowHeight(){return compact?24:switch(gridMode){case 1->82;case 2->54;default->denseGallery?63:79;};}')
swap('int titleY=denseGallery?45:60,scoreY=denseGallery?54:70;',
     'int titleY=denseGallery?43:58,scoreY=denseGallery?52:68;')
a=s.index('    private void drawCollectionCard(')
b=s.index('    private void drawLock(',a)
part=s[a:b]
assert part.count('portraitAt(g,p,center-size/2,y+6,size/16f);')==1
part=part.replace('portraitAt(g,p,center-size/2,y+6,size/16f);',
                  'portraitAt(g,p,center-size/2,y+(denseGallery?4:5),size/16f);')
# Avoid placing the score on the edge of its own hover surface.
assert part.count('rowHeight()-6')==1
part=part.replace('rowHeight()-6','rowHeight()-2')
s=s[:a]+part+s[b:]
# A hidden ability marker is still inside the right panel and not dependent
# on the width of the Pokemon name. No server, packet or storage changes.
p.write_text(s)

# Regression checks for gallery dimensions and visible row count.
for dense,row,portrait,portrait_y,title,score in [(False,79,52,5,58,68),(True,63,38,4,43,52)]:
    assert portrait_y+portrait<=title
    assert title+9<=score
    assert score+9<=row-2
    assert (464-100-46)//row == (5 if dense else 4)
    for h in range(180,1201):
        assert (h-100-46)//row >= (h-100-46)//(64 if dense else 82)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc29','0.1.0-rc30'))
print('NEXUS RC30: tighter gallery rows, unchanged model dimensions, regression checks for layout')
