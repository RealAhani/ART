import os
import maya.cmds as cmd

def importMayaScript():
    import sys 
    path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','src')
    print(path)
    sys.path.append(path)

importMayaScript()

import Utility as ut
import Forward_Kinematic as fk
import Inverse_Kinematic as ik
import Ribbon as rb
import File_Manager as fm
import Curve as cv
import Joint as jc1
import Locator as ltc1

reload(ut)
reload(fk)
reload(ik)
reload(rb)
reload(fm)
reload(cv)
reload(jc1)

#ik handle 
#ik_type are these
# ikRPS
# ikSCS
def Start_Rig(name_array=[],locatorlist=[],forward_axis='',up_axis='',mirror_axis='',
            orient_obj=1,orient_world=0,ik_type='ikRPS',blender_name=''):
    selection=cmd.ls(sl=1)
    Locators=locatorlist
    ctls_ik1=[]
    ctls_ik2=[]
    just_ik=0
    if blender_name =='':
        just_ik=1
    fk_ctl1=''
    fk_ctl2=''
    blend_ctl1=''
    blend_ctl2=''
    ik_ctl1=''
    pv_ctl2=''
    pv_ctl1=''
    ik_ctl2=''
    #the order of selection is  if its ikRPS
    # 1.Locators 
    # 2.blender_ctl
    # 3.fk_ctl 
    # 4.ik_ctl 
    # 5.pv_ctl
    
    # else selectino is ikSCS
    # 1.Locators
    # 2.blender_ctl
    # 3.fk_ctl 
    # 4.ik_ctl 
    for i in range(len(selection)):
        is_Advance=False
        if ik_type=='ikRPS':
            is_Advance=True
            #last index of selection is pv_ctl
            if(i==(len(selection)-1)):
                pv_ctl1=cmd.duplicate(selection[i])
                pv_ctl2=cmd.duplicate(pv_ctl1)
                ik_ctl2=cmd.duplicate(ik_ctl1)
                ctls_ik1=[ik_ctl1,pv_ctl1]
                ctls_ik2=[ik_ctl2,pv_ctl2]
                if just_ik==0:
                    fk_ctl2=cmd.duplicate(fk_ctl1)
                    blend_ctl2=cmd.duplicate(blend_ctl1)
            elif(i==(len(selection)-2)):
                ik_ctl1=cmd.duplicate(selection[i])
            elif(i==(len(selection)-3) and just_ik==0):
                fk_ctl1=cmd.duplicate(selection[i])
            elif(i==(len(selection)-4) and just_ik==0):
                blend_ctl1=cmd.duplicate(selection[i])
            # else:
            #     Locators.append(selection[i])
        else:
            #last index of selection is pv_ctl
            if(i==(len(selection)-1)):
                ik_ctl2=cmd.duplicate(ik_ctl1)
                ctls_ik1=[ik_ctl1]
                ctls_ik2=[ik_ctl2]
                if just_ik==0:
                    fk_ctl1=cmd.duplicate(selection[i])
                    fk_ctl2=cmd.duplicate(fk_ctl1)
                    blend_ctl2=cmd.duplicate(blend_ctl1)
            elif(i==(len(selection)-2)):
                ik_ctl1=cmd.duplicate(selection[i])
            elif(i==(len(selection)-3) and just_ik==0):
                blend_ctl1=cmd.duplicate(selection[i])
            # else:
            #     Locators.append(selection[i])
    Name=name_array
    # cmd.delete(all=1,ch=1)
    L_Jnt=jc1.Create_Joints(Locators,Name,prefix='L_',suffix='_Jnt')

    jc1.Joint_Orienting(forward_axis=forward_axis,world_up_axis=up_axis,jnts=L_Jnt,based_on_object=orient_obj,based_on_world=orient_world)
    L_ik_jnt=jc1.Duplicate_Joints(L_Jnt,suffix="_ik_Jnt")
    if just_ik==0:
        L_fk_jnt=jc1.Duplicate_Joints(L_Jnt,suffix="_fk_Jnt")
    # cmd.delete(all=1,ch=1)
    R_Jnt=jc1.Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_ik_jnt=jc1.Miror_Joints(jnt=L_ik_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    if just_ik==0:
        R_fk_jnt=jc1.Miror_Joints(jnt=L_fk_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    # cmd.delete(all=1,ch=1)
    ################################################################
    l_target=L_Jnt[0][0]+'_'+blender_name
    r_target=R_Jnt[0][0]+'_'+blender_name
    ################################################################
    if just_ik==0:
        fk.Fk_Setup(fk_jnts=L_fk_jnt,ctl=fk_ctl1,target=l_target)
        # cmd.delete(all=1,ch=1)
        fk.Fk_Setup(fk_jnts=R_fk_jnt,ctl=fk_ctl2,target=r_target)
        # cmd.delete(all=1,ch=1)
    L_dummy_loc_pv=ik.Ik_Setup(ik_jnts=L_ik_jnt,ctl=ctls_ik1,ik_type=ik_type,target=l_target,start_ik=0,end_ik=-1,is_advance_ik=is_Advance)[1]
    # cmd.delete(all=1,ch=1)
    R_dummy_loc_pv=ik.Ik_Setup(ik_jnts=R_ik_jnt,ctl=ctls_ik2,ik_type=ik_type,target=r_target,start_ik=0,end_ik=-1,is_advance_ik=is_Advance)[1]
    # cmd.delete(all=1,ch=1)
    if just_ik==0:
        ik.IK2FK(jnts=L_Jnt,fk_jnt=L_fk_jnt,ik_jnt=L_ik_jnt,blend_ctl=blend_ctl1,blender_name=blender_name)
        # cmd.delete(all=1,ch=1)
        ik.IK2FK(jnts=R_Jnt,fk_jnt=R_fk_jnt,ik_jnt=R_ik_jnt,blend_ctl=blend_ctl2,blender_name=blender_name)
        # cmd.delete(all=1,ch=1)
    else:
        ik.IK2FK(jnts=L_Jnt,ik_jnt=L_ik_jnt,blender_name='')
        # cmd.delete(all=1,ch=1)
        ik.IK2FK(jnts=R_Jnt,ik_jnt=R_ik_jnt,blender_name='')
        # cmd.delete(all=1,ch=1)
    for i,jnt in enumerate(L_Jnt):
        cmd.setAttr("%s.drawStyle"%(L_ik_jnt[i]),2)
        cmd.setAttr("%s.drawStyle"%(R_ik_jnt[i]),2)
        if just_ik==0:
            cmd.setAttr("%s.drawStyle"%(L_fk_jnt[i]),2)
            cmd.setAttr("%s.drawStyle"%(R_fk_jnt[i]),2)

    #####Create Dummy locator for each org joint  and parent them to each joint for ik2fk converotr
    L_dummy_locator=ltc1.Create_Locator_From_Selected_Object(L_Jnt)
    for i in range(len(L_Jnt)):
        cmd.parent(L_dummy_locator[i],L_Jnt[i])

    R_dummy_locator=ltc1.Create_Locator_From_Selected_Object(R_Jnt)
    for i in range(len(R_Jnt)):
        cmd.parent(R_dummy_locator[i],R_Jnt[i])

    #####Create Dummy locator for pv ctl  and parent it to mid fk joint joint for ik2fk converotr
    cmd.parent(L_dummy_loc_pv[0],L_fk_jnt[1])
    cmd.parent(R_dummy_loc_pv[0],R_fk_jnt[1])

def Hand_Rig():
    Hand_Locators=cmd.listRelatives('Hand_loc_gp',c=1)
    Start_Rig(name_array=['Shoulder','Elbow','Wrist'],locatorlist=Hand_Locators,forward_axis='X',up_axis='Z',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikRPS',blender_name='Arm')

def Leg_Rig():
    Leg_Locators=cmd.listRelatives('Leg_loc_gp',c=1)
    Start_Rig(name_array=['Leg','Tigh','Foot'],locatorlist=Leg_Locators,forward_axis='X',up_axis='Z',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikRPS',blender_name='Leg')

def Finger_Rig(name_array=[],forward_axis='',up_axis='',mirror_axis=''
              ,orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='',
              locators=[],blend_ctl1='',blend_ctl2='',fk_ctl='',ik_ctl='',start_ik=0,end_ik=-1):
    #lik lfk ljnt lgp
    if not cmd.objExists("L_Finger_Gp"):
        L_master_gp=cmd.group(w=1,em=1,n="L_Finger_Gp")
        L_jnt_gp=cmd.group(w=1,em=1,n="L_Finger_Jnt_Gp")
        L_fk_gp=cmd.group(w=1,em=1,n="L_Finger_Fk_Gp")
        L_ik_gp=cmd.group(w=1,em=1,n="L_Finger_Ik_Gp")
        cmd.parent(L_fk_gp,L_master_gp)
        cmd.parent(L_ik_gp,L_master_gp)
        cmd.parent(L_jnt_gp,L_master_gp)
    else:
        L_master_gp="L_Finger_Gp"
        L_jnt_gp="L_Finger_Jnt_Gp"
        L_fk_gp="L_Finger_Fk_Gp"
        L_ik_gp="L_Finger_Ik_Gp"
    if not cmd.objExists("R_Finger_Gp"):
        R_master_gp=cmd.group(w=1,em=1,n="R_Finger_Gp")
        R_jnt_gp=cmd.group(w=1,em=1,n="R_Finger_Jnt_Gp")
        R_fk_gp=cmd.group(w=1,em=1,n="R_Finger_Fk_Gp")
        R_ik_gp=cmd.group(w=1,em=1,n="R_Finger_Ik_Gp")
        cmd.parent(R_fk_gp,R_master_gp)
        cmd.parent(R_ik_gp,R_master_gp)
        cmd.parent(R_jnt_gp,R_master_gp)
    else:
        R_master_gp="R_Finger_Gp"
        R_jnt_gp="R_Finger_Jnt_Gp"
        R_fk_gp="R_Finger_Fk_Gp"
        R_ik_gp="R_Finger_Ik_Gp"

    ctls_ik1=[cmd.duplicate(ik_ctl)]
    ctls_ik2=[cmd.duplicate(ik_ctl)]
    fk_ctl1=cmd.duplicate(fk_ctl)
    fk_ctl2=cmd.duplicate(fk_ctl1)
    # cmd.delete(all=1,ch=1)
    L_Jnt=jc1.Create_Joints(locators,name_array,prefix='L_',suffix='_Jnt')
    jc1.Joint_Orienting(forward_axis=forward_axis,
                    world_up_axis=up_axis,jnts=L_Jnt,
                    based_on_object=orient_obj,
                    based_on_world=orient_world)
    L_ik_jnt=jc1.Duplicate_Joints(L_Jnt,suffix="_ik_Jnt")
    L_fk_jnt=jc1.Duplicate_Joints(L_Jnt,suffix="_fk_Jnt")
    R_jnt=jc1.Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_ik_jnt=jc1.Miror_Joints(jnt=L_ik_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_fk_jnt=jc1.Miror_Joints(jnt=L_fk_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    cmd.parent(fk.Fk_Setup(L_fk_jnt,fk_ctl1,1)[0],L_fk_gp)
    cmd.parent(fk.Fk_Setup(R_fk_jnt,fk_ctl2,1)[0],R_fk_gp)
    cmd.parent(ik.Ik_Setup(ik_jnts=L_ik_jnt,ctl=ctls_ik1,ik_type=ik_type,target=blender_name,start_ik=start_ik,end_ik=end_ik,is_advance_ik=False)[0],L_ik_gp)
    cmd.parent(ik.Ik_Setup(ik_jnts=R_ik_jnt,ctl=ctls_ik2,ik_type=ik_type,target=blender_name,start_ik=start_ik,end_ik=end_ik,is_advance_ik=False)[0],R_ik_gp)
    ik.IK2FK(jnts=L_Jnt,fk_jnt=L_fk_jnt,ik_jnt=L_ik_jnt,blend_ctl=blend_ctl1,scaling=True,blender_name=blender_name)
    ik.IK2FK(jnts=R_jnt,fk_jnt=R_fk_jnt,ik_jnt=R_ik_jnt,blend_ctl=blend_ctl2,scaling=True,blender_name=blender_name)
    jc1.Hide_Joints(L_fk_jnt)
    jc1.Hide_Joints(L_ik_jnt)
    jc1.Hide_Joints(R_fk_jnt)
    jc1.Hide_Joints(R_ik_jnt)
    cmd.parent(L_Jnt[0],L_jnt_gp)
    cmd.parent(R_jnt[0],R_jnt_gp)

def All_Fingers_Rig(blend_ctl='',fk_ctl='',ik_ctl=''):
    Fingers_Locators=cmd.listRelatives('Finger_loc_gp',c=1)
    blend_ctl1=cmd.duplicate(blend_ctl)
    blend_ctl2=cmd.duplicate(blend_ctl1)
    blend_ctl1 = cmd.rename(blend_ctl1,'L_Finger_ik2fk')
    blend_ctl2 = cmd.rename(blend_ctl2,'R_Finger_ik2fk')
    l_wrist_ctl=cmd.duplicate(fk_ctl)[0]
    r_wrist_ctl=cmd.duplicate(fk_ctl)[0]
    l_wrist_ctl = cmd.rename(l_wrist_ctl,'L_Wrist_Role')
    r_wrist_ctl = cmd.rename(r_wrist_ctl,'R_Wrist_Role')
    
    l_hand_loc=ltc1.Create_Locator_From_Selected_Object(obj_list=[l_wrist_ctl])
    l_hand_jnt=jc1.Create_Joints(Locators_List=l_hand_loc,Name_List=['Hand'],prefix='L_',suffix='_Jnt')[0]
    cmd.delete(l_hand_loc)
    cmd.setAttr('%s.radius'%l_hand_jnt,2)
    cmd.parent(l_hand_jnt,l_wrist_ctl)

    r_hand_loc=ltc1.Create_Locator_From_Selected_Object(obj_list=[r_wrist_ctl])
    r_hand_jnt=jc1.Create_Joints(Locators_List=r_hand_loc,Name_List=['Hand'],prefix='R_',suffix='_Jnt')[0]
    cmd.delete(r_hand_loc)
    cmd.setAttr('%s.radius'%r_hand_jnt,2)
    cmd.parent(r_hand_jnt,r_wrist_ctl)

    cmd.scale(0.6,0.6,0.6,l_wrist_ctl)
    cmd.scale(0.6,0.6,0.6,r_wrist_ctl)
    cmd.makeIdentity(l_wrist_ctl,apply=1,s=1)
    cmd.makeIdentity(r_wrist_ctl,apply=1,s=1)
    fk_ctl=fk_ctl
    ik_ctl=ik_ctl
    cmd.scale(0.2,0.2,0.2,ik_ctl)
    cmd.scale(0.3,0.3,0.3,fk_ctl)
    cmd.makeIdentity(ik_ctl,apply=1,s=1)
    cmd.makeIdentity(fk_ctl,apply=1,s=1)
    thumb_jnt=['thumb_1','thumb_2','thumb_3','thumb_4']
    thumb_locs=[Fingers_Locators[0],Fingers_Locators[1],Fingers_Locators[2],Fingers_Locators[3]]
    Finger_Rig(name_array=thumb_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=0,orient_world=1,ik_type='ikSCS',blender_name='Finger',
              locators=thumb_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    index_jnt=['index_1','index_2','index_3','index_4','index_5']
    index_locs=[Fingers_Locators[4],Fingers_Locators[5],Fingers_Locators[6],Fingers_Locators[7],Fingers_Locators[8]]
    Finger_Rig(name_array=index_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=0,orient_world=1,ik_type='ikSCS',blender_name='Finger',
              locators=index_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    middle_jnt=['middle1','middle2','middle3','middle4','middle5']
    middle_locs=[Fingers_Locators[9],Fingers_Locators[10],Fingers_Locators[11],Fingers_Locators[12],Fingers_Locators[13]]
    Finger_Rig(name_array=middle_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=0,orient_world=1,ik_type='ikSCS',blender_name='Finger',
              locators=middle_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    ring_jnt=['ring_1','ring_2','ring_3','ring_4','ring_5']
    ring_locs=[Fingers_Locators[14],Fingers_Locators[15],Fingers_Locators[16],Fingers_Locators[17],Fingers_Locators[18]]
    Finger_Rig(name_array=ring_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=0,orient_world=1,ik_type='ikSCS',blender_name='Finger',
              locators=ring_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    pinky_jnt=['pinky_1','pinky_2','pinky_3','pinky_4','pinky_5']
    pinky_locs=[Fingers_Locators[19],Fingers_Locators[20],Fingers_Locators[21],Fingers_Locators[22],Fingers_Locators[23]]
    Finger_Rig(name_array=pinky_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=0,orient_world=1,ik_type='ikSCS',blender_name='Finger',
              locators=pinky_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    l_wrist_ctl_gp=cmd.group(n='l_wrist_ctl_gp',w=1,em=1)
    cmd.parent(l_wrist_ctl,l_wrist_ctl_gp)
    ut.Move_obj(l_wrist_ctl_gp,'L_Wrist_Jnt')
    r_wrist_ctl_gp=cmd.group(n='r_wrist_ctl_gp',w=1,em=1)
    cmd.parent(r_wrist_ctl,r_wrist_ctl_gp)
    ut.Move_obj(r_wrist_ctl_gp,'R_Wrist_Jnt')
    cmd.parent(l_wrist_ctl_gp,'L_Finger_Gp')
    cmd.parent(r_wrist_ctl_gp,'R_Finger_Gp')
    cmd.parent('L_Finger_Fk_Gp',l_wrist_ctl)
    cmd.parent('L_Finger_Ik_Gp',l_wrist_ctl)
    cmd.parent('L_Finger_Jnt_Gp',l_wrist_ctl)
    cmd.parent('L_Finger_ik2fk_Gp',l_wrist_ctl)
    cmd.parent('R_Finger_Fk_Gp',r_wrist_ctl)
    cmd.parent('R_Finger_Ik_Gp',r_wrist_ctl)
    cmd.parent('R_Finger_Jnt_Gp',r_wrist_ctl)
    cmd.parent('R_Finger_ik2fk_Gp',r_wrist_ctl)
    cmd.parent('L_Finger_Gp','L_Wrist_Jnt')
    cmd.parent('R_Finger_Gp','R_Wrist_Jnt')
    

def Foot_Role_SetupV2(jnts=[],rolectl=''):
    left_attr='Inner_Rotate'
    ut.Make_Attribute(ctl=rolectl,at_type="double",Attr_name=left_attr,min=-90,max=90)
    cmd.connectAttr( "%s.%s"%(rolectl,left_attr),
                     "%s.rotateY"%(jnts[0]), f=1)
    right_attr='Outter_Rotate'
    ut.Make_Attribute(ctl=rolectl,at_type="double",Attr_name=right_attr,min=-90,max=90)
    cmd.connectAttr( "%s.%s"%(rolectl,right_attr),
                     "%s.rotateY"%(jnts[1]), f=1)
    cmd.connectAttr( "%s.%s"%(rolectl,'rotateY'),
                     "%s.rotateY"%(jnts[2]), f=1)
    toe_attr='Toe_Rotate'
    ut.Make_Attribute(ctl=rolectl,at_type="double",Attr_name=toe_attr,min=-90,max=90)
    cmd.connectAttr( "%s.%s"%(rolectl,toe_attr),
                     "%s.rotateY"%(jnts[3]), f=1)
    blend_role_up='Blend_Role_Up'
    ut.Make_Attribute(ctl=rolectl,at_type="double",Attr_name=blend_role_up,min=0,max=1)
    blend_degree='Blend_Degree'
    blend_deg=60
    ut.Make_Attribute(ctl=rolectl,at_type="double",Attr_name=blend_degree,min=0,max=blend_deg,def_vall=30)
    positive_jnt=jnts[0]
    negetive_jnt=jnts[1]
    node=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node,2)
    cmd.setAttr('%s.colorIfFalseR'%node,0)
    cmd.connectAttr( "%s.rotateZ"%(rolectl),
                     "%s.firstTerm"%node, f=1)
    cmd.connectAttr( "%s.rotateZ"%(rolectl),
                     "%s.colorIfFalseG"%node, f=1)
    cmd.connectAttr( "%s.rotateZ"%(rolectl),
                     "%s.colorIfTrueR"%node, f=1)
    cmd.connectAttr( "%s.outColorR"%(node),
                    "%s.rotateZ"%(positive_jnt),
                    f=1)
    cmd.connectAttr( "%s.outColorG"%(node),
                    "%s.rotateZ"%(negetive_jnt),
                    f=1)
    positive_jnt1=jnts[4]
    positive_jnt2=jnts[3]
    negetive_jnt=jnts[2]
    node2=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node2,2)
    cmd.setAttr('%s.colorIfFalseR'%node2,0)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.firstTerm"%node2, f=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.colorIfFalseG"%node2, f=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.colorIfTrueR"%node2, f=1)
    node3=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node3,3)
    node4=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node4,4)
    cmd.setAttr('%s.secondTerm'%node4,1)
    cmd.setAttr('%s.colorIfFalseR'%node4,1)
    cmd.setAttr('%s.colorIfTrueG'%node4,1)
    cmd.setAttr('%s.colorIfTrueR'%node4,600)
    cmd.connectAttr( "%s.Blend_Role_Up"%(rolectl),
                     "%s.firstTerm"%node4, f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.colorIfFalseG'%node4, f=1)
    mdnode=cmd.createNode('multiplyDivide',n=rolectl+'_MD')
    cmd.setAttr('%s.operation'%mdnode,1)
    cmd.connectAttr( '%s.outColorR'%(node4),
                     '%s.input1X'%mdnode, f=1)
    cmd.connectAttr( '%s.outColorG'%(node4),
                     '%s.input2X'%mdnode, f=1)
    cmd.connectAttr( '%s.outputX'%(mdnode),
                     '%s.secondTerm'%node3, f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.colorIfFalseR'%node3, f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.colorIfTrueG'%node3, f=1)
    cmd.connectAttr( "%s.outColorR"%(node2),
                     "%s.firstTerm"%node3, f=1)
    cmd.connectAttr( "%s.outColorR"%(node2),
                     "%s.colorIfFalseG"%node3, f=1)
    cmd.connectAttr( "%s.outColorR"%(node2),
                     "%s.colorIfTrueR"%node3, f=1)
    cmd.connectAttr( "%s.outColorG"%(node2),
                    "%s.rotateX"%(negetive_jnt),
                    f=1)
    pnode1=cmd.createNode('plusMinusAverage',n=rolectl+'_PMA')
    cmd.setAttr('%s.operation'%pnode1,2)
    cmd.connectAttr( "%s.outColorR"%(node3),
                    "%s.input1D[0]"%(pnode1),
                    f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.input1D[1]'%pnode1, f=1)
    pnode2=cmd.createNode('plusMinusAverage',n=rolectl+'_PMA')
    cmd.setAttr('%s.operation'%pnode2,2)
    cmd.connectAttr( "%s.outColorG"%(node3),
                    "%s.input1D[0]"%(pnode2),
                    f=1)
    cmd.connectAttr( "%s.output1D"%(pnode1),
                    "%s.input1D[1]"%(pnode2),
                    f=1)
    cmd.connectAttr( "%s.output1D"%(pnode1),
                    "%s.rotateX"%(positive_jnt2),
                    f=1)
    cmd.connectAttr( "%s.output1D"%(pnode2),
                    "%s.rotateX"%(positive_jnt1),
                    f=1)
    ut.Lock_Hide(ctlname=rolectl,translate=1,scale=1,visibility=1)


def Foot_RigV2(name_array=[],mirror_axis='',locators=[],role_ctl='',fk_ctl='',forward_axis='X',
                    world_up_axis='Z'):
    suffix=str(name_array[0]).partition('_')[1]
    role_ctl1=cmd.duplicate(role_ctl)[0]
    suffix=str(name_array[0]).partition('_')[2]
    role_ctl1=cmd.rename(role_ctl1,'L_%s_RoleV2_Ctl'%(suffix))
    role_ctl2=cmd.duplicate(role_ctl1)
    role_ctl2=cmd.rename(role_ctl2,'R_%s_RoleV2_Ctl'%(suffix))
    fk_ctl1=cmd.duplicate(fk_ctl)[0]
    fk_ctl1=cmd.rename(fk_ctl1,'L_Finger_%s_Ctl'%(suffix))
    fk_ctl2=cmd.duplicate(fk_ctl1)
    fk_ctl2=cmd.rename(fk_ctl2,'R_Finger_%s_Ctl'%(suffix))
    gp1=cmd.group(n=role_ctl1+'_Gp',a=1,w=1,em=1)
    gp2=cmd.group(n=role_ctl2+'_Gp',a=1,w=1,em=1)
    cmd.parent(role_ctl1,gp1)
    cmd.parent(role_ctl2,gp2)
    cmd.scale(0.8,0.8,0.8,gp1)
    cmd.scale(0.8,0.8,0.8,gp2)
    cmd.move(4,0,0,gp1)
    cmd.move(-4,0,0,gp2)
    L_Jnt=jc1.Create_Joints(locators,name_array,prefix='L_',suffix='_Jnt')
    dummy_jnt_orient=[L_Jnt[6],L_Jnt[7]]
    jc1.Joint_Orienting(forward_axis=forward_axis,
                    world_up_axis=world_up_axis,jnts=dummy_jnt_orient,
                    based_on_object=1,
                    based_on_world=0)
    #name correction bc these L_Jnt has some '|' int 0 till 5 indexes
    for i,jnt in enumerate(L_Jnt):
        L_Jnt[i]=str(jnt).replace('|','')
    cmd.parent(L_Jnt[1],L_Jnt[0])
    cmd.parent(L_Jnt[2],L_Jnt[1])
    cmd.parent(L_Jnt[3],L_Jnt[2])
    cmd.parent(L_Jnt[4],L_Jnt[3])
    cmd.parent(L_Jnt[5],L_Jnt[4])
    cmd.parent(L_Jnt[6],L_Jnt[5])
    jc1.Miror_Joints(jnt=L_Jnt[0],Behavoir=1,
                       last_prefix='L_',new_prefix='R_',
                       Axis=mirror_axis)
    R_Jnt=[]
    for i,jnt in enumerate(L_Jnt):
        R_Jnt.append(str(jnt).replace('L_','R_'))
    Foot_Role_SetupV2(jnts=L_Jnt,rolectl=role_ctl1)
    Foot_Role_SetupV2(jnts=R_Jnt,rolectl=role_ctl2)
    L_fk_jnt=[L_Jnt[6],L_Jnt[7]]
    R_fk_jnt=[R_Jnt[6],R_Jnt[7]]
    fk.Fk_Setup(L_fk_jnt,fk_ctl1,1,target='L_foot_'+suffix)
    fk.Fk_Setup(R_fk_jnt,fk_ctl2,1,target='R_foot_'+suffix)
    cmd.parent('%s_FK_Ctl_Gp'%(L_Jnt[6]),L_Jnt[5])
    cmd.orientConstraint(L_Jnt[3],'%s_FK_Ctl_Gp'%(L_Jnt[6]),mo=1)
    cmd.parent('%s_FK_Ctl_Gp'%(R_Jnt[6]),R_Jnt[5])
    cmd.orientConstraint(R_Jnt[3],'%s_FK_Ctl_Gp'%(R_Jnt[6]),mo=1)
    cmd.select(cl=1)
    jc1.Hide_Joints(jnts=L_Jnt)
    jc1.Hide_Joints(jnts=R_Jnt)

def Feets_V2(role_ctl='',fk_ctl=''):
    names=['Left','Right','Heel','Toe','Middle','Ankel','Finger','Finger_End']
    #######ik=p1
    ########fk=p2
    part_1='_P1'
    part_2='_P2'
    p1_names=[jnt+part_1 for jnt in names]
    p2_names=[jnt+part_2 for jnt in names]
    Foot_Locators=cmd.listRelatives('FootRoleV2_loc_gp',c=1)
    Foot_Locators.append(Foot_Locators[4])
    Foot_Locators.append(Foot_Locators[3])
    role_ctl=role_ctl
    fk_ctl=fk_ctl
    ##########last f rotation in last code mantain was Z upw is Y
    Foot_RigV2(name_array=p1_names,mirror_axis='YZ',locators=Foot_Locators,
             role_ctl=role_ctl,fk_ctl=fk_ctl,forward_axis='X',
                    world_up_axis='Z')
    Foot_RigV2(name_array=p2_names,mirror_axis='YZ',locators=Foot_Locators,
             role_ctl=role_ctl,fk_ctl=fk_ctl,forward_axis='X',
                    world_up_axis='Z')
    tmp_l_jnt=cmd.duplicate('L_Ankel_P1_Jnt',rc=1)
    tmp_r_jnt=cmd.duplicate('R_Ankel_P1_Jnt',rc=1)
    L_Jnt=[]
    R_Jnt=[]
    L_Jnt.append(tmp_l_jnt[0])
    cmd.delete(tmp_l_jnt[1])
    R_Jnt.append(tmp_r_jnt[0])
    cmd.delete(tmp_r_jnt[1])
    for i,j in enumerate(L_Jnt):
        L_Jnt[i]=cmd.rename(L_Jnt[i],str(L_Jnt[i]).replace('_P1_Jnt1','_Jnt'))
        R_Jnt[i]=cmd.rename(R_Jnt[i],str(R_Jnt[i]).replace('_P1_Jnt1','_Jnt'))
    cmd.parent(L_Jnt[0],w=1)
    cmd.parent(R_Jnt[0],w=1)
    tmp_ljnt=cmd.duplicate('L_Finger_P1_Jnt',rc=1)
    tmp_rjnt=cmd.duplicate('R_Finger_P1_Jnt',rc=1)
    cmd.delete(tmp_ljnt[2])
    cmd.delete(tmp_ljnt[3])
    cmd.delete(tmp_ljnt[4])
    cmd.delete(tmp_ljnt[5])
    cmd.delete(tmp_rjnt[2])
    cmd.delete(tmp_rjnt[3])
    cmd.delete(tmp_rjnt[4])
    cmd.delete(tmp_rjnt[5])
    cmd.parent(tmp_ljnt[0],L_Jnt[0])
    cmd.parent(tmp_rjnt[0],R_Jnt[0])
    L_Jnt.append(cmd.rename(tmp_ljnt[0],str(tmp_ljnt[0]).replace('_P1_Jnt1','_Jnt')))
    L_Jnt.append(cmd.rename(tmp_ljnt[1],str(tmp_ljnt[1]).replace('_P1_Jnt1','_Jnt')))
    R_Jnt.append(cmd.rename(tmp_rjnt[0],str(tmp_rjnt[0]).replace('_P1_Jnt1','_Jnt')))
    R_Jnt.append(cmd.rename(tmp_rjnt[1],str(tmp_rjnt[1]).replace('_P1_Jnt1','_Jnt')))
    jc1.Show_Joints(L_Jnt)
    jc1.Show_Joints(R_Jnt)
    L_P2_Jnt=[str(j).replace('_Jnt','_P1_Jnt') for j in L_Jnt]
    R_P2_Jnt=[str(j).replace('_Jnt','_P1_Jnt') for j in R_Jnt]
    L_P1_Jnt=[str(j).replace('_Jnt','_P2_Jnt') for j in L_Jnt]
    R_P1_Jnt=[str(j).replace('_Jnt','_P2_Jnt') for j in R_Jnt]
    l_p2_gp=cmd.group(n='L_FootRole_P2_Gp',w=1,em=1)
    cmd.parent('L_P2_RoleV2_Ctl_Gp','L_Left_P2_Jnt',l_p2_gp)
    r_p2_gp=cmd.group(n='R_FootRole_P2_Gp',w=1,em=1)
    cmd.parent('R_P2_RoleV2_Ctl_Gp','R_Left_P2_Jnt',r_p2_gp)
    l_p1_gp=cmd.group(n='L_FootRole_P1_Gp',w=1,em=1)
    cmd.parent('L_P1_RoleV2_Ctl_Gp','L_Left_P1_Jnt',l_p1_gp)
    r_p1_gp=cmd.group(n='R_FootRole_P1_Gp',w=1,em=1)
    cmd.parent('R_P1_RoleV2_Ctl_Gp','R_Left_P1_Jnt',r_p1_gp)
    l_footrole_gp=cmd.group(n='L_FootRole_Gp',w=1,em=1)
    cmd.parent(l_p2_gp,l_footrole_gp)
    cmd.parent(l_p1_gp,l_footrole_gp)
    r_footrole_gp=cmd.group(n='R_FootRole_Gp',w=1,em=1)
    cmd.parent(r_p2_gp,r_footrole_gp)
    cmd.parent(r_p1_gp,r_footrole_gp)
    ik.IK2FKFootRole(jnts=L_Jnt,fk_jnt=L_P2_Jnt,ik_jnt=L_P1_Jnt,blend_ctl='L_Leg_ik2fk',scaling=True,blender_name='Leg')
    ik.IK2FKFootRole(jnts=R_Jnt,fk_jnt=R_P2_Jnt,ik_jnt=R_P1_Jnt,blend_ctl='R_Leg_ik2fk',scaling=True,blender_name='Leg')

def Clavical_Rig(ctl=''):
    name=['Clavical']
    clavical_Locator=cmd.listRelatives('Clavical_loc_gp',c=1)
    fk_clav_ctl1=cmd.duplicate(ctl)
    fk_clav_ctl2=cmd.duplicate(fk_clav_ctl1)
    fk_clav_ctl1 = cmd.rename(fk_clav_ctl1,'L_Clavical_fk')
    fk_clav_ctl2 = cmd.rename(fk_clav_ctl2,'R_Clavical_fk')
    L_Jnt=jc1.Create_Joints(clavical_Locator,name,prefix='L_',suffix='_Jnt')
    R_jnt=jc1.Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis='YZ')
    fk.Fk_Setup(L_Jnt,fk_clav_ctl1,1,target='L_Clavical')
    fk.Fk_Setup(R_jnt,fk_clav_ctl2,1,target='R_Clavical')

def Twister_Rig(Twister_Name='',Twst_jnt_count=3,parent_jnt='',orient_jnt='',first_jnt='',last_jnt='',radius=''):
    #create Twister jnt
    Twsiter_jnt=[]
    twistername=orient_jnt[0][0]+Twister_Name+'#'+'_Jnt'
    twister_Distance=Twst_jnt_count-2
    for i in range(Twst_jnt_count):
        cmd.select(cl=1)
        if i==0:
            tname=twistername.replace('#','_Start')
        elif i==(Twst_jnt_count-1):
            tname=twistername.replace('#','_End')
        else:
            tname=twistername.replace('#','_0%s'%(i))
        Twsiter_jnt.append(cmd.joint(n=tname, p=[0,0,0]))
    for jnt in Twsiter_jnt:
        cmd.setAttr('%s.radius'%(jnt),radius)
    #move Twister jnt to destination
    pc=cmd.parentConstraint(first_jnt,Twsiter_jnt[0],mo=0,dc=1,dr=1)
    cmd.delete(pc)
    for i,jnt in enumerate(Twsiter_jnt):
        if i==0:
            continue
        pc2=cmd.parentConstraint(last_jnt,jnt,mo=0,dc=1,dr=1)
        cmd.delete(pc2)
        cmd.makeIdentity(jnt,apply=1,r=1)
    cmd.makeIdentity(Twsiter_jnt[0],apply=1,r=1)
    #ft==>first Twister 
    #lt==>last Twister
    #bt==>between Twister
    #oreint first and last Twister jnts ft=world oreint  lt=first_jnt
    #parent them together (twister jnts)
    for i,jnt in enumerate(Twsiter_jnt):
        if i==0:
            continue
        cmd.parent(jnt,Twsiter_jnt[0])
    # move in between Twister jnts to midlle of ft and lt
    for i,jnt in enumerate(Twsiter_jnt):
        if i==0 or i==(len(Twsiter_jnt)-1):
            continue
        tmp_pc=cmd.pointConstraint(Twsiter_jnt[0],Twsiter_jnt[-1],jnt,mo=0)[0]
        if i==1:
            cmd.setAttr('%s.%s'%(tmp_pc,Twsiter_jnt[0]+'W0'),twister_Distance)
        elif len(Twsiter_jnt)==4 and i==2:
            cmd.setAttr('%s.%s'%(tmp_pc,Twsiter_jnt[-1]+'W1'),twister_Distance)
        elif ((Twst_jnt_count % 2)==0) and len(Twsiter_jnt)>4:
            continue
        elif len(Twsiter_jnt)>4 and i==3:
            cmd.setAttr('%s.%s'%(tmp_pc,Twsiter_jnt[-1]+'W1'),twister_Distance)
        cmd.delete(tmp_pc)
    ac = cmd.aimConstraint(Twsiter_jnt[-1],Twsiter_jnt[-2],mo=0,
                                            aim=[1,0,0],u=[0,0,-1],wu=[0,1,0],wut='vector')
    cmd.delete(ac)
    if Twst_jnt_count==4:
        toc3=cmd.orientConstraint(Twsiter_jnt[2],Twsiter_jnt[1])
        cmd.delete(toc3)
    elif Twst_jnt_count==5:
        toc1=cmd.orientConstraint(Twsiter_jnt[3],Twsiter_jnt[2])
        cmd.delete(toc1)
        toc2=cmd.orientConstraint(Twsiter_jnt[2],Twsiter_jnt[1])
        cmd.delete(toc2)
    for jnt in Twsiter_jnt:
        cmd.makeIdentity(jnt,apply=1,r=1)
    #create ikscs for ft and lt
    ikh=cmd.ikHandle(sj=Twsiter_jnt[0],ee=Twsiter_jnt[-1],n=Twsiter_jnt[0][0]+Twister_Name+'_SCS_IKH',sol='ikSCsolver')[0]
    cmd.setAttr('%s.visibility'%(ikh),0)
    #parent ikhscs and ft to parent_jnt
    cmd.parent(Twsiter_jnt[0],parent_jnt)
    cmd.parent(ikh,parent_jnt)
    #Create point_constreint btw orient_jnt and ikhscs
    cmd.pointConstraint(orient_jnt,ikh,mo=0)
    #Create point and oreint constreint bt parents(ft,lt) child(bt_01..bt_last)
    print(Twister_Name)
    if('Shoulder' in Twister_Name or 'Leg' in Twister_Name):
        print('Leg==========')
        cmd.orientConstraint(first_jnt,Twsiter_jnt[-1],mo=0)
    elif('Wrist' in Twister_Name or 'Ankle' in Twister_Name):
        print('Ankle==========')
        cmd.orientConstraint(last_jnt,Twsiter_jnt[-1],mo=0)
    for i,jnt in enumerate(Twsiter_jnt):
        if i==0 or i==(len(Twsiter_jnt)-1):
            continue
        tmp_pc=cmd.pointConstraint(Twsiter_jnt[0],Twsiter_jnt[-1],jnt,mo=0)[0]
        tmp_oc=cmd.orientConstraint(Twsiter_jnt[0],Twsiter_jnt[-1],jnt,mo=0)[0]
        if i==1:
            cmd.setAttr('%s.%s'%(tmp_pc,Twsiter_jnt[0]+'W0'),twister_Distance)
            cmd.setAttr('%s.%s'%(tmp_oc,Twsiter_jnt[0]+'W0'),twister_Distance)
        elif len(Twsiter_jnt)==4 and i==2:
            cmd.setAttr('%s.%s'%(tmp_pc,Twsiter_jnt[-1]+'W1'),twister_Distance)
            cmd.setAttr('%s.%s'%(tmp_oc,Twsiter_jnt[-1]+'W1'),twister_Distance)
        elif ((Twst_jnt_count % 2)==0) and len(Twsiter_jnt)>4:
            continue
        elif len(Twsiter_jnt)>4 and i==3:
            cmd.setAttr('%s.%s'%(tmp_pc,Twsiter_jnt[-1]+'W1'),twister_Distance)
            cmd.setAttr('%s.%s'%(tmp_oc,Twsiter_jnt[-1]+'W1'),twister_Distance)
    cmd.pointConstraint(last_jnt,Twsiter_jnt[-1],mo=0)
    #set up the value of orient and point cnstr btw th bt`s based on the distance between ft and lt

def Create_Legs_Twisters():
    Twister_Rig(Twister_Name='Leg_Twister',Twst_jnt_count=5,
            parent_jnt='C_Pelvise_Jnt',orient_jnt='L_Tigh_Jnt',
            first_jnt='L_Leg_Jnt',last_jnt='L_Tigh_Jnt',radius=2)
    Twister_Rig(Twister_Name='Leg_Twister',Twst_jnt_count=5,
            parent_jnt='C_Pelvise_Jnt',orient_jnt='R_Tigh_Jnt',
            first_jnt='R_Leg_Jnt',last_jnt='R_Tigh_Jnt',radius=2)
    Twister_Rig(Twister_Name='Ankle_Twister',Twst_jnt_count=5,
            parent_jnt='L_Foot_Jnt',orient_jnt='L_Tigh_Jnt',
            first_jnt='L_Foot_Jnt',last_jnt='L_Tigh_Jnt',radius=4)
    Twister_Rig(Twister_Name='Ankle_Twister',Twst_jnt_count=5,
            parent_jnt='R_Foot_Jnt',orient_jnt='R_Tigh_Jnt',
            first_jnt='R_Foot_Jnt',last_jnt='R_Tigh_Jnt',radius=4)

def Create_Arms_Twisters():
    Twister_Rig(Twister_Name='Shoulder_Twister',Twst_jnt_count=5,
            parent_jnt='L_Clavical_Jnt',orient_jnt='L_Elbow_Jnt',
            first_jnt='L_Shoulder_Jnt',last_jnt='L_Elbow_Jnt',radius=2)
    Twister_Rig(Twister_Name='Wrist_Twister',Twst_jnt_count=5,
            parent_jnt='L_Wrist_Jnt',orient_jnt='L_Elbow_Jnt',
            first_jnt='L_Wrist_Jnt',last_jnt='L_Elbow_Jnt',radius=4)
    Twister_Rig(Twister_Name='Shoulder_Twister',Twst_jnt_count=5,
            parent_jnt='R_Clavical_Jnt',orient_jnt='R_Elbow_Jnt',
            first_jnt='R_Shoulder_Jnt',last_jnt='R_Elbow_Jnt',radius=2)
    Twister_Rig(Twister_Name='Wrist_Twister',Twst_jnt_count=5,
            parent_jnt='R_Wrist_Jnt',orient_jnt='R_Elbow_Jnt',
            first_jnt='R_Wrist_Jnt',last_jnt='R_Elbow_Jnt',radius=4)

def Create_All_Twisters():
    Create_Arms_Twisters()
    Create_Legs_Twisters()

"""
methohd number is an enum from 0 to 1 ==2 methodes at all
methohd number 1 is so much better in no flipping and better blending the rotations
number 0 is for limbs that has  rotation from  start to end like shoulder or leg(tigh) it has some bug but (performance friendly)
number 1 has corrector gp for joints that has rotation fram end to start like Wrist or ankle this is different orient
constraint on Role_End transform and extra overhead and should connect forward axis (rotatex) to ctl (rotatex)
"""
def Create_Roler(start_jnt='',end_jnt='',Roler_jnt='',target_name='',
                 role_count=1,forward_axis='X',up_axis='Y',methode_number=0,ctl='pass it if the method number is 1',rotate_order=4,add_atribiot_rotator=False):
    if add_atribiot_rotator:
        attrName='%s_Role_Solver'%(Roler_jnt)
        attrExists = cmd.attributeQuery(attrName, node = ctl, exists = True)
        if not attrExists:
            ut.Make_Attribute(ctl=ctl,at_type='double',Attr_name=attrName,min=-720,max=720,def_vall=0)
    
    Role_list=[]
    mastergp=cmd.createNode('transform',n=start_jnt[0][0]+'_'+target_name+'_Master_Gp')
    start=cmd.createNode('transform',n=start_jnt[0][0]+'_'+target_name+'_Role_Start')
    cmd.setAttr('%s.rotateOrder'%(start),rotate_order)
    Role_list.append(start)
    cmd.parent(start,mastergp)
    end=cmd.createNode('transform',n=start_jnt[0][0]+'_'+target_name+'_Role_End')
    cmd.setAttr('%s.rotateOrder'%(end),rotate_order)
    cmd.parent(end,mastergp)
    if methode_number==1:
        Role_end_correction_gp=cmd.createNode('transform',n=start_jnt[0][0]+'_'+target_name+'_Role_end_correction_gp')
        cmd.setAttr('%s.rotateOrder'%(Role_end_correction_gp),rotate_order)
        cmd.parent(Role_end_correction_gp,mastergp)
        Role_end_corrector=cmd.createNode('transform',n=start_jnt[0][0]+'_'+target_name+'_Role_end_corrector')
        cmd.setAttr('%s.rotateOrder'%(Role_end_corrector),rotate_order)
        cmd.parent(Role_end_corrector,Role_end_correction_gp)
    temp_role_list=[]
    for i in range(role_count):
        role=cmd.createNode('transform',n=start_jnt[0][0]+'_'+target_name+'_Role_'+str(i+1))
        cmd.setAttr('%s.rotateOrder'%(role),rotate_order)
        cmd.parent(role,mastergp)
        Role_list.append(role)
        temp_role_list.append(role)
        # cmd.setAttr('%s.displayLocalAxis' %(role),1)
    Role_list.append(end)
    ut.Move_obj(mastergp,start_jnt)
    cmd.pointConstraint(start_jnt,mastergp)
    cmd.pointConstraint(end_jnt,end,mo=0)
    if methode_number==0:
        cmd.orientConstraint(Roler_jnt,end,mo=1)
        cmd.aimConstraint(end,start,mo=0,aim=ut.Letter_To_Axis(forward_axis),
                      u=ut.Letter_To_Axis(up_axis),wut='object',wuo=mastergp,sk=str(ut.Pure_Axis_Letter(forward_axis)).lower())
    else:
        cmd.pointConstraint(end_jnt,Role_end_correction_gp,mo=0)
        cmd.orientConstraint(start_jnt,Role_end_correction_gp,mo=1)
        cmd.orientConstraint(Role_end_corrector,end,mo=1)
        axes=ut.Pure_Axis_Letter(str(forward_axis).lower())
        if add_atribiot_rotator:
            cmd.connectAttr('%s.%s'%(ctl,attrName),'%s.r%s'%(Role_end_corrector,axes))
        else:
            cmd.connectAttr('%s.r%s'%(ctl,axes),'%s.r%s'%(Role_end_corrector,axes))
        cmd.aimConstraint(end,start,mo=0,aim=ut.Letter_To_Axis(forward_axis),
                      u=ut.Letter_To_Axis(up_axis),wut='object',wuo=mastergp)
    for i,roll in enumerate(temp_role_list):
        pc=cmd.pointConstraint(start,end,roll,mo=0)[0]
        oc=cmd.orientConstraint(start,end,roll,mo=0)[0]
        if role_count==2:
            init_constraint=2
            if i==0:
                cmd.setAttr('%s.%sW0'%(pc,start),init_constraint)
                cmd.setAttr('%s.%sW0'%(oc,start),init_constraint)
            elif i==1:
                cmd.setAttr('%s.%sW1'%(pc,end),init_constraint)
                cmd.setAttr('%s.%sW1'%(oc,end),init_constraint)
        if role_count==3:
            init_constraint=3
            if i==0:
                cmd.setAttr('%s.%sW0'%(pc,start),init_constraint)
                cmd.setAttr('%s.%sW0'%(oc,start),init_constraint)
                # cmd.setAttr('%s.interpType'%(oc),0)
            elif i==2:
                cmd.setAttr('%s.%sW1'%(pc,end),init_constraint)
                cmd.setAttr('%s.%sW1'%(oc,end),init_constraint)
                # cmd.setAttr('%s.interpType'%(oc),0)
    return Role_list

def Create_Arms_Roler(): 
    l_shoulder_role=Create_Roler(start_jnt='L_Shoulder_Jnt',end_jnt='L_Elbow_Jnt',Roler_jnt='L_Shoulder_Jnt',
                 target_name='Shoulder',role_count=3,forward_axis='X',up_axis='z',methode_number=1,ctl='L_Clavical_Jnt_FK_Ctl',rotate_order=4,add_atribiot_rotator=True)
    r_shoulder_role=Create_Roler(start_jnt='R_Shoulder_Jnt',end_jnt='R_Elbow_Jnt',Roler_jnt='R_Shoulder_Jnt'
                 ,target_name='Shoulder',role_count=3,forward_axis='nX',up_axis='z',methode_number=1,ctl='R_Clavical_Jnt_FK_Ctl',rotate_order=4,add_atribiot_rotator=True)
    
    l_wrist_role=Create_Roler(start_jnt='L_Elbow_Jnt',end_jnt='L_Wrist_Jnt',Roler_jnt='L_Wrist_Jnt'
                 ,target_name='Wrist',role_count=3,forward_axis='X',up_axis='z',methode_number=1,ctl='L_Wrist_Role',rotate_order=4,add_atribiot_rotator=False)
    r_wrist_role=Create_Roler(start_jnt='R_Elbow_Jnt',end_jnt='R_Wrist_Jnt',Roler_jnt='R_Wrist_Jnt',
                 target_name='Wrist',role_count=3,forward_axis='nX',up_axis='z',methode_number=1,ctl='R_Wrist_Role',rotate_order=4,add_atribiot_rotator=False)
    
    l_arm_role=[l_shoulder_role[0],l_shoulder_role[1],l_shoulder_role[2],l_shoulder_role[3],l_wrist_role[0],l_wrist_role[1],l_wrist_role[2],l_wrist_role[3],l_wrist_role[4]]
    r_arm_role=[r_shoulder_role[0],r_shoulder_role[1],r_shoulder_role[2],r_shoulder_role[3],r_wrist_role[0],r_wrist_role[1],r_wrist_role[2],r_wrist_role[3],r_wrist_role[4]]
    return [l_arm_role,r_arm_role]
    
def Create_Legs_Roler():
    l_Leg_role=Create_Roler(start_jnt='L_Leg_Jnt',end_jnt='L_Tigh_Jnt',Roler_jnt='L_Leg_Jnt',
                  target_name='Leg',role_count=3,forward_axis='X',up_axis='Z',methode_number=1,ctl='L_Leg_ik2fk',rotate_order=4,add_atribiot_rotator=True)
    r_Leg_role=Create_Roler(start_jnt='R_Leg_Jnt',end_jnt='R_Tigh_Jnt',Roler_jnt='R_Leg_Jnt',
                  target_name='Leg',role_count=3,forward_axis='nX',up_axis='Z',methode_number=1,ctl='R_Leg_ik2fk',rotate_order=4,add_atribiot_rotator=True)
    
    l_ankel_role=Create_Roler(start_jnt='L_Foot_Jnt',end_jnt='L_Tigh_Jnt',Roler_jnt='L_Foot_Jnt',
                  target_name='Ankel',role_count=3,forward_axis='nX',up_axis='Z',methode_number=1,ctl='L_Leg_ik2fk',rotate_order=4,add_atribiot_rotator=True)
    r_ankel_role=Create_Roler(start_jnt='R_Foot_Jnt',end_jnt='R_Tigh_Jnt',Roler_jnt='R_Foot_Jnt',
                  target_name='Ankel',role_count=3,forward_axis='X',up_axis='Z',methode_number=1,ctl='R_Leg_ik2fk',rotate_order=4,add_atribiot_rotator=True)
    
    '''
    Create a bug that the forward axis X is flip slightly  and the reason is foot_jnt is not aiming correnctly to knee
    quick fix create an aim constraint from foot to knee 
    '''
    cmd.aimConstraint('L_Tigh_Jnt','L_Foot_Jnt',mo=0,aim=ut.Letter_To_Axis('nx'),
                      u=ut.Letter_To_Axis('Z'),wut='object',wuo='L_Tigh_Jnt',sk=str(ut.Pure_Axis_Letter('x')).lower())
    cmd.aimConstraint('R_Tigh_Jnt','R_Foot_Jnt',mo=0,aim=ut.Letter_To_Axis('x'),
                      u=ut.Letter_To_Axis('Z'),wut='object',wuo='R_Tigh_Jnt',sk=str(ut.Pure_Axis_Letter('x')).lower())
    
    l_leg_role=[l_Leg_role[0],l_Leg_role[1],l_Leg_role[2],l_Leg_role[3],l_ankel_role[0],l_ankel_role[1],l_ankel_role[2],l_ankel_role[3],l_ankel_role[4]]
    r_leg_role=[r_Leg_role[0],r_Leg_role[1],r_Leg_role[2],r_Leg_role[3],r_ankel_role[0],r_ankel_role[1],r_ankel_role[2],r_ankel_role[3],r_ankel_role[4]]
    return [l_leg_role,r_leg_role]

def Full_Legs():
    selection=cmd.ls(sl=1)
    Leg_Rig()
    Feets_V2(role_ctl=selection[1],fk_ctl=selection[1])
    cmd.parent('L_FootRole_P1_Gp','L_Foot_ik_Jnt_IK_Ctl')
    cmd.parent('L_Foot_ik_Jnt_RPS_IKH','L_Ankel_P1_Jnt')
    cmd.parent('R_FootRole_P1_Gp','R_Foot_ik_Jnt_IK_Ctl')
    cmd.parent('R_Foot_ik_Jnt_RPS_IKH','R_Ankel_P1_Jnt')
    cmd.parent('L_FootRole_P2_Gp','L_Tigh_fk_Jnt_FK_Ctl')
    cmd.pointConstraint('L_Ankel_Jnt','L_Foot_fk_Jnt_FK_Ctl_Gp',mo=1)
    cmd.setAttr('L_Foot_fk_Jnt_FK_Ctl_Gp.visibility',0)
    cmd.parent('R_FootRole_P2_Gp','R_Tigh_fk_Jnt_FK_Ctl')
    cmd.pointConstraint('R_Ankel_Jnt','R_Foot_fk_Jnt_FK_Ctl_Gp',mo=1)
    cmd.setAttr('R_Foot_fk_Jnt_FK_Ctl_Gp.visibility',0)
    cmd.delete('L_FootRole_Gp')
    cmd.delete('R_FootRole_Gp')
    cmd.parent('L_Ankel_Jnt','L_Tigh_Jnt')
    cmd.parent('R_Ankel_Jnt','R_Tigh_Jnt')
    cmd.parent('L_foot_P1_FK_Gp','L_FootRole_P1_Gp')
    cmd.parent('L_foot_P2_FK_Gp','L_FootRole_P2_Gp')
    cmd.parent('R_foot_P1_FK_Gp','R_FootRole_P1_Gp')
    cmd.parent('R_foot_P2_FK_Gp','R_FootRole_P2_Gp')
    cmd.parent('L_Leg_ik2fk_Gp','L_Foot_Jnt')
    cmd.parent('R_Leg_ik2fk_Gp','R_Foot_Jnt')
    l_loc_pel=ltc1.Create_Locator(name='L_Pelvise_loc',obj='L_Leg_Jnt')[0]
    l_loc_foot=ltc1.Create_Locator(name='L_Foot_loc',obj='L_Foot_Jnt')[0]
    r_loc_pel=ltc1.Create_Locator(name='R_Pelvise_loc',obj='R_Leg_Jnt')[0]
    r_loc_foot=ltc1.Create_Locator(name='R_Foot_loc',obj='R_Foot_Jnt')[0]
    l_loc_ctl=cmd.duplicate(selection[0])[0]
    l_ctl_loc_gp=cmd.group(n='L_Loc_Ctl_Gp',w=1,em=1)
    cmd.parent(l_loc_ctl,l_ctl_loc_gp)
    ut.Move_obj(l_ctl_loc_gp,l_loc_foot)
    cmd.scale(0.3,0.3,0.3,l_ctl_loc_gp)
    cmd.parent(l_loc_foot,l_loc_ctl)
    cmd.parentConstraint(l_loc_ctl,l_loc_foot,mo=1)
    r_loc_ctl=cmd.duplicate(selection[0])[0]
    r_ctl_loc_gp=cmd.group(n='R_Loc_Ctl_Gp',w=1,em=1)
    cmd.parent(r_loc_ctl,r_ctl_loc_gp)
    ut.Move_obj(r_ctl_loc_gp,r_loc_foot)
    cmd.scale(0.3,0.3,0.3,r_ctl_loc_gp)
    cmd.parent(r_loc_foot,r_loc_ctl)
    cmd.parentConstraint(r_loc_ctl,r_loc_foot,mo=1)
    cmd.parent(l_loc_pel,'Master_L_Leg_ik_Jnt_IK_Ctl')
    cmd.parent(l_ctl_loc_gp,'Master_L_Leg_ik_Jnt_Ik_Ctl_Gp')
    cmd.parent(r_loc_pel,'Master_R_Leg_ik_Jnt_IK_Ctl')
    cmd.parent(r_ctl_loc_gp,'Master_R_Leg_ik_Jnt_Ik_Ctl_Gp')
    ut.Switch_Space(ctl='L_Foot_ik_Jnt_IK_Ctl',world_sl=l_loc_pel,local_sl=l_loc_foot,attr_name="Space_Switch"
            ,enums=['World','foot'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=False )
    ut.Switch_Space(ctl='R_Foot_ik_Jnt_IK_Ctl',world_sl=r_loc_pel,local_sl=r_loc_foot,attr_name="Space_Switch"
            ,enums=['World','foot'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=False )
    l_gp=cmd.group(n='L_Leg_Gp',w=1,em=1)
    cmd.parent('L_Leg_Jnt',l_gp)
    cmd.parent('L_Leg_FK_Gp',l_gp)
    cmd.parent('Master_L_Leg_ik_Jnt_Ik_Ctl_Gp',l_gp)
    r_gp=cmd.group(n='R_Leg_Gp',w=1,em=1)
    cmd.parent('R_Leg_Jnt',r_gp)
    cmd.parent('R_Leg_FK_Gp',r_gp)
    cmd.parent('Master_R_Leg_ik_Jnt_Ik_Ctl_Gp',r_gp)
    cmd.setAttr('%s.visibility'%(l_loc_foot),0)
    cmd.setAttr('%s.visibility'%(r_loc_foot),0)
    cmd.setAttr('%s.visibility'%(l_loc_pel),0)
    cmd.setAttr('%s.visibility'%(r_loc_pel),0)
    cmd.connectAttr('L_Foot_ik_Jnt_IK_Ctl.Space_Switch','%s.visibility'%(l_loc_ctl))
    cmd.connectAttr('R_Foot_ik_Jnt_IK_Ctl.Space_Switch','%s.visibility'%(r_loc_ctl))
    ut.Lock_Hide(l_loc_ctl,scale=1,visibility=1)
    ut.Lock_Hide(r_loc_ctl,scale=1,visibility=1)
    # Create_Legs_Twisters()
    list_of_rolers_legs=Create_Legs_Roler()
    L_folicol_jnt=rb.Create_Ribbon_Bendy_for_limb(ribbon_name='L_Leg',direction='nz',devision=10,lenght=10,is_horizontal=True,jnt_f='X',jnt_up='Y',ctl_mode=0,ctl_radius=1,
                                 target_name='L_Ribbon_Leg',cubic_parenting=False,chain_together=False,scaling=True,
                                 in_between_ctls_stay_between_parents=True,main_jnts=['L_Leg_Jnt','L_Tigh_Jnt','L_Foot_Jnt'])
    
    R_folicol_jnt=rb.Create_Ribbon_Bendy_for_limb(ribbon_name='R_Leg',direction='z',devision=10,lenght=10,is_horizontal=True,jnt_f='nX',jnt_up='Y',ctl_mode=0,ctl_radius=1,
                                 target_name='R_Ribbon_Leg',cubic_parenting=False,chain_together=False,scaling=True,
                                 in_between_ctls_stay_between_parents=True,main_jnts=['R_Leg_Jnt','R_Tigh_Jnt','R_Foot_Jnt'])

    L_folicol_names_jnt=['Org_Tigh','Org_Tigh_Role1','Org_Tigh_Role2','Org_Tigh_Role3','Org_Knee','Org_Ankel_Role1','Org_Ankel_Role2','Org_Ankel_Role3','Org_Foot']
    R_folicol_names_jnt=['Org_Tigh','Org_Tigh_Role1','Org_Tigh_Role2','Org_Tigh_Role3','Org_Knee','Org_Ankel_Role1','Org_Ankel_Role2','Org_Ankel_Role3','Org_Foot']
    
    L_Org_Jnts=jc1.Create_Joints(Locators_List=L_folicol_jnt,Name_List=L_folicol_names_jnt,prefix='L_',suffix='_Jnt')
    
    R_Org_Jnts=jc1.Create_Joints(Locators_List=R_folicol_jnt,Name_List=R_folicol_names_jnt,prefix='R_',suffix='_Jnt')
    
    jc1.Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chains(Orginal_chain=L_Org_Jnts,transform_chain1=L_folicol_jnt,at_t_chain1=True,at_s_chain1=True,transform_chain2=list_of_rolers_legs[0],at_r_chain2=True)

    jc1.Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chains(Orginal_chain=R_Org_Jnts,transform_chain1=R_folicol_jnt,at_t_chain1=True,at_s_chain1=True,transform_chain2=list_of_rolers_legs[1],at_r_chain2=True)
    ##############manual twiking for better rotation in elbow
    L_knee_correction_rotation=cmd.orientConstraint('L_Ankel_Role_Start','L_Leg_Role_End','L_Org_Knee_Jnt',mo=0)[0]
    R_knee_correction_rotation=cmd.orientConstraint('R_Ankel_Role_Start','R_Leg_Role_End','R_Org_Knee_Jnt',mo=0)[0]
    cmd.setAttr('%s.L_Ankel_Role_StartW0'%(L_knee_correction_rotation),4)
    cmd.setAttr('%s.R_Ankel_Role_StartW0'%(R_knee_correction_rotation),4)
    jc1.Hide_Joints(L_folicol_jnt)
    jc1.Hide_Joints(R_folicol_jnt)

def Full_Hands():
    selection=cmd.ls(sl=1)
    Hand_Rig()
    cmd.group(n='L_Arm_GP',w=1,em=1)
    cmd.group(n='R_Arm_GP',w=1,em=1)
    cmd.parent('L_Shoulder_Jnt','L_Arm_GP')
    cmd.parent('L_Arm_FK_Gp','L_Arm_GP')
    cmd.parent('Master_L_Shoulder_ik_Jnt_Ik_Ctl_Gp','L_Arm_GP')
    cmd.parent('R_Shoulder_Jnt','R_Arm_GP')
    cmd.parent('R_Arm_FK_Gp','R_Arm_GP')
    cmd.parent('Master_R_Shoulder_ik_Jnt_Ik_Ctl_Gp','R_Arm_GP')
    cmd.parent('L_Arm_ik2fk_Gp','L_Wrist_Jnt')
    cmd.parent('R_Arm_ik2fk_Gp','R_Wrist_Jnt')
    Clavical_Rig(ctl=selection[1])
    cmd.parent('L_Arm_GP','L_Clavical_Jnt')
    cmd.parent('R_Arm_GP','R_Clavical_Jnt')
    L_arm_p=cmd.xform('L_Shoulder_Jnt', q=1, t=1,ws=1)
    R_arm_p=cmd.xform('R_Shoulder_Jnt', q=1, t=1,ws=1)
    cmd.move(L_arm_p[0],L_arm_p[1],L_arm_p[2],'L_Arm_GP.scalePivot','L_Arm_GP.rotatePivot',rpr=1)
    cmd.move(R_arm_p[0],R_arm_p[1],R_arm_p[2],'R_Arm_GP.scalePivot','R_Arm_GP.rotatePivot',rpr=1)
    All_Fingers_Rig(blend_ctl=selection[0],fk_ctl=selection[1],ik_ctl=selection[2])
    l_loc_elbow=ltc1.Create_Locator(name='L_Elbow_loc',obj='L_Elbow_Jnt')[0]
    l_loc_wrist=ltc1.Create_Locator(name='L_Wrist_loc',obj='L_Wrist_Jnt')[0]
    r_loc_elbow=ltc1.Create_Locator(name='R_Elbow_loc',obj='R_Elbow_Jnt')[0]
    r_loc_wrist=ltc1.Create_Locator(name='R_Wrist_loc',obj='R_Wrist_Jnt')[0]
    cmd.parent(l_loc_elbow,'L_Elbow_Jnt')
    cmd.parent(r_loc_elbow,'R_Elbow_Jnt')
    cmd.parent(l_loc_wrist,'L_Wrist_Jnt')
    cmd.parent(r_loc_wrist,'R_Wrist_Jnt')
    ut.Switch_Space(ctl='L_Wrist_ik_Jnt_IK_Ctl',world_sl=l_loc_elbow,local_sl=l_loc_wrist,attr_name="Space"
                ,enums=['Auto','World'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=True ,gp_name='L_Finger_Gp')
    ut.Switch_Space(ctl='R_Wrist_ik_Jnt_IK_Ctl',world_sl=r_loc_elbow,local_sl=r_loc_wrist,attr_name="Space"
                ,enums=['Auto','World'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=True ,gp_name='R_Finger_Gp')
    L_wrist_p=cmd.xform('L_Wrist_Jnt', q=1, t=1,ws=1)
    R_wrist_p=cmd.xform('R_Wrist_Jnt', q=1, t=1,ws=1)
    cmd.move(L_wrist_p[0],L_wrist_p[1],L_wrist_p[2],'L_Finger_Gp.scalePivot','L_Finger_Gp.rotatePivot',rpr=1)
    cmd.move(R_wrist_p[0],R_wrist_p[1],R_wrist_p[2],'R_Finger_Gp.scalePivot','R_Finger_Gp.rotatePivot',rpr=1)
    cmd.setAttr('%s.visibility'%(l_loc_elbow),0)
    cmd.setAttr('%s.visibility'%(l_loc_wrist),0)
    cmd.setAttr('%s.visibility'%(r_loc_elbow),0)
    cmd.setAttr('%s.visibility'%(r_loc_wrist),0)
    l_loc_shoulder=ltc1.Create_Locator(name='L_Shoulder_loc',obj='L_Shoulder_Jnt')[0]
    l_loc_clavical=ltc1.Create_Locator(name='L_Clavical_loc',obj='L_Clavical_Jnt')[0]
    tmp_ct=cmd.orientConstraint('L_Shoulder_loc',l_loc_clavical,mo=0)
    cmd.delete(tmp_ct)
    l_loc_dummy=ltc1.Create_Locator(name='L_Dummy_loc',obj='L_Shoulder_Jnt')[0]
    r_loc_shoulder=ltc1.Create_Locator(name='R_Shoulder_loc',obj='R_Shoulder_Jnt')[0]
    r_loc_clavical=ltc1.Create_Locator(name='R_Clavical_loc',obj='R_Clavical_Jnt')[0]
    tmp_ct=cmd.orientConstraint('R_Shoulder_loc',r_loc_clavical,mo=0)
    cmd.delete(tmp_ct)
    r_loc_dummy=ltc1.Create_Locator(name='R_Dummy_loc',obj='R_Shoulder_Jnt')[0]
    cmd.parent(l_loc_clavical,'L_Clavical_Jnt_FK_Ctl')
    cmd.parent(l_loc_dummy,'L_Clavical_Jnt_FK_Ctl')
    cmd.parent(l_loc_shoulder,'L_Clavical_Jnt_FK_Ctl_Gp')
    cmd.pointConstraint(l_loc_dummy,l_loc_shoulder,mo=1)
    cmd.parent(r_loc_clavical,'R_Clavical_Jnt_FK_Ctl')
    cmd.parent(r_loc_dummy,'R_Clavical_Jnt_FK_Ctl')
    cmd.parent(r_loc_shoulder,'R_Clavical_Jnt_FK_Ctl_Gp')
    cmd.pointConstraint(r_loc_dummy,r_loc_shoulder,mo=1)
    ut.Switch_Space(ctl='L_Clavical_Jnt_FK_Ctl',world_sl=l_loc_clavical,local_sl=l_loc_shoulder,attr_name="Space"
                ,enums=['clavical','shoulder'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=True ,gp_name='L_Arm_GP')
    ut.Switch_Space(ctl='R_Clavical_Jnt_FK_Ctl',world_sl=r_loc_clavical,local_sl=r_loc_shoulder,attr_name="Space"
                ,enums=['clavical','shoulder'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=True ,gp_name='R_Arm_GP')
    cmd.setAttr('%s.visibility'%(l_loc_shoulder),0)
    cmd.setAttr('%s.visibility'%(l_loc_clavical),0)
    cmd.setAttr('%s.visibility'%(l_loc_dummy),0)
    cmd.setAttr('%s.visibility'%(r_loc_shoulder),0)
    cmd.setAttr('%s.visibility'%(r_loc_clavical),0)
    cmd.setAttr('%s.visibility'%(r_loc_dummy),0)
    # Create_Arms_Twisters()
    list_of_rolers_arms=Create_Arms_Roler()

    L_folicol_jnt=rb.Create_Ribbon_Bendy_for_limb(ribbon_name='L_Arm',direction='z',devision=10,lenght=10,is_horizontal=True,jnt_f='X',jnt_up='Y',ctl_mode=0,ctl_radius=1,
                                 target_name='L_Ribbon_Arm',cubic_parenting=False,chain_together=False,scaling=True,
                                 in_between_ctls_stay_between_parents=True,main_jnts=['L_Shoulder_Jnt','L_Elbow_Jnt','L_Wrist_Jnt'])
    
    R_folicol_jnt=rb.Create_Ribbon_Bendy_for_limb(ribbon_name='R_Arm',direction='nz',devision=10,lenght=10,is_horizontal=True,jnt_f='nX',jnt_up='Y',ctl_mode=0,ctl_radius=1,
                                 target_name='R_Ribbon_Arm',cubic_parenting=False,chain_together=False,scaling=True,
                                 in_between_ctls_stay_between_parents=True,main_jnts=['R_Shoulder_Jnt','R_Elbow_Jnt','R_Wrist_Jnt'])
    
    L_folicol_names_jnt=['Org_Shoulder','Org_Shoulder_Role1','Org_Shoulder_Role2','Org_Shoulder_Role3','Org_Elbow','Org_Wrist_Role1','Org_Wrist_Role2','Org_Wrist_Role3','Org_Wrist']
    R_folicol_names_jnt=['Org_Shoulder','Org_Shoulder_Role1','Org_Shoulder_Role2','Org_Shoulder_Role3','Org_Elbow','Org_Wrist_Role1','Org_Wrist_Role2','Org_Wrist_Role3','Org_Wrist']

    L_Org_Jnts=jc1.Create_Joints(Locators_List=L_folicol_jnt,Name_List=L_folicol_names_jnt,prefix='L_',suffix='_Jnt')
    
    R_Org_Jnts=jc1.Create_Joints(Locators_List=R_folicol_jnt,Name_List=R_folicol_names_jnt,prefix='R_',suffix='_Jnt')
    
    jc1.Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chains(Orginal_chain=L_Org_Jnts,transform_chain1=L_folicol_jnt,at_t_chain1=True,at_s_chain1=True,transform_chain2=list_of_rolers_arms[0],at_r_chain2=True)

    jc1.Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chains(Orginal_chain=R_Org_Jnts,transform_chain1=R_folicol_jnt,at_t_chain1=True,at_s_chain1=True,transform_chain2=list_of_rolers_arms[1],at_r_chain2=True)
    ##############manual twiking for better rotation in elbow
    L_elobw_correction_rotation=cmd.orientConstraint('L_Wrist_Role_Start','L_Shoulder_Role_End','L_Org_Elbow_Jnt',mo=0)[0]
    R_elobw_correction_rotation=cmd.orientConstraint('R_Wrist_Role_Start','R_Shoulder_Role_End','R_Org_Elbow_Jnt',mo=0)[0]
    cmd.setAttr('%s.L_Wrist_Role_StartW0'%(L_elobw_correction_rotation),4)
    cmd.setAttr('%s.R_Wrist_Role_StartW0'%(R_elobw_correction_rotation),4)
    jc1.Hide_Joints(L_folicol_jnt)
    jc1.Hide_Joints(R_folicol_jnt)



####USAGE Number 2 +++++++(Curve for limbs )###########


####USAGE Number 2 +++++++(Curve for limbs )###########
# Write_FootRole_Loc_File()

# selection=cmd.ls(sl=1)
# fm.Write_Leg_Loc_File()
# fm.Write_Hand_Loc_File()
# fm.Write_finger_Loc_File() 
# fm.Write_FootRoleV2_Loc_File()
# fm.Write_Clavical_Loc_File()
# fm.Write_Corrective_Loc_File()

# Full_Hands() 
# Full_Legs()
# fm.Init_All_Locs()
