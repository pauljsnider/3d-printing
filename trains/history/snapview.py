from snaps import *
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,2,figsize=(10,4.7),facecolor='#faf8f3')
for ax,lift,label in zip(axes,[6,0],['Align and press','Seated under the deck']):
 ax.set_aspect('equal');ax.set_xlim(-6,6);ax.set_ylim(-6.2,11);ax.axis('off')
 ax.set_title(label,fontsize=15,color='#192c42',weight='bold')
 for item,off,col in [(deck,0,'#526880'),(test,lift,'#1865cb')]:
  for p in item.section([0,0,1],[0,0,24.025]).discrete:
   ax.fill(p[:,0]-23,-p[:,1]-11.811+off,color=col,lw=0)
 if lift:ax.annotate('',(0,-1.8),(0,1.2),arrowprops=dict(arrowstyle='-|>',lw=2,color='#25364a',mutation_scale=18))
fig.text(.5,.025,'One of two tabs per name   •   Deck shown in gray for clarity',ha='center',color='#526880',fontsize=11)
plt.savefig('Snap-fit.png',dpi=145,bbox_inches='tight',pad_inches=.2)
