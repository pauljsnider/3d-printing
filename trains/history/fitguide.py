from qa import *
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
fig=plt.figure(figsize=(10,7.6),facecolor='#f8f7f3')
dark='#182f43';blue='#115ba3';red='#bd4126'
def text(x,y,s,size=12,b=False):
 fig.text(x,y,s,color=dark,fontsize=size,fontweight='bold' if b else 'regular')
def panel(pos,x,y):
 ax=fig.add_axes(pos);ax.set_xlim(*x);ax.set_ylim(*y);ax.set_aspect('equal');ax.axis('off');return ax
def section(ax,b,z,color):
 for p in lines(b,2,z,.01):ax.fill(*p.T,color=color,lw=.35)
text(.055,.935,'Will & Max   /   Assembly fit',21,True)
text(.055,.865,'1    Connect the train',15,True)
text(.055,.825,'Top view through the sockets. Face the narrow raised ridge up on both pieces.',11)
ax=panel([.05,.516,.9,.29],[-9,23.33],[-5.9,5.9])
section(ax,move(R,-68.861,0,0),10.2,'#a8b9c7')
section(ax,move(upright(W[0],13.310814,16.125),70.125+14.33,0,0),10.2,'#a8b9c7')
section(ax,move(rot(fork,180),3.04,0,0),1.43,blue)
section(ax,move(stud,11.29,0,0),1.43,red)
text(.085,.665,'Engine\nrear',12,True);text(.84,.665,'Flatcar\nend',12,True)
text(.055,.475,'Seat the winged ends in the sockets. The fork surrounds the hexagonal head.',11)
text(.055,.44,'Blue and red distinguish the two parts here. Both coupler pieces print in black.',10)
text(.055,.372,'2    Seat the name',15,True)
text(.055,.329,'View from above. The two slots sit toward one edge of the deck, behind the letters.',11)
ax=panel([.05,.097,.9,.214],[-70,70],[-16.5,16.5])
ax.fill_between([-66.375,66.375],-16.125,16.125,color='#c8d4db')
ax.add_patch(plt.Rectangle((-62,-9.2),124,18.4,fc='#ecf4fc',ec=blue,lw=1.2))
for x in [-23,23]:
 ax.add_patch(plt.Rectangle((x-2.4,6.225),4.8,3.5,fc=dark))
 ax.plot([x,x],[10.6,14],color=dark,lw=.8)
ax.annotate('',xy=(-23,12.4),xytext=(23,12.4),arrowprops=dict(arrowstyle='<->',color=dark))
ax.text(0,12.4,'46 mm',ha='center',va='center',color=dark,bbox=dict(facecolor='#c8d4db',edgecolor='none',pad=1))
ax.text(0,-1,'W I L L   /   M A X',ha='center',va='center',color=blue,weight='bold',size=14)
ax.text(0,-12.5,'READ FROM THIS SIDE',ha='center',va='center',color=dark,weight='bold',size=9)
text(.055,.045,'Support the deck. Press on the base above each tab. Stop if either tab binds.',11)
fig.savefig('Fit-guide.png',dpi=165)
