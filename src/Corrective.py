import maya.cmds as cmd
import os
def importMayaScript():
    import sys 
    path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','src')
    print(path)
    sys.path.append(path)
importMayaScript()
import Utility as ut
reload(ut)

def Create_Corrective(main_jnts=[],Corrective_names=[],corrective_locators=[],jnt_forward_axis='x',jnt_up_axis='y',x_multi=0.0,z_multi=0.0,x_vec=0.0,z_vec=0.0,ctl='',Full_Control=False,target=''):
    if(Full_Control):
        if ctl=='':
            ctl=cmd.circle(r=0.5,n=main_jnts[1]+'_Corrective_Ctl')[0]
            ctl_gp=cmd.group(n=ctl+'_Gp')
            cmd.group
        for i in range(3):
            ut.Make_Attribute(ctl=ctl,Attr_name=Corrective_names[i]+'_'+target,min=-900,max=900,def_vall=0)
    jnts= ut.Create_Joints(Locators_List=corrective_locators,Name_List=Corrective_names,prefix=target[0]+'_',suffix='_Corrective_Jnt')
    ut.Joint_Orienting(forward_axis=jnt_forward_axis,world_up_axis=jnt_up_axis,jnts=jnts,based_on_object=1,parenting=True)
    master_gp=cmd.group(n=target+'_Corrective_Gp',w=1,em=1)
    jnts_gp=cmd.group(n=target+'_Corrective_Jnts_Gp',w=1,em=1)
    cmd.parent(jnts_gp,master_gp)
    ut.Move_obj(master_gp ,destinatin=jnts[1])
    cmd.parent(jnts[0],jnts_gp)
    ut.Move_obj(ctl_gp,jnts[1])
    cmd.parent(ctl_gp,master_gp)
    cmd.delete(corrective_locators)
    locs=ut.Create_Locator_From_Selected_Object(obj_list=[jnts[1],jnts[2]],name=target+'_Corrective_Loc')
    cmd.parent(locs[1],locs[0])
    cmd.parent(locs[0],master_gp)
    for loc in locs:
        cmd.parentConstraint(main_jnts[0],main_jnts[1],loc,mo=1,sr=['x','y','z'])
    cmd.orientConstraint(main_jnts[1],jnts[1],mo=0)
    node_vec_1=cmd.createNode('vectorProduct',n=target+'_VP')
    cmd.connectAttr('%s.t'%(locs[0]),'%s.input1'%(node_vec_1))
    cmd.connectAttr('%s.t'%(locs[1]),'%s.input2'%(node_vec_1))
    node_vec_2=cmd.createNode('vectorProduct',n=target+'_VP')
    cmd.connectAttr('%s.t'%(locs[1]),'%s.input2'%(node_vec_2))

    d_node=cmd.createNode('multiplyDivide',n=target+"_D")
    cmd.setAttr('%s.operation'%d_node,2)
    cmd.connectAttr('%s.output'%(node_vec_1),'%s.input1'%(d_node))
    cmd.connectAttr('%s.output'%(node_vec_2),'%s.input2'%(d_node))
    
    m_node=cmd.createNode('multiplyDivide',n=target+"_M")
    cmd.setAttr('%s.input2X'%m_node,x_multi)
    cmd.setAttr('%s.input2Z'%m_node,z_multi)

    cmd.connectAttr('%s.output'%(d_node),'%s.input1'%(m_node))
    cmd.connectAttr('%s.output'%(m_node),'%s.t'%(jnts_gp))
    

select=cmd.ls(sl=1)
Create_Corrective(main_jnts=['L_Shoulder_Jnt','L_Elbow_Jnt'],Corrective_names=['upper_elbow','mid_elbow','lower_elbow'],corrective_locators=[select[0],select[1],select[2]],
                  jnt_forward_axis='X',jnt_up_axis='Z',x_multi=1.0,z_multi=1.0,x_vec=0.0,z_vec=0.0,ctl='',Full_Control=True,target='L_Arm')