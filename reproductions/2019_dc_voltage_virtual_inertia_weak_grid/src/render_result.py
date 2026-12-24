"""Plot loop spectra and a 301-point current sensitivity sweep from the numerical package."""
import json
from pathlib import Path
import argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

def render(spec,npz,dest):
    ink='#102944';grey='#455e78';green='#00786e';blue='#245bc8';amber='#b35316'
    plt.rcParams.update({'font.size':11.5,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,
        'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':grey,'ytick.color':grey,
        'xtick.major.size':0,'ytick.major.size':0,'axes.labelcolor':grey,'text.color':ink})
    with np.load(npz,allow_pickle=False) as buf:
        spectra=[buf['bode'],buf['phase']]
        sweep=buf['current_sweep']
    fig=plt.figure(figsize=(14,8.45),facecolor='#f6f9fc')
    txt=fig.text
    txt(.055,.927,spec['title'],fontsize=25,weight='bold')
    txt(.055,.88,spec['subtitle'],fontsize=14,color=grey)
    txt(.947,.936,'REPROGRID    /    MODEL CHECK',color=green,weight='bold',ha='right')
    txt(.947,.888,spec['doi'],ha='right',color=grey)
    for y in [.845,.086]:fig.add_artist(Line2D([.055,.945],[y,y],color='#c3d1df',lw=1))
    txt(.056,.79,'Voltage loop at zero current',fontsize=16,weight='bold')
    txt(.535,.79,'With PLL compensation',fontsize=16,weight='bold')
    for j,(color,style,name,xx) in enumerate(zip([grey,amber,green],['--','-.','-'],['No inertia','Conventional','Modified'],[.062,.199,.36])):
        fig.add_artist(Line2D([xx,xx+.025],[.744,.744],lw=2.2,color=color,linestyle=style))
        txt(xx+.033,.738,name,color=color,fontsize=10.7,weight='bold')
    txt(.535,.738,'Shading shows the original joint test on each axis.',fontsize=11.5,color=grey)
    for j in [0,1]:
        y=[.501,.196][j]
        a=fig.add_axes([.108,y,.347,.193]);b=fig.add_axes([.593,y,.337,.193])
        for ax in [a,b]:
            ax.set_axisbelow(True);ax.grid(color='#dfe7ee',lw=.75);ax.tick_params(pad=6,labelsize=10.5)
        r=spectra[j]
        for i,(color,style)in enumerate(zip([grey,amber,green],['--','-.','-'])):
            a.semilogx(r[:,0],r[:,i+1],color=color,lw=2.4,ls=style)
        a.set(xlim=(10,10000),ylabel=['Loop gain (dB)','Phase (degrees)'][j])
        if j==0:a.set_ylim(-125,43)
        a.axhline([0,-180][j],lw=1,c='#90a7bc')
        if j:a.set_xlabel('Frequency (Hz)',labelpad=6)
        b.set(xlim=(-4.55,4.55),xticks=np.arange(-4,5,2),ylabel=['Gain margin (dB)','Phase margin (degrees)'][j])
        ref=[4.35,34.1][j];width=[.2,1.][j]
        b.axhspan(ref-width,ref+width,facecolor='#d3e6fb',alpha=.8)
        b.axhline(ref,c=blue,lw=1.1,ls='--')
        b.plot(sweep[:,0],sweep[:,j+1],lw=2.65,color=green)
        b.set_ylim([(3.38,5.26),(26.3,41.2)][j])
        for idx,xy in zip([0,150,-1],[(9,-27),(10,13),(-10,22)]):
            x,v=sweep[idx,[0,j+1]]
            b.scatter(x,v,facecolor='white',edgecolor=green,lw=2,s=66,zorder=6)
            b.annotate(f'{v:.3f}',(x,v),xytext=xy,textcoords='offset points',color=green,weight='bold',ha='right'if idx==-1 else 'left',fontsize=11.3)
        b.text(.046,.20,'Fig. 14    '+['4.35 dB','34.1°'][j],color=blue,weight='bold',transform=b.transAxes)
        if j:b.set_xlabel('Current coefficient (A)',labelpad=6)
    txt(.055,.039,'Zero current meets both numerical limits. The two rated-current signs fall outside them. The current used for Fig. 14 remains unconfirmed.',fontsize=11.5,color=grey)
    dest.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(dest,dpi=150,metadata={'Software':'ReproGrid'});plt.close(fig)
if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=root/'results/numerical_traces.npz')
    p.add_argument('--spec',type=Path,default=root/'src/result_figure.json')
    p.add_argument('--out',type=Path,default=root/'figures/result.png')
    args=p.parse_args()
    render(json.loads(args.spec.read_text()),args.data,args.out)
