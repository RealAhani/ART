import os
import maya.cmds as cmd

def importMayaScript():
    import sys 
    path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','src')
    print(path)
    sys.path.append(path)
importMayaScript()
import Utility as ut
reload(ut)

def Fk_Setup(fk_jnts=[],ctl='',scale=0,target='',chain_together=True):
    ut.Array_check1D(fk_jnts,func_name='Fk_Setup')
    Ctl_Gp=[]
    Ctls=[]
    # cmd.delete(all=1,ch=1)
#create gp for each jnt
    gp_suffix= "_FK_Ctl_Gp"
    ctl_suffix="_FK_Ctl"
    for jnt in fk_jnts:
        Ctls.append(jnt+ctl_suffix)
        Ctl_Gp.append(jnt+gp_suffix)
    ctl=cmd.rename(ctl,Ctls[0])
    cmd.group(ctl,a=1,n=Ctl_Gp[0],w=1)
    for i in range(len(fk_jnts)-1):
        newchain=cmd.duplicate(Ctl_Gp[0],rc=1,n=Ctl_Gp[i+1])
        cmd.rename(newchain[1],Ctls[i+1])
    for index,gp in enumerate(Ctl_Gp):
        ut.Move_obj(gp,fk_jnts[index])
#parenting the ctls together
    if chain_together:
        child =None
        for i,Ch in enumerate(Ctl_Gp):
            if i==0:
                child=cmd.listRelatives(Ch,c=1)
            else:
                cmd.parent(Ch,child)
                child=cmd.listRelatives(Ch,c=1)
        # cmd.delete(all=1,ch=1)
#creating the parent constraint for fk jnts
    for i,jnt in enumerate(fk_jnts):
        cmd.parentConstraint(Ctls[i],jnt,mo=1)
        cmd.setAttr('%s.rotateOrder'%(Ctls[i]),cmd.getAttr('%s.rotateOrder'%(jnt)))
        if scale:
            cmd.scaleConstraint(Ctls[i],jnt,mo=1)
            ut.Lock_Hide(Ctls[i],visibility=1)
        else:
            ut.Lock_Hide(Ctls[i],scale=1,visibility=1)
#clean up hirarcht
    master_gp=cmd.group(w=1,em=1,n=target+'_FK_Gp')
    cmd.parent(Ctl_Gp[0],master_gp)
    jnt_gp=cmd.group(w=1,em=1,n=target+'_Jnt_Gp')
    cmd.parent(fk_jnts[0],jnt_gp)
    cmd.parent(jnt_gp,master_gp)
    return [master_gp,Ctl_Gp]