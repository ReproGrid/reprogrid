"""Render the current-priority map calculated by the independent network and limiter model."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, LinearSegmentedColormap
from matplotlib.patches import Patch
import numpy as np


def render(spec, data, dest):
    with np.load(data,allow_pickle=False) as traces:
        scr, phase, width = [traces[k] for k in spec['trace_names']]
    assert width.shape == (len(phase),len(scr))
    degrees = np.degrees(phase)
    teal, purple, ink = '#8bc3b6','#dcd8eb','#18392f'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'text.color':ink,'axes.labelcolor':ink,
                         'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#788e85','axes.linewidth':.7,
                         'xtick.color':'#43564e','ytick.color':'#43564e','xtick.labelsize':9.5,'ytick.labelsize':9.5})
    fig=plt.figure(figsize=(9.4,7.9),facecolor='#fcfdfb',layout='constrained')
    fig.set_constrained_layout_pads(w_pad=.18,h_pad=.13)
    grid=fig.add_gridspec(3,2,height_ratios=(.22,1,.63),width_ratios=(1,.03))
    header=fig.add_subplot(grid[0,:]);header.axis('off')
    header.text(0,.8,'Recovery regions under priority current limiting',fontsize=17.5,fontweight='bold',transform=header.transAxes)
    header.text(0,.18,f"Independent network model   ·   X/R = {spec['x_over_r']:g}   ·   {len(scr)} × {len(degrees)} computed operating points",color='#4f685d',fontsize=10.2,transform=header.transAxes)
    ax=fig.add_subplot(grid[1,0]);cb=fig.add_subplot(grid[1,1])
    ax.pcolormesh(scr,degrees,np.ma.masked_where(width>=0,width),cmap=ListedColormap([purple,teal]),vmin=-2,vmax=-1,shading='nearest',rasterized=True)
    cmap=LinearSegmentedColormap.from_list('interval_width',['#fff1bc','#f8b074','#e2774e','#b24444','#742a4b','#47213d'])
    mesh=ax.pcolormesh(scr,degrees,np.ma.masked_where(width<0,width),cmap=cmap,vmin=0,vmax=2.4,shading='nearest',rasterized=True)
    colorbar=fig.colorbar(mesh,cax=cb,ticks=[0,.6,1.2,1.8,2.4]);colorbar.set_label('Overlap width (rad)')
    ax.set(ylabel='Current-priority angle (°)',xlabel='Short-circuit ratio',xlim=[scr.min(),scr.max()],ylim=[degrees.min(),degrees.max()],yticks=[-90,-75,-60,-45,-30,-15,0])
    ax.legend(handles=[Patch(facecolor=purple,label='No exit angle'),Patch(facecolor=teal,label='Non-oscillatory exit exists')],loc='upper center',bbox_to_anchor=(.5,-.19),ncols=2,frameon=False,fontsize=9.4,handlelength=1.5)
    cut=fig.add_subplot(grid[2,0]); colors=['#166e65','#ac5726','#555a95']
    for request,color,style in zip(spec['profile_angles_deg'],colors,['-','--','-.']):
        i=int(np.argmin(np.abs(degrees-request)))
        # No overlap is zero in the normal region. Leave an actual gap where no exit exists.
        profile=np.where(width[i]==-2,np.nan,np.maximum(width[i],0))
        cut.plot(scr,profile,label=f'{degrees[i]:.1f}°',color=color,linestyle=style,lw=2)
    cut.set(xlabel='Short-circuit ratio',ylabel='Overlap width (rad)',xlim=[scr.min(),scr.max()],ylim=[-.09,2.5],yticks=[0,.6,1.2,1.8,2.4])
    cut.grid(color='#c7d6d0',lw=.65,alpha=.72);cut.set_axisbelow(True)
    cut.legend(loc='upper left',ncols=3,frameon=False,title='Current-priority angle',alignment='left',fontsize=9.4,title_fontsize=9)
    dest.parent.mkdir(parents=True,exist_ok=True);fig.savefig(dest,dpi=150,metadata={'Software':'ReproGrid'});plt.close(fig)


if __name__=='__main__':
    here=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=here.parent/'results/numerical_traces.npz')
    parser.add_argument('--spec',type=Path,default=here/'result_figure.json')
    parser.add_argument('--out',type=Path,default=here.parent/'figures/result.png')
    args=parser.parse_args();render(json.loads(args.spec.read_text()),args.data,args.out)
