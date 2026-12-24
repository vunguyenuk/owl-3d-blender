# Cu ninja: luoi kiem bat sang. Chi doi chat lieu va phap tuyen luoi kiem.
import bpy,os,shutil
import numpy as np
SW={s:{k:np.array(v) for k,v in d.items()} for s,d in {'T': {'guard': [0.21784496356250727, 0.47549678309132737, 0.7388907999757569], 'blade': [-0.7031621254385233, -0.16759549393386897, -0.6909954961950484], 'flat': [-0.11953756132454896, 0.9858558466698175, -0.11746923435315822], 'edge': [-0.700909264299851, -0.0, 0.7132504491541817]}, 'P': {'guard': [-0.21784496356250727, 0.4132243676732583, 0.7388907999757569], 'blade': [0.7031621254385233, -0.16759549393386897, -0.6909954961950484], 'flat': [0.11953756132454896, 0.9858558466698175, -0.11746923435315822], 'edge': [-0.700909264299851, -0.0, -0.7132504491541817]}}.items()}
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def cong(v,n,sd,mask,goc=62):
    """v,n: (F,3,3) goc mat; mask: mat thep. Phap tuyen xoe deu theo be ngang luoi"""
    k=SW[sd];b=nz(k['blade']);fl=nz(k['flat']-b*(k['flat']@b));e=np.cross(b,fl)
    m=n.copy();x=v@e;t=v@b;tb=np.round(t/.02).astype(int);sel=np.repeat(mask[:,None],3,1)
    # be ngang tai moi doan (luoi hoi cong)
    c=v[mask].reshape(-1,3);o=np.argsort(c@b);T=(c@b)[o];X=(c@e)[o];q=np.linspace(T[0],T[-1],24);lo=np.array([X[np.abs(T-a)<.05].min() for a in q]);hi=np.array([X[np.abs(T-a)<.05].max() for a in q])
    L=np.interp(t,q,lo);H=np.interp(t,q,hi);u=np.clip((x-(L+H)/2)/((H-L)/2+1e-9),-1,1);fn=nz(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]));s=np.sign(fn@fl)[:,None];ben=np.abs(fn@fl)>.35
    th=np.radians(goc)*u;y=(fl*s[...,None])*np.cos(th)[...,None]+e*np.sin(th)[...,None];ok=mask&ben;m[ok]=y[ok];return nz(m),ok
lin=lambda c:tuple(((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)
TH={'NJ_thep_luoi':((198,209,226),.14,.65),'NJ_thep_mep':((250,252,255),.12,.15),'NJ_thep_song':((138,153,182),.2,.7)}
def dai(v,sd):
    k=SW[sd];b=nz(k['blade']);fl=nz(k['flat']-b*(k['flat']@b));e=np.cross(b,fl);s=np.sign(nz(k['edge'])@e)
    return ((v-k['guard'])@e)*s     # duong = phia luoi sac
def loai(v,sd,ten):
    x=dai(v.astype(float),sd).mean(1);return ['NJ_thep_mep' if a=='NJ_thep_luoi' and q>.0083 else 'NJ_thep_song' if a=='NJ_thep_luoi' and q<-.0083 else a for a,q in zip(ten,x)]

P='/Users/vunguyen/Desktop/green-owl-with-outfit.blend'
def vl(n):
    m=bpy.data.materials.get(n)
    if m is None: m=bpy.data.materials['NJ_thep_luoi'].copy();m.name=n
    p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');c,r,me=TH[n]
    p.inputs['Base Color'].default_value=lin(c)+(1,);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=me;m.diffuse_color=lin(c)+(1,);return m
def lam():
    mo=bpy.data.filepath
    if mo!=P:
        if bpy.data.is_dirty: raise RuntimeError('file khac dang mo chua luu: '+mo)
        bpy.ops.wm.open_mainfile(filepath=P)
    O=bpy.data.objects
    if bpy.data.materials.get('NJ_thep_mep'): raise RuntimeError('da sua roi')
    for sd in 'TP':
        o=O['Luoi_kiem_'+sd];me=o.data;v=np.array([x.co[:] for x in me.vertices],float);ten=[m.name for m in me.materials]
        me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);L=np.array([t.loops[:] for t in me.loop_triangles]);pi=np.array([t.polygon_index for t in me.loop_triangles]);tm=[ten[me.polygons[i].material_index] for i in pi]
        tv=v[T];fn=nz(np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0]));N,ok=cong(tv,np.repeat(fn[:,None],3,1),sd,np.array([a=='NJ_thep_luoi' for a in tm]),42)
        ln=np.zeros((len(me.loops),3))
        for t in range(len(T)):
            for c in range(3): ln[L[t,c]]=N[t,c]
        for n in('NJ_thep_mep','NJ_thep_song'): me.materials.append(vl(n))
        ix={m.name:i for i,m in enumerate(me.materials)}
        for p in me.polygons:
            if ten[p.material_index]=='NJ_thep_luoi':
                # trung binh theo cac tam giac cua mat
                p.material_index=ix[loai(np.array([v[list(p.vertices)]]),sd,['NJ_thep_luoi'])[0]]
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        if hasattr(me,'use_auto_smooth'): me.use_auto_smooth=True
        me.normals_split_custom_set([tuple(x) for x in ln]);me.update()
    vl('NJ_thep_luoi')
    bpy.ops.wm.save_mainfile(filepath=P)
def run():
    try: lam();print('KQ: DA LUU',bpy.data.filepath)
    except Exception as e:
        open(os.path.dirname(P)+'/cu_ninja_loi.txt','w').write(repr(e));print('KQ LOI',repr(e))
    return None
bpy.app.timers.register(run,first_interval=1.0,persistent=True)
print('KQ: dang chay')
