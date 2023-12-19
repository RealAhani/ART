import os
import maya.cmds as cmd
import pymel.core as pm
def importMayaScript():
    import sys 
    path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','src')
    print(path)
    sys.path.append(path)

importMayaScript()

import Utility as ut

#give an array of locator and create jnt based on locator position
#out ---> array of jnts
def Create_Joints(Locators_List=[],Name_List=[],prefix='default',suffix='_Jnt'):
    ut.Array_check2D(Locators_List,Name_List,func_name="Create_Joints")
    jnts=[]
    if len(Locators_List)==len(Name_List):
        jnt_names=ut.Set_Naming_Convention(temp_name_array=Name_List,prefix=prefix,suffix=suffix)
        cmd.select(cl=1)
        for index,loc in enumerate(Locators_List):
            cmd.select(cl=1)
            jnt_pos = cmd.getAttr('%s.t' % (loc))[0]
            jnts.append(cmd.joint(n=Name_List[index], p=[jnt_pos[0], jnt_pos[1], jnt_pos[2]]))
    else:
        ut.Print_error("Create_Joints","Locator_List and Name_Lists lenght should be equal to each other")
    return jnts

# orient the joints
def Joint_Orienting(forward_axis='X',world_up_axis='Y',jnts=[],based_on_object=1,based_on_world=0,parenting=True):
    ut.Array_check1D(jnts,"Joint_Orienting")
    axis_matrix={'X':[1,0,0],
                 'Y':[0,1,0],
                 'Z':[0,0,1],
                 'nX':[-1,0,0],
                 'nY':[0,-1,0],
                 'nZ':[0,0,-1]}
    for index,jnt in enumerate(jnts):
        # cmd.setAttr('%s.displayLocalAxis' %(jnt),1)
        if index<(len(jnts)-1):
            # if you want to orient joints based on World Up Vector use blew line 
            if based_on_world==1:
                constraint = cmd.aimConstraint(jnts[index+1],jnt,mo=0,
                                               aim=axis_matrix[forward_axis],u=axis_matrix[world_up_axis],wu=[0,1,0],wut='scene')
                cmd.delete(constraint)
            # if you want to orient joints based on Object Up Vector use blew line 
            elif based_on_object==1:
                if index==0:
                    constraint = cmd.aimConstraint(jnts[index+1],jnt,mo=0,
                                                aim=axis_matrix[forward_axis],u=axis_matrix[world_up_axis],
                                                wut='object',wuo=jnts[-1])
                else:
                    i=0
                    constraint = cmd.aimConstraint(jnts[index+1],jnt,mo=0,
                                                aim=axis_matrix[forward_axis],u=axis_matrix[world_up_axis],
                                                wut='object',wuo=jnts[i])
                    i+=1
                cmd.delete(constraint)
        else:
            co=cmd.orientConstraint(jnts[index-1],jnt,mo=0)
            cmd.delete(co)
        cmd.makeIdentity(jnt,apply=1,r=1)
    #chian the child to parents
    if parenting:
        end=len(jnts) - 2
        for jnt in reversed(jnts):
            if not end<0:
                cmd.parent(jnt,jnts[end])
                end-=1
    #set Rotate order 
    if forward_axis=='X' and world_up_axis=='Z':
        for j in jnts:
            cmd.setAttr('%s.rotateOrder'%(j),4)

def Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chains(Orginal_chain=[],
                                                                transform_chain1=[],at_t_chain1=False,at_r_chain1=False, at_s_chain1=False,
                                                                transform_chain2=[],at_t_chain2=False,at_r_chain2=False,at_s_chain2=False,
                                                                transform_chain3=[],at_t_chain3=False,at_r_chain3=False,at_s_chain3=False):
    if len(transform_chain1)!=0:
        if(at_t_chain1):
            for i,tr in enumerate(transform_chain1): 
                cmd.pointConstraint(tr,Orginal_chain[i],mo=0)
        if(at_r_chain1):
            for i,tr in enumerate(transform_chain1): 
                cmd.orientConstraint(tr,Orginal_chain[i],mo=0)
        if(at_s_chain1):
            for i,tr in enumerate(transform_chain1): 
                cmd.scaleConstraint(tr,Orginal_chain[i],mo=0)
    if len(transform_chain2)!=0:
        if(at_t_chain2):
            for i,tr in enumerate(transform_chain2): 
                cmd.pointConstraint(tr,Orginal_chain[i],mo=0)
        if(at_r_chain2):
            for i,tr in enumerate(transform_chain2): 
                cmd.orientConstraint(tr,Orginal_chain[i],mo=0)
        if(at_s_chain2):
            for i,tr in enumerate(transform_chain2): 
                cmd.scaleConstraint(tr,Orginal_chain[i],mo=0)
    if len(transform_chain3)!=0: 
        if(at_t_chain3):
            for i,tr in enumerate(transform_chain3): 
                cmd.pointConstraint(tr,Orginal_chain[i],mo=0)
        if(at_r_chain3):
            for i,tr in enumerate(transform_chain3): 
                cmd.orientConstraint(tr,Orginal_chain[i],mo=0)
        if(at_s_chain3):
            for i,tr in enumerate(transform_chain1): 
                cmd.scaleConstraint(tr,Orginal_chain[i],mo=0)

# duplicate the chain with correct new name
#out ---> array of new chain with new name
def Duplicate_Joints(jnts=[],suffix='_def'):
    ut.Array_check1D(jnts,func_name='Dublicate_Joints')
    new_joints=cmd.duplicate(jnts[0], rc=1)
    for i,jnt in enumerate(new_joints):
        temp_name=jnt.replace('_Jnt1',suffix)
        cmd.rename(jnt, temp_name)
        new_joints[i] = temp_name
    return new_joints

#mirror left side to right side based on YZ cordinate
#Axis are these 
# 1.YZ
# 2.XY
# 3.XZ 
#out ---> array of new chain with new name
def Miror_Joints(jnt='def',Behavoir=1,last_prefix='',new_prefix='',Axis='YZ'):
    cmd.select(cl=1)
    cmd.select(jnt)
    if Axis=='YZ':
        return cmd.mirrorJoint(mb=Behavoir,myz=1,sr=['L_','R_'])
    elif Axis=='XY':
        return cmd.mirrorJoint(mb=Behavoir,mxy=1,sr=['L_','R_'])
    elif Axis=='XZ':
        return cmd.mirrorJoint(mb=Behavoir,mxz=1,sr=['L_','R_'])


def Hide_Joints(jnts=[]):
    for jnt in jnts:
        cmd.setAttr('%s.drawStyle'%(jnt),2)

def Show_Joints(jnts=[]):
    for jnt in jnts:
        cmd.setAttr('%s.drawStyle'%(jnt),0)
