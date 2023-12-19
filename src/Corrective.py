import maya.cmds as cmd
import os
def importMayaScript():
    import sys 
    path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','src')
    print(path)
    sys.path.append(path)

importMayaScript()

import Utility as ut
import Joint as jc1
import Locator as ltc1

reload(ut)
reload(jc1)
reload(ltc1)

######if the full control is true you should give ctl in second turn from last run and skip axis gimbal lock in lower case e.g x y z and this is for not popping the rotation
def Create_Corrective(main_jnts=[],Corrective_names=[],corrective_locators=[],jnt_forward_axis='x',jnt_up_axis='y',x_multi=0.0,z_multi=0.0,x_vec=0.0,z_vec=0.0,ctl='',Full_Control=False,target='',skip_axis_gimbal_lock=['']):
    master_gp=cmd.group(n=target+'_Corrective_Gp',w=1,em=1)
    jnts= jc1.Create_Joints(Locators_List=corrective_locators,Name_List=Corrective_names,prefix=target+'_',suffix='_Corrective_Jnt')
    jc1.Joint_Orienting(forward_axis=jnt_forward_axis,world_up_axis=jnt_up_axis,jnts=jnts,based_on_object=1,parenting=True)
    jnts_gp=cmd.group(n=target+'_Corrective_Jnts_Gp',w=1,em=1)
    cmd.parent(jnts_gp,master_gp)
    ut.Move_obj(master_gp ,destinatin=jnts[1])
    cmd.parent(jnts[0],jnts_gp)
    if(Full_Control):
        if ctl=='':
            ctl=cmd.circle(r=0.5,n=main_jnts[1]+'_Corrective_Ctl')[0]
            ctl_gp=cmd.group(n=ctl+'_Gp')
            cmd.parent(ctl_gp,master_gp)
            ut.Move_obj(ctl_gp,jnts[1])
    locs=ltc1.Create_Locator_From_Selected_Object(obj_list=[jnts[1],jnts[2]],name=target+'_Corrective_Loc')
    cmd.parent(locs[1],locs[0])
    cmd.parent(locs[0],master_gp)
    for loc in locs:
        cmd.parentConstraint(main_jnts[0],main_jnts[1],loc,mo=1,sr=['x','y','z'])
    cmd.orientConstraint(main_jnts[1],jnts[1],mo=0)
    node_vec_1=cmd.createNode('vectorProduct',n=target+'_VP')
    cmd.connectAttr('%s.t'%(locs[0]),'%s.input1'%(node_vec_1))
    cmd.connectAttr('%s.t'%(locs[1]),'%s.input2'%(node_vec_1))
    node_vec_2=cmd.createNode('vectorProduct',n=target+'_VP')
    cmd.setAttr('%s.input1X'%node_vec_2,x_vec)
    cmd.setAttr('%s.input1Z'%node_vec_2,z_vec)
    cmd.connectAttr('%s.t'%(locs[1]),'%s.input2'%(node_vec_2))
    d_node=cmd.createNode('multiplyDivide',n=target+"_D")
    cmd.setAttr('%s.operation'%d_node,2)
    cmd.connectAttr('%s.output'%(node_vec_1),'%s.input1'%(d_node))
    cmd.connectAttr('%s.output'%(node_vec_2),'%s.input2'%(d_node))
    m_node=cmd.createNode('multiplyDivide',n=target+"_M")
    cmd.setAttr('%s.input2X'%m_node,x_multi)
    cmd.setAttr('%s.input2Y'%m_node,0)
    cmd.setAttr('%s.input2Z'%m_node,z_multi)
    cmd.connectAttr('%s.output'%(d_node),'%s.input1'%(m_node))
    cmd.connectAttr('%s.output'%(m_node),'%s.t'%(jnts_gp))
    ltc1.Hide_Locators(locs=locs)
    cmd.parentConstraint(main_jnts[0],master_gp,mo=1)
    ut.Lock_Hide(ctlname=ctl,translate=1,rotate=1,scale=1,visibility=1)
    
    ut.Make_Attribute(ctl=ctl,Attr_name=target+'_X_Multi',min=-900,max=900,def_vall=0)
    cmd.connectAttr('%s.%s'%(ctl,target+'_X_Multi'),'%s.input2X'%m_node)
    cmd.setAttr('%s.%s'%(ctl,target+'_X_Multi'),x_multi)

    ut.Make_Attribute(ctl=ctl,Attr_name=target+'_Z_Multi',min=-900,max=900,def_vall=0)
    cmd.connectAttr('%s.%s'%(ctl,target+'_Z_Multi'),'%s.input2Z'%m_node)
    cmd.setAttr('%s.%s'%(ctl,target+'_Z_Multi'),z_multi)

    ut.Make_Attribute(ctl=ctl,Attr_name=target+'_X_Vec',min=-900,max=900,def_vall=0)
    cmd.connectAttr('%s.%s'%(ctl,target+'_X_Vec'),'%s.input1X'%node_vec_2)
    cmd.setAttr('%s.%s'%(ctl,target+'_X_Vec'),x_vec)
    
    ut.Make_Attribute(ctl=ctl,Attr_name=target+'_Z_Vec',min=-900,max=900,def_vall=0)
    cmd.connectAttr('%s.%s'%(ctl,target+'_Z_Vec'),'%s.input1Z'%node_vec_2)
    cmd.setAttr('%s.%s'%(ctl,target+'_Z_Vec'),z_vec)
    ut.Hide_Joints(jnts=jnts)
    jnt_Org=jc1.Create_Joints(Locators_List=corrective_locators,Name_List=Corrective_names,prefix=target+'_',suffix='_Org_Corrective_Jnt')
    if Full_Control:
        org_jnt_gp=cmd.group(n='%s_Org_Jnt_Gp'%target,w=1,em=1)
        cmd.parent(org_jnt_gp,master_gp)
        for i,jnt in enumerate(jnt_Org):
            t_gp=cmd.group(n='%s_Translate_Gp'%jnt,w=1,em=1)
            cmd.parent(t_gp,org_jnt_gp)
            r_gp=cmd.group(n='%s_Rotate_Gp'%jnt,w=1,em=1)
            cmd.parent(r_gp,t_gp)
            cmd.parent(jnt,r_gp)
            cmd.setAttr('%s.ty'%jnt,0)
            cmd.setAttr('%s.tz'%jnt,0)
            cmd.pointConstraint(jnts[i],t_gp,mo=0)
            cmd.aimConstraint('locator38',r_gp,mo=0,aim=ut.Letter_To_Axis(ut.Negate_Axis(jnt_forward_axis)),u=ut.Letter_To_Axis(jnt_up_axis), wut='objectrotation',wuo='locator38',sk=['x'])
            attr_name=ut.Make_Attribute(ctl=ctl,Attr_name=Corrective_names[i],min=-900,max=900,def_vall=0)
            cmd.connectAttr('%s.%s'%(ctl,attr_name),'%s.tx'%(jnt))
    else:
        org_jnt_gp=cmd.group(n='%s_Org_Jnt_Gp'%target,w=1,em=1)
        cmd.parent(org_jnt_gp,master_gp)
        for i,jnt in enumerate(jnt_Org):
            cmd.parentConstraint(jnts[i],jnt,mo=0)
            cmd.parent(jnt,org_jnt_gp)
    cmd.delete(corrective_locators)



# select=cmd.ls(sl=1)
# Create_Corrective(main_jnts=['L_Shoulder_Jnt','L_Elbow_Jnt'],Corrective_names=['upper_elbow','mid_elbow','lower_elbow'],corrective_locators=[select[0],select[1],select[2]],
#                   jnt_forward_axis='X',jnt_up_axis='Z',x_multi=1.5,z_multi=0.5,x_vec=2.0,z_vec=0.5,ctl='',Full_Control=True,target='L_Arm_back')

# Create_Corrective(main_jnts=['L_Shoulder_Jnt','L_Elbow_Jnt'],Corrective_names=['upper_elbow','mid_elbow','lower_elbow'],corrective_locators=[select[3],select[4],select[5]],
#                   jnt_forward_axis='X',jnt_up_axis='Z',x_multi=1.5,z_multi=0.5,x_vec=2.0,z_vec=0.5,ctl='L_Elbow_Jnt_Corrective_Ctl',Full_Control=True,target='L_Arm_front')


select=cmd.ls(sl=1)
Create_Corrective(main_jnts=['L_Elbow_Jnt','L_Hand_Jnt'],Corrective_names=['upper_wrist','mid_wrist','lower_wrist'],corrective_locators=[select[0],select[1],select[2]],
                  jnt_forward_axis='X',jnt_up_axis='Z',x_multi=1.5,z_multi=0.5,x_vec=2.0,z_vec=0.5,ctl='',Full_Control=True,target='L_wrist_front')

select=cmd.ls(sl=1)
Create_Corrective(main_jnts=['L_Elbow_Jnt','L_Hand_Jnt'],Corrective_names=['upper_wrist','mid_wrist','lower_wrist'],corrective_locators=[select[0],select[1],select[2]],
                  jnt_forward_axis='X',jnt_up_axis='Z',x_multi=1.5,z_multi=0.5,x_vec=2.0,z_vec=0.5,ctl='L_Hand_Jnt_Corrective_Ctl',Full_Control=True,target='L_wrist_back')
