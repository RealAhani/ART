import os
import sys
import maya.cmds as cmd
import pymel.core as pm

###### pass Direction in this format
###### e.g X Y Z or nX nY nZ
###### return an array of float 
###### e.g input(X) return [1.0,0.0,0.0]
def Is_Negation(desired_direction=''):
    if ('N' in desired_direction or 'n' in desired_direction):
        return -1
    else:
        return 1

def Negate_Axis(desired_direction=''):
    if 'n' in desired_direction or 'N' in desired_direction:
        return str(desired_direction).lower().strip('n')    
    else:
        return str('n'+desired_direction).lower()

def Letter_To_Axis(desired_direction=''):
    negate=-1
    if ('X' in desired_direction or 'x' in desired_direction):
        return [Is_Negation(desired_direction),0,0]
    elif('Y' in desired_direction or 'y' in desired_direction):
        return [0,Is_Negation(desired_direction),0]
    elif('Z' in desired_direction or 'z' in desired_direction):
        return [0,0,Is_Negation(desired_direction)]

def Change_CTL_Shape():
    selection=cmd.ls(sl=1,tr=1)
    shape1=cmd.listRelatives(selection[0],s=1)
    for i in range(len(selection)-1):
        i+=1
        shape2=cmd.listRelatives(selection[i],s=1)
        if shape2 !=None:
            cmd.delete(shape2)
        cmd.parent(shape1,selection[i],add=1,s=1)

def Print_error(func_name ='defualt',error_massage='default'):
    print(func_name+'=========='+error_massage)

#send some array and the funcname and this check the lengh of each array and tell if the len is zero
def Array_check3D(array1=[],array2=[],array3=[],func_name=''):
    temp_array=[array1,array2,array3]
    Array_check_not_zero(temp_array,func_name)
def Array_check2D(array1=[],array2=[],func_name=''):
    temp_array=[array1,array2]
    Array_check_not_zero(temp_array,func_name)
def Array_check1D(array1=[],func_name=''):
    Array_check_not_zero(array1,func_name)

#Dont Use this Function Just Use Array_check()
def Array_check_not_zero(array_list=[],func_name='default'):
    for i,arr in enumerate(array_list):
        if( len(arr)==0):
            Print_error("array number %s is empty"%(i),func_name)

# give an array with some names and set the nameing convetion 
#out ---> array of names
def Set_Naming_Convention(temp_name_array=['Shoulder', 'Elbow', 'Wrist'],prefix='',suffix='',Same_Creation=False,joint_count=0):
    if Same_Creation==False:
        for index,jnt in enumerate(temp_name_array):
            temp_name_array[index]=prefix+jnt+suffix
        return temp_name_array
    else:
        temp_name=[]
        for index in range(joint_count):
            temp_name.append(prefix + temp_name_array[0]+ '_%s'%(index+1) + suffix)
        return temp_name


def Create_Locator_At_Location(obj_list=[]):
    if len(obj_list)!=0:
        spec_loc_arr=[]
        if len(obj_list)==1:
            sp_loc=cmd.spaceLocator()[0]
            spec_loc_arr.append(sp_loc)
            Move_obj(sp_loc,obj_list[0])
        else:    
            for s in obj_list:
                sp_loc=cmd.spaceLocator()[0]
                spec_loc_arr.append(sp_loc)
                Move_obj(sp_loc,s)
        
        return spec_loc_arr
        

#lock and hide the attro=ibute
def Lock_Hide(ctlname='',translate=0,rotate=0,scale=0,visibility=0):
    if translate:
        cmd.setAttr('%s.translateX'%(ctlname),k=0,l=1,cb=0)
        cmd.setAttr('%s.translateY'%(ctlname),k=0,l=1,cb=0)
        cmd.setAttr('%s.translateZ'%(ctlname),k=0,l=1,cb=0)
    if rotate:
        cmd.setAttr('%s.rotateX'%(ctlname),k=0,l=1,cb=0)
        cmd.setAttr('%s.rotateY'%(ctlname),k=0,l=1,cb=0)
        cmd.setAttr('%s.rotateZ'%(ctlname),k=0,l=1,cb=0)
    if scale:
        cmd.setAttr('%s.scaleX'%(ctlname),k=0,l=1,cb=0)
        cmd.setAttr('%s.scaleY'%(ctlname),k=0,l=1,cb=0)
        cmd.setAttr('%s.scaleZ'%(ctlname),k=0,l=1,cb=0)
    if visibility:
        cmd.setAttr('%s.visibility'%(ctlname),k=0,l=1,cb=0)

def Hide_Joints(jnts=[]):
    for jnt in jnts:
        cmd.setAttr('%s.drawStyle'%(jnt),2)

def Show_Joints(jnts=[]):
    for jnt in jnts:
        cmd.setAttr('%s.drawStyle'%(jnt),0)

def Hide_Locators(locs=[]):
    for loc in locs:
       cmd.setAttr("%sShape.visibility"%loc,0)

def Show_Locators(locs=[]):
    for loc in locs:
       cmd.setAttr("%sShape.visibility"%loc,1)


def Move_obj(obj='',destinatin=''):
    cnt=cmd.parentConstraint(destinatin,obj,mo=0,dc=1,dr=1)
    cmd.delete(cnt)

# types long double enum bool
def Make_Attribute(ctl='',at_type="double",Attr_name='',min=0,max=1,def_vall=0,enums=[]):
    if at_type=='enum':
        cmd.addAttr(ctl, ln=Attr_name, at = at_type,
                 dv=def_vall, keyable = True ,hxv=1,hnv=1,en='%s:%s:'%(enums[0],enums[1]))
    else:
        cmd.addAttr(ctl, ln=Attr_name, at = at_type,
                 dv=def_vall, keyable = True ,hxv=1,hnv=1,min=min,max=max)

#give an array of locator and create jnt based on locator position
#out ---> array of jnts
def Create_Joints(Locators_List=[],Name_List=[],prefix='default',suffix='_Jnt'):
    Array_check2D(Locators_List,Name_List,func_name="Create_Joints")
    jnts=[]
    if len(Locators_List)==len(Name_List):
        jnt_names=Set_Naming_Convention(temp_name_array=Name_List,prefix=prefix,suffix=suffix)
        cmd.select(cl=1)
        for index,loc in enumerate(Locators_List):
            cmd.select(cl=1)
            jnt_pos = cmd.getAttr('%s.t' % (loc))[0]
            jnts.append(cmd.joint(n=Name_List[index], p=[jnt_pos[0], jnt_pos[1], jnt_pos[2]]))
    else:
        Print_error("Create_Joints","Locator_List and Name_Lists lenght should be equal to each other")
    return jnts


# orient the joints
def Joint_Orienting(forward_axis='X',world_up_axis='Y',jnts=[],based_on_object=1,based_on_world=0,parenting=True):
    Array_check1D(jnts,"Joint_Orienting")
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

# duplicate the chain with correct new name
#out ---> array of new chain with new name
def Duplicate_Joints(jnts=[],suffix='_def'):
    Array_check1D(jnts,func_name='Dublicate_Joints')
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


def Fk_Setup(fk_jnts=[],ctl='',scale=0,target='',chain_together=True):
    Array_check1D(fk_jnts,func_name='Fk_Setup')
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
        Move_obj(gp,fk_jnts[index])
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
            Lock_Hide(Ctls[i],visibility=1)
        else:
            Lock_Hide(Ctls[i],scale=1,visibility=1)
#clean up hirarcht
    master_gp=cmd.group(w=1,em=1,n=target+'_FK_Gp')
    cmd.parent(Ctl_Gp[0],master_gp)
    jnt_gp=cmd.group(w=1,em=1,n=target+'_Jnt_Gp')
    cmd.parent(fk_jnts[0],jnt_gp)
    cmd.parent(jnt_gp,master_gp)
    return [master_gp,Ctl_Gp]


def Create_PoleVector(ik_jnts=[],pv_ctl='',ikh='',master_ctl=''):
    Array_check1D(ik_jnts,"Create_PoleVector")
    pv_ctl=cmd.rename(pv_ctl,ik_jnts[1]+'_PV_Ctl')
    pv_gp=cmd.group(pv_ctl,n=ik_jnts[1]+'_Pv_Gp',a=1,w=1)
    p1=cmd.xform( ik_jnts[0], q=1, t=1,ws=1)
    p2=cmd.xform( ik_jnts[1], q=1, t=1,ws=1)
    p3=cmd.xform( ik_jnts[2], q=1, t=1,ws=1)
    poly=cmd.polyCreateFacet(p=[(p1),(p2),(p3)])
    x=(p3[0]+p1[0])/2
    y=(p1[1]+p3[1])/2
    z=(p1[2]+p3[2])/2
    cmd.move(x,y,z,'%s.scalePivot'%(poly[0]),'%s.rotatePivot'%(poly[0]),rpr=1)
    cmd.scale(7,7,7,poly,r=1)
    point2=cmd.pointPosition(poly[0]+'.vtx[1]',w=1)
    print('=====================  %s  [ Error prone ik middle jnt location ]=========================='%(point2))
    if point2[2]<1 and point2[2]>=0:
        if 'Leg' in master_ctl:
            point2[2]+=5
            for jnt in ik_jnts:
                cmd.setAttr('%s.preferredAngleY'%(jnt),90)
        else:
            point2[2]-=-5
            for jnt in ik_jnts:
                cmd.setAttr('%s.preferredAngleY'%(jnt),-90)
    
    cmd.move(point2[0],point2[1],point2[2],pv_gp,a=1)
    cmd.delete(poly)
    cmd.poleVectorConstraint(pv_ctl,ikh)
    annotate=cmd.annotate(pv_ctl,tx=ik_jnts[0][0]+'_PV',p=point2)
    cmd.setAttr('%s.template'%(annotate),1)
    annotation_name=str(annotate).replace('Shape','')
    Move_obj(annotation_name,ik_jnts[1])
    jntorg=str(ik_jnts[1]).replace('_ik','')
    cmd.parent(annotation_name,jntorg)
    cmd.select(cl=1)
    Lock_Hide(pv_ctl,scale=1,visibility=1,rotate=1)
    if master_ctl!='':
        cmd.parent(pv_gp,master_ctl)
    cmd.setAttr('%s.rotateOrder'%(pv_ctl),cmd.getAttr('%s.rotateOrder'%(ik_jnts[1])))
    loc=Create_Locator_At_Location([pv_ctl])
    return loc

#ik handle 
#ik_type are these
# ikRPS
# ikSCS
def Create_IKH(ik_jnts=[],ctl=[],ik_type='ikRPS',start_ik=0,end_ik=-1,master_ctl='',is_advance=False):
    Array_check2D(ik_jnts,ctl,'Create_IKH')
    cmd.select(cl=1)
    ikh_ctl=ctl[0]
    dummy_loc=''
    if ik_type=='ikRPS':
        ikpv_ctl=ctl[1]
        first=ik_jnts[start_ik]
        last=ik_jnts[end_ik]
        ikhandle=cmd.ikHandle(sj=first,ee=last,n=ik_jnts[2]+'_RPS_IKH',sol='ikRPsolver')[0]
        cmd.parent(ikhandle,ikh_ctl)

        ########attention this create a bug with ik pin on wrist joint and create 180 degree rotation on ikh
        #### the reason is master ctl ik and ikhctl are have 180 degree diffrrent with ik_jnt after that pin lock ik is created 
        #### so i desable the blew line to ignore this bug
        ### just turn on axis dispaly on L and RR jnts to see the bug
        cmd.orientConstraint(ikh_ctl,ik_jnts[2],mo=1)
        cmd.setAttr('%s.visibility'%ikhandle,0)
        dummy_loc=Create_PoleVector(ik_jnts,ikpv_ctl,ikhandle,master_ctl)
    elif ik_type=='ikSCS':
        first=ik_jnts[start_ik]
        last=ik_jnts[end_ik]
        ikhandle=cmd.ikHandle(sj=first,ee=last,n=ik_jnts[2]+'_SCS_IKH',sol='ikSCsolver')[0]
        cmd.parent(ikhandle,ikh_ctl)
        cmd.orientConstraint(ikh_ctl,ikhandle,mo=1)
        cmd.setAttr('%s.visibility'%ikhandle,0)
    cmd.setAttr('%s.rotateOrder'%(ikh_ctl),cmd.getAttr('%s.rotateOrder'%(ik_jnts[-1])))
    Lock_Hide(ikh_ctl,scale=1,visibility=1)
    return dummy_loc

def Create_Extra_Transform(ik_jnts=[],prefix_name='',master_gp='',target=''):
    transform_gp=target+'Transform_Gp'
    t_list=[]
    if not cmd.objExists(transform_gp):
        cmd.group(w=1,em=1,n=transform_gp)
        cmd.parent(transform_gp,master_gp)
    child=None
    parent=None
    for i,jnt in enumerate(ik_jnts):
        transform=cmd.group(w=1,em=1,n=target+prefix_name+'_'+jnt)
        Move_obj(obj=transform,destinatin=jnt)
        if i==0:
            parent=transform
            cmd.parent(transform,transform_gp)
        else:
            child=transform
            cmd.parent(child,parent)
            parent=child
        t_list.append(transform)
    return t_list

def Create_Strechy_Ik(ctl='',transform=[],full_dis_ctl_node='',target=''):
    Attr_name='Strech'
    Make_Attribute(ctl=ctl,at_type="long",Attr_name=Attr_name,min=0,max=1,def_vall=0)
    low_jnt_distance_node=cmd.createNode('distanceBetween',n=target+'low_jnt_DB')
    cmd.connectAttr('%s.worldMatrix[0]'%(transform[-1]),'%s.inMatrix2'%(low_jnt_distance_node), f=1)
    cmd.connectAttr('%s.worldMatrix[0]'%(transform[1]),'%s.inMatrix1'%(low_jnt_distance_node), f=1)
    up_jnt_distance_node=cmd.createNode('distanceBetween',n=target+'up_jnt_DB')
    cmd.connectAttr('%s.worldMatrix[0]'%(transform[1]),'%s.inMatrix2'%(up_jnt_distance_node), f=1)
    cmd.connectAttr('%s.worldMatrix[0]'%(transform[0]),'%s.inMatrix1'%(up_jnt_distance_node), f=1)
    full_jnt_distance_node=cmd.createNode('addDoubleLinear',n=target+'full_jnt_ADL')
    cmd.connectAttr('%s.distance'%(low_jnt_distance_node),'%s.input1'%(full_jnt_distance_node), f=1)
    cmd.connectAttr('%s.distance'%(up_jnt_distance_node),'%s.input2'%(full_jnt_distance_node), f=1)
    stretch_MD_Node=cmd.createNode('multiplyDivide',n=target+'stretch_MD')
    cmd.setAttr('%s.operation'%(stretch_MD_Node),2)
    cmd.connectAttr('%s.distance'%(full_dis_ctl_node),'%s.input1X'%(stretch_MD_Node), f=1)
    cmd.connectAttr('%s.output'%(full_jnt_distance_node),'%s.input2X'%(stretch_MD_Node), f=1)
    stretch_condition_Node=cmd.createNode('condition',n=target+'stretch_CND')
    cmd.setAttr('%s.operation'%(stretch_condition_Node),2)
    cmd.setAttr('%s.colorIfFalseG'%(stretch_condition_Node),1)
    cmd.setAttr('%s.colorIfFalseR'%(stretch_condition_Node),1)
    cmd.setAttr('%s.colorIfTrueG'%(stretch_condition_Node),1)
    cmd.connectAttr('%s.outputX'%(stretch_MD_Node),'%s.colorIfTrueR'%(stretch_condition_Node), f=1)
    cmd.connectAttr('%s.distance'%(full_dis_ctl_node),'%s.firstTerm'%(stretch_condition_Node), f=1)
    cmd.connectAttr('%s.output'%(full_jnt_distance_node),'%s.secondTerm'%(stretch_condition_Node), f=1)
    stretch_blend_Node=cmd.createNode('blendTwoAttr',n=target+'stretch_BTA')
    cmd.connectAttr('%s.outColorR'%(stretch_condition_Node),'%s.input[1]'%(stretch_blend_Node), f=1)
    cmd.connectAttr('%s.outColorG'%(stretch_condition_Node),'%s.input[0]'%(stretch_blend_Node), f=1)
    cmd.connectAttr('%s.%s'%(ctl,Attr_name),'%s.attributesBlender'%(stretch_blend_Node), f=1)
    stretch_MD2_Node=cmd.createNode('multiplyDivide',n=target+'stretch_MD2')
    cmd.setAttr('%s.operation'%(stretch_MD2_Node),1)
    cmd.connectAttr('%s.distance'%(low_jnt_distance_node),'%s.input1X'%(stretch_MD2_Node), f=1)
    cmd.connectAttr('%s.distance'%(up_jnt_distance_node),'%s.input1Y'%(stretch_MD2_Node), f=1)
    cmd.connectAttr('%s.output'%(stretch_blend_Node),'%s.input2X'%(stretch_MD2_Node), f=1)
    cmd.connectAttr('%s.output'%(stretch_blend_Node),'%s.input2Y'%(stretch_MD2_Node), f=1)


def Create_Nudge_PV(ctl='',target=''):
    Attr_name='Nudge'
    Make_Attribute(ctl=ctl,at_type="double",Attr_name=Attr_name,min=-6500,max=6500,def_vall=0)
    nudge_MDL_Node=cmd.createNode('multDoubleLinear',n=target+'Nudge_MDL')
    cmd.setAttr('%s.input2'%(nudge_MDL_Node),0.001)
    cmd.connectAttr('%s.%s'%(ctl,Attr_name),'%s.input1'%(nudge_MDL_Node), f=1)
    nudge_low_ADL_Node=cmd.createNode('addDoubleLinear',n=target+'Nudge_low_ADL')
    cmd.connectAttr('%s.output'%(nudge_MDL_Node),'%s.input1'%(nudge_low_ADL_Node), f=1)
    cmd.connectAttr(target+'stretch_MD2.outputX','%s.input2'%(nudge_low_ADL_Node), f=1)
    nudge_up_ADL_Node=cmd.createNode('addDoubleLinear',n=target+'Nudge_up_ADL')
    cmd.connectAttr('%s.output'%(nudge_MDL_Node),'%s.input1'%(nudge_up_ADL_Node), f=1)
    cmd.connectAttr(target+'stretch_MD2.outputY','%s.input2'%(nudge_up_ADL_Node), f=1)


def Create_Lock_PV(ctl='',low_dis_ctl_node='',up_dis_ctl_node='',master_gp_name=''
                   ,mid_jnt='',end_jnt='',target=''):
    Attr_name='Lock'
    Make_Attribute(ctl=ctl,at_type="long",Attr_name=Attr_name,min=0,max=1,def_vall=0)
    Pin_low_blend_Node=cmd.createNode('blendTwoAttr',n=target+'Pin_Low_BTA')
    cmd.connectAttr('%s.%s'%(ctl,Attr_name),'%s.attributesBlender'%(Pin_low_blend_Node), f=1)
    cmd.connectAttr(target+'Nudge_low_ADL.output','%s.input[0]'%(Pin_low_blend_Node), f=1)
    cmd.connectAttr('%s.distance'%(low_dis_ctl_node),'%s.input[1]'%(Pin_low_blend_Node), f=1)
    Pin_up_blend_Node=cmd.createNode('blendTwoAttr',n=target+'Pin_Up_BTA')
    cmd.connectAttr('%s.%s'%(ctl,Attr_name),'%s.attributesBlender'%(Pin_up_blend_Node), f=1)
    cmd.connectAttr(target+'Nudge_up_ADL.output','%s.input[0]'%(Pin_up_blend_Node), f=1)
    cmd.connectAttr('%s.distance'%(up_dis_ctl_node),'%s.input[1]'%(Pin_up_blend_Node), f=1)
    scalecpmponsate_MD_Node=cmd.createNode('multiplyDivide',n=target+'Scale_All_MD')
    cmd.setAttr('%s.operation'%(scalecpmponsate_MD_Node),2)
    cmd.connectAttr('%s.output'%(Pin_up_blend_Node),'%s.input1X'%(scalecpmponsate_MD_Node), f=1)
    cmd.connectAttr('%s.output'%(Pin_low_blend_Node),'%s.input1Y'%(scalecpmponsate_MD_Node), f=1)
    cmd.connectAttr('%s.scaleX'%(master_gp_name),'%s.input2X'%(scalecpmponsate_MD_Node), f=1)
    cmd.connectAttr('%s.scaleX'%(master_gp_name),'%s.input2Y'%(scalecpmponsate_MD_Node), f=1)
    cmd.connectAttr('%s.outputX'%(scalecpmponsate_MD_Node),'%s.translateX'%(mid_jnt), f=1)
    cmd.connectAttr('%s.outputY'%(scalecpmponsate_MD_Node),'%s.translateX'%(end_jnt), f=1)
    #if we use mirror on L side joint to R side and use also mirror base on behaviour we should negate the final result to avoid any 180 deg rotation on R_leg_jnt
    if ctl[0][0]=="R" or ctl[0][0]=='r':
        Negate_R_MD_Node=cmd.createNode('multiplyDivide',n="R_"+target+'Negate_Res_MD')
        cmd.setAttr('%s.operation'%(Negate_R_MD_Node),1)
        cmd.setAttr('%s.input2X'%(Negate_R_MD_Node),-1)
        cmd.setAttr('%s.input2Y'%(Negate_R_MD_Node),-1)
        cmd.connectAttr('%s.outputX'%(scalecpmponsate_MD_Node),'%s.input1X'%(Negate_R_MD_Node), f=1)
        cmd.connectAttr('%s.outputY'%(scalecpmponsate_MD_Node),'%s.input1Y'%(Negate_R_MD_Node), f=1)
        cmd.connectAttr('%s.outputX'%(Negate_R_MD_Node),'%s.translateX'%(mid_jnt), f=1)
        cmd.connectAttr('%s.outputY'%(Negate_R_MD_Node),'%s.translateX'%(end_jnt), f=1)



def Create_Slide_PV(ctl='',transform=[],transform_distination=[],target=''):
    Attr_name='Slide'
    Make_Attribute(ctl=ctl,at_type="double",Attr_name=Attr_name,min=-6500,max=6500,def_vall=0)
    slide_condition_Node=cmd.createNode('condition',n=target+'slide_CND')
    cmd.setAttr('%s.operation'%(slide_condition_Node),2)
    cmd.connectAttr('%s.%s'%(ctl,Attr_name),'%s.firstTerm'%(slide_condition_Node), f=1)
    cmd.connectAttr('%s.translateX'%(transform[1]),'%s.colorIfFalseR'%(slide_condition_Node), f=1)
    cmd.connectAttr('%s.translateX'%(transform[-1]),'%s.colorIfTrueR'%(slide_condition_Node), f=1)
    little_offset_ADL_Node=cmd.createNode('addDoubleLinear',n=target+'little_offset_ADL')
    cmd.setAttr('%s.input2'%(little_offset_ADL_Node),0.1)
    cmd.connectAttr('%s.outColorR'%(slide_condition_Node),'%s.input1'%(little_offset_ADL_Node), f=1)
    Slide_MDL_Node=cmd.createNode('multDoubleLinear',n=target+'Slide_MDL')
    cmd.connectAttr('%s.%s'%(ctl,Attr_name),'%s.input1'%(Slide_MDL_Node), f=1)
    cmd.connectAttr('%s.output'%(little_offset_ADL_Node),'%s.input2'%(Slide_MDL_Node), f=1)
    Negate_MDL_Node=cmd.createNode('multDoubleLinear',n=target+'Negate_MDL')
    cmd.setAttr('%s.input2'%(Negate_MDL_Node),-1)
    cmd.connectAttr('%s.output'%(Slide_MDL_Node),'%s.input1'%(Negate_MDL_Node), f=1)
    Slide_low_ADL_Node=cmd.createNode('addDoubleLinear',n=target+'Slide_low_ADL')
    cmd.connectAttr('%s.translateX'%(transform[-1]),'%s.input1'%(Slide_low_ADL_Node), f=1)
    cmd.connectAttr('%s.output'%(Negate_MDL_Node),'%s.input2'%(Slide_low_ADL_Node), f=1)
    Slide_up_ADL_Node=cmd.createNode('addDoubleLinear',n=target+'Slide_up_ADL')
    cmd.connectAttr('%s.translateX'%(transform[1]),'%s.input1'%(Slide_up_ADL_Node), f=1)
    cmd.connectAttr('%s.output'%(Slide_MDL_Node),'%s.input2'%(Slide_up_ADL_Node), f=1)
    cmd.connectAttr('%s.output'%(Slide_up_ADL_Node),'%s.translateX'%(transform_distination[1]), f=1)
    cmd.connectAttr('%s.output'%(Slide_low_ADL_Node),'%s.translateX'%(transform_distination[-1]), f=1)

#Ik _setup for both sides
def Ik_Setup(ik_jnts=[],ctl=[],ik_type='ikRPS',target='default',start_ik=0,end_ik=-1,
             is_advance_ik=False):
    Array_check2D(ik_jnts,ctl,'Ik_Setup')
    dummy_loc=''
    #naming ctl and position that
    gp_suffix= "_Ik_Ctl_Gp"
    ctl_suffix="_IK_Ctl"
    master_ctl=cmd.rename(cmd.duplicate(ctl[0]),'Master_'+ik_jnts[0]+ctl_suffix)
    master_gp_name='Master_'+ik_jnts[0]+gp_suffix
    master_gp=cmd.group(master_ctl,n=master_gp_name,a=1,w=1)
    Move_obj(master_gp,ik_jnts[0])
    cmd.setAttr('%s.rotateOrder'%(master_ctl),cmd.getAttr('%s.rotateOrder'%(ik_jnts[0])))
    ikh_ctl=ctl[0]=cmd.rename(ctl[0],ik_jnts[-1]+ctl_suffix)
    ikh_gp=cmd.group(ctl[0],n=ik_jnts[-1]+gp_suffix,a=1,w=1)
    Move_obj(ikh_gp,ik_jnts[-1])
    pv_ctl=ik_jnts[1]+'_PV_Ctl'
    cmd.parent(ikh_gp,master_ctl)
    dummy_loc=Create_IKH(ik_jnts=ik_jnts,ctl=ctl,ik_type=ik_type,start_ik=start_ik,end_ik=end_ik,master_ctl=master_ctl,is_advance=is_advance_ik)
    cmd.parentConstraint(master_ctl,ik_jnts[0],mo=0)
    ########### these functions order is important for create all streachy nudge pin slide nodes 
    if is_advance_ik and ik_type=='ikRPS':
        pin_list=Create_Extra_Transform(ik_jnts=ik_jnts,prefix_name='Pin',master_gp=master_gp,target=target)
        slid_list=Create_Extra_Transform(ik_jnts=ik_jnts,prefix_name='Slide',master_gp=master_gp,target=target)
        full_ctl_distance_node=cmd.createNode('distanceBetween',n=target+'full_ctl_dis_DB')
        cmd.connectAttr('%s.worldMatrix[0]'%(master_ctl),'%s.inMatrix2'%(full_ctl_distance_node), f=1)
        cmd.connectAttr('%s.worldMatrix[0]'%(ikh_ctl),'%s.inMatrix1'%(full_ctl_distance_node), f=1)
        Create_Strechy_Ik(ctl=ikh_ctl,transform=pin_list,full_dis_ctl_node=full_ctl_distance_node,target=target)
        Create_Nudge_PV(ctl=ikh_ctl,target=target)
        low_ctl_distance_node=cmd.createNode('distanceBetween',n=target+'low_ctl_dis_DB')
        cmd.connectAttr('%s.worldMatrix[0]'%(pv_ctl),'%s.inMatrix1'%(low_ctl_distance_node), f=1)
        cmd.connectAttr('%s.worldMatrix[0]'%(ikh_ctl),'%s.inMatrix2'%(low_ctl_distance_node), f=1)
        up_ctl_distance_node=cmd.createNode('distanceBetween',n=target+'up_ctl_dis_DB')
        cmd.connectAttr('%s.worldMatrix[0]'%(master_ctl),'%s.inMatrix1'%(up_ctl_distance_node), f=1)
        cmd.connectAttr('%s.worldMatrix[0]'%(pv_ctl),'%s.inMatrix2'%(up_ctl_distance_node), f=1)
        Create_Lock_PV(ctl=pv_ctl,low_dis_ctl_node=low_ctl_distance_node,
                       up_dis_ctl_node=up_ctl_distance_node,master_gp_name=master_gp_name,
                       mid_jnt=ik_jnts[1],end_jnt=ik_jnts[-1],target=target)
        Create_Slide_PV(ctl=ikh_ctl,transform=slid_list,transform_distination=pin_list,target=target)
    ik_gp=cmd.group(w=1,em=1,n=target+'_ik_Jnt_Gp')
    cmd.parent(ik_jnts[0],ik_gp)
    cmd.parent(ik_gp,master_gp)
    Lock_Hide(master_ctl,scale=1,visibility=1)
    return [master_gp,dummy_loc]

def IK2FK(jnts=[],fk_jnt=[],ik_jnt=[],blend_ctl='',scaling=False,blender_name=''):
    ik = ''
    fk = '' 
    skin = ''
    just_ik=0
    if blender_name =='':
        just_ik=1
    # blender ctl name === L_Arm_ik2fk
    if just_ik==0:
        if blend_ctl!=jnts[0][0]+'_'+blender_name+'_ik2fk':
            blend_ctl = cmd.rename(blend_ctl,jnts[0][0]+'_'+blender_name+'_ik2fk')
        if blender_name=='Leg':
            attrName=blender_name+"_ik2fk"
        else:
        # attr Name === currentjntname_Arm_ik2fk
            attrName =jnts[0]+"_"+ blender_name+"_ik2fk"
            attrName=str(attrName).replace(jnts[0][0]+'_','')
    for i,jnt in enumerate(jnts):
        ik = ik_jnt[i]
        if just_ik==0:
            fk = fk_jnt[i]
        skin = jnt
        blendColors_rotate = cmd.createNode("blendColors", 
                                     n = "%s_R_BLEND"%skin )
        blendColors_translate = cmd.createNode("blendColors", 
                                     n = "%s_T_BLEND"%skin )
        if scaling:
            blendColors_scale = cmd.createNode("blendColors", 
                                     n = "%s_S_BLEND"%skin )
        
        if just_ik==1:
            cmd.setAttr('%s.blender'%blendColors_rotate,1)
            cmd.setAttr('%s.blender'%blendColors_translate,1)
            if scaling:
                cmd.setAttr('%s.blender'%blendColors_scale,1)

        attr_rotate = "rotate"
        attr_translate = "translate"
        attr_scale = "scale"

        cmd.connectAttr( "%s.%s"%(ik, attr_rotate),
                         "%s.color1"%blendColors_rotate, f=1)
        
        cmd.connectAttr( "%s.%s"%(ik, attr_translate),
                         "%s.color1"%blendColors_translate, f=1)
        if scaling:
            cmd.connectAttr( "%s.%s"%(ik, attr_scale),
                         "%s.color1"%blendColors_scale, f=1)
        if just_ik==0:
            cmd.connectAttr( "%s.%s"%(fk, attr_rotate), "%s.color2"%blendColors_rotate, f=1)
            cmd.connectAttr( "%s.%s"%(fk, attr_translate), "%s.color2"%blendColors_translate, f=1)
            if scaling:
                cmd.connectAttr( "%s.%s"%(fk, attr_scale), "%s.color2"%blendColors_scale, f=1)

        cmd.connectAttr( "%s.output"%blendColors_rotate, "%s.%s"%(skin, attr_rotate), f=1)
        cmd.connectAttr( "%s.output"%blendColors_translate, "%s.%s"%(skin, attr_translate), f=1)
        if scaling:
            cmd.connectAttr( "%s.output"%blendColors_scale, "%s.%s"%(skin, attr_scale), f=1)

        if just_ik==0:
            attrExists = cmd.attributeQuery(attrName, node = blend_ctl, exists = True)
            if not attrExists:
                cmd.addAttr(blend_ctl, ln=attrName, at = "double", dv=0, min=0, max=1, keyable = True)
            cmd.connectAttr( "%s.%s"%(blend_ctl, attrName), "%s.blender"%blendColors_rotate, f=1)
            cmd.connectAttr( "%s.%s"%(blend_ctl, attrName), "%s.blender"%blendColors_translate, f=1)
            if scaling:
                cmd.connectAttr( "%s.%s"%(blend_ctl, attrName), "%s.blender"%blendColors_scale, f=1)
    
    #hide fk and ik ctls based on ik2fk value
    if just_ik==0:
        rvs=cmd.createNode('reverse',n=blender_name+jnts[0]+'_Vis_RVS')
        # master_gp_name='Master_'+ik_jnts[0]+'_Ik_Ctl_Gp'
        cmd.connectAttr('%s.%s'%(blend_ctl,attrName),'Master_'+ik_jnt[0]+'_Ik_Ctl_Gp.visibility',f=1)
        cmd.connectAttr('%s.%s'%(blend_ctl,attrName),'%s.inputX'%(rvs),f=1)
        namegp=fk_jnt[0]+'_FK_Ctl_Gp'
        cmd.connectAttr('%s.outputX'%(rvs),'%s.visibility'%(namegp),f=1)
        if blender_name!='Finger':
            blend_gp=cmd.group(n=blend_ctl+'_Gp',a=1,w=1,em=1)
            cmd.parent(blend_ctl,blend_gp)
            negate=0
            if jnts[0][0]=='L':
                negate=1
            else:
                negate=-1
        if blender_name=='Arm':
            cmd.move(negate*11,20,0,blend_gp)
            cmd.scale(0.5,0.5,0.5,blend_gp)
        elif blender_name=='Leg':
            cmd.move(negate*6,1,0,blend_gp)
            cmd.scale(0.5,0.5,0.5,blend_gp)
        elif blender_name=='Finger' and 'pinky_1' in jnts[0]:
            blend_gp=cmd.group(n=blend_ctl+'_Gp',a=1,w=1,em=1)
            cmd.parent(blend_ctl,blend_gp)
            negate=0
            if jnts[0][0]=='L':
                negate=1
            else:
                negate=-1
            cmd.move(negate*13,20,0,blend_gp)
            cmd.scale(0.3,0.3,0.3,blend_gp)
        Lock_Hide(blend_ctl,scale=1,rotate=1,translate=1,visibility=1)

def IK2FKFootRole(jnts=[],fk_jnt=[],ik_jnt=[],blend_ctl='',scaling=False,blender_name=''):
    ik = ''
    fk = '' 
    skin = ''
    attrName=blender_name+"_ik2fk"
    cond_node=cmd.createNode('condition',n='L_'+blender_name+'_CND')
    cmd.setAttr('%s.operation'%(cond_node),0)
    cmd.setAttr('%s.secondTerm'%(cond_node),1)
    cmd.setAttr('%s.colorIfTrueR'%(cond_node),1)
    cmd.setAttr('%s.colorIfTrueG'%(cond_node),0)
    cmd.setAttr('%s.colorIfFalseR'%(cond_node),0)
    cmd.setAttr('%s.colorIfFalseG'%(cond_node),1)
    cmd.connectAttr ("%s.%s"%(blend_ctl, attrName),
                         '%s.firstTerm'%(cond_node),f=1)
    for i,jnt in enumerate(jnts):
        ik = ik_jnt[i]
        fk = fk_jnt[i]
        skin = jnt
        o_c=cmd.orientConstraint(fk,ik,skin,mo=1)[0]
        cmd.connectAttr ("%s.outColorR"%(cond_node),
                         '%s.%sW0'%(o_c,fk),f=1)
        cmd.connectAttr ("%s.outColorG"%(cond_node),
                         '%s.%sW1'%(o_c,ik),f=1)      
        p_c=cmd.pointConstraint(fk,ik,skin,mo=1)[0]
        cmd.connectAttr ("%s.outColorR"%(cond_node),
                         '%s.%sW0'%(p_c,fk),f=1)
        cmd.connectAttr ("%s.outColorG"%(cond_node),
                         '%s.%sW1'%(p_c,ik),f=1)  
        if scaling:
            s_c=cmd.scaleConstraint(fk,ik,skin,mo=1)[0]
            cmd.connectAttr ("%s.outColorR"%(cond_node),
                         '%s.%sW0'%(s_c,fk),f=1)
            cmd.connectAttr ("%s.outColorG"%(cond_node),
                         '%s.%sW1'%(s_c,ik),f=1)  


    #hide fk and ik ctls based on ik2fk value
    rvs=cmd.createNode('reverse',n=blender_name+jnts[0]+'_Vis_RVS')
    cmd.connectAttr('%s.%s'%(blend_ctl,attrName),jnt[0][0]+'_FootRole_P1_Gp.visibility',f=1)
    cmd.connectAttr('%s.%s'%(blend_ctl,attrName),'%s.inputX'%(rvs),f=1)
    cmd.connectAttr('%s.outputX'%(rvs),'%s.visibility'%(jnt[0][0]+'_FootRole_P2_Gp'),f=1)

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
    L_Jnt=Create_Joints(Locators,Name,prefix='L_',suffix='_Jnt')





    Joint_Orienting(forward_axis=forward_axis,world_up_axis=up_axis,jnts=L_Jnt,based_on_object=orient_obj,based_on_world=orient_world)
    L_ik_jnt=Duplicate_Joints(L_Jnt,suffix="_ik_Jnt")
    if just_ik==0:
        L_fk_jnt=Duplicate_Joints(L_Jnt,suffix="_fk_Jnt")
    # cmd.delete(all=1,ch=1)
    R_Jnt=Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_ik_jnt=Miror_Joints(jnt=L_ik_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    if just_ik==0:
        R_fk_jnt=Miror_Joints(jnt=L_fk_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    # cmd.delete(all=1,ch=1)
    ################################################################
    l_target=L_Jnt[0][0]+'_'+blender_name
    r_target=R_Jnt[0][0]+'_'+blender_name
    ################################################################
    if just_ik==0:
        Fk_Setup(fk_jnts=L_fk_jnt,ctl=fk_ctl1,target=l_target)
        # cmd.delete(all=1,ch=1)
        Fk_Setup(fk_jnts=R_fk_jnt,ctl=fk_ctl2,target=r_target)
        # cmd.delete(all=1,ch=1)
    L_dummy_loc_pv=Ik_Setup(ik_jnts=L_ik_jnt,ctl=ctls_ik1,ik_type=ik_type,target=l_target,start_ik=0,end_ik=-1,is_advance_ik=is_Advance)[1]
    # cmd.delete(all=1,ch=1)
    R_dummy_loc_pv=Ik_Setup(ik_jnts=R_ik_jnt,ctl=ctls_ik2,ik_type=ik_type,target=r_target,start_ik=0,end_ik=-1,is_advance_ik=is_Advance)[1]
    # cmd.delete(all=1,ch=1)
    if just_ik==0:
        IK2FK(jnts=L_Jnt,fk_jnt=L_fk_jnt,ik_jnt=L_ik_jnt,blend_ctl=blend_ctl1,blender_name=blender_name)
        # cmd.delete(all=1,ch=1)
        IK2FK(jnts=R_Jnt,fk_jnt=R_fk_jnt,ik_jnt=R_ik_jnt,blend_ctl=blend_ctl2,blender_name=blender_name)
        # cmd.delete(all=1,ch=1)
    else:
        IK2FK(jnts=L_Jnt,ik_jnt=L_ik_jnt,blender_name='')
        # cmd.delete(all=1,ch=1)
        IK2FK(jnts=R_Jnt,ik_jnt=R_ik_jnt,blender_name='')
        # cmd.delete(all=1,ch=1)
    for i,jnt in enumerate(L_Jnt):
        cmd.setAttr("%s.drawStyle"%(L_ik_jnt[i]),2)
        cmd.setAttr("%s.drawStyle"%(R_ik_jnt[i]),2)
        if just_ik==0:
            cmd.setAttr("%s.drawStyle"%(L_fk_jnt[i]),2)
            cmd.setAttr("%s.drawStyle"%(R_fk_jnt[i]),2)

    #####Create Dummy locator for each org joint  and parent them to each joint for ik2fk converotr
    L_dummy_locator=Create_Locator_At_Location(L_Jnt)
    for i in range(len(L_Jnt)):
        cmd.parent(L_dummy_locator[i],L_Jnt[i])

    R_dummy_locator=Create_Locator_At_Location(R_Jnt)
    for i in range(len(R_Jnt)):
        cmd.parent(R_dummy_locator[i],R_Jnt[i])

    #####Create Dummy locator for pv ctl  and parent it to mid fk joint joint for ik2fk converotr
    cmd.parent(L_dummy_loc_pv,L_fk_jnt[1])
    cmd.parent(R_dummy_loc_pv,R_fk_jnt[1])

def Create_loc(loc_poses=[],name=''):
        loc_gp=cmd.group(a=1,n=name,em=1,w=1)
        for i in loc_poses:
            loc=cmd.spaceLocator()
            cmd.move(float(i[0]),float(i[1]),float(i[2]),loc,a=1)
            cmd.scale(0.2,0.2,0.2,loc,xyz=1,)
            cmd.parent(loc,loc_gp)

def Ceate_Locator_at_position(name='',obj=''):
    loc=cmd.spaceLocator(n=name)
    Move_obj(loc,obj)
    return loc

#Dont use this func
def ReadFile(file_path='',name=''):
    loc_arr=[]
    locs=[]
    with open(file_path,'r') as f:
        [loc_arr.append(line) for line in f.readlines()]
    for l in loc_arr:
        l=l.replace('\n','')
        l=l.replace('[','')
        l=l.replace(']','')
        locs.append(l.split(','))
    Create_loc(loc_poses=locs,name=name)

#Dont use this func unlless you know what you are doing
def Path_Setup():
    folder_name='Fast_Rig'
    m_path=os.path.join(os.path.expanduser('~'),'maya','scripts',folder_name)
    m_folder=''
    try:
        os.mkdir(m_path)
        m_folder=os.path.join(os.path.expanduser('~'),'maya','scripts',folder_name)
        print(m_folder)
    except:
        m_folder=os.path.join(os.path.expanduser('~'),'maya','scripts',folder_name)
        print("folder is exist")
    return m_folder
#This functions are just for create locators for Specific Body part and to create .txt for locs positions
def save_loc_pos_to_file(filename='',path=''):
    file_path=os.path.join(path,filename)
    logfile = open(file_path, 'w')
    sel=cmd.ls(sl=1)
    for s in sel:
        logfile.write(str(cmd.xform(s, q=1, t=1,ws=1))+'\n')
    logfile.close()
#This functions are just for create locators for Specific Body part and to create .txt for locs positions
def Write_Hand_Loc_File():
    m_FN_Hand_Locator_pos='Hand.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_FN_Hand_Locator_pos,folder_path)
#This functions are just for create locators for Specific Body part and to create .txt for locs positions
def Write_Leg_Loc_File():
    m_FN_Leg_Locator_pos='Leg.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_FN_Leg_Locator_pos,folder_path)
#This functions are just for create locators for Specific Body part and to create .txt for locs positions
def Write_finger_Loc_File():
    m_FN_Fingers_Locator_pos='Fingers.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_FN_Fingers_Locator_pos,folder_path)

#This functions are just for create locators for Specific Body part and to create .txt for locs positions
def Write_FootRoleV2_Loc_File():
    m_FN_FootRole_Locator_pos='FootRoleV2.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_FN_FootRole_Locator_pos,folder_path)

#This functions are just for create locators for Specific Body part and to create .txt for locs positions
def Write_FootRole_Loc_File():
    m_FN_FootRole_Locator_pos='FootRole.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_FN_FootRole_Locator_pos,folder_path)

def Write_Clavical_Loc_File():
    m_Clavical_Locator_pos='Clavical.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_Clavical_Locator_pos,folder_path)


#Use this func freely
def Create_init_Locs(Body_part=1):
    if Body_part==1:
        m_FN_Fingers_Locator_pos='Fingers.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','Fast_Rig',m_FN_Fingers_Locator_pos)
        ReadFile(m_path,'Finger_loc_gp')
    elif Body_part==2:
        m_FN_Leg_Locator_pos='Leg.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','Fast_Rig',m_FN_Leg_Locator_pos)
        ReadFile(m_path,'Leg_loc_gp')
    elif Body_part==3:
        m_FN_Hand_Locator_pos='Hand.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','Fast_Rig',m_FN_Hand_Locator_pos)
        ReadFile(m_path,'Hand_loc_gp')
    elif Body_part==4:
        # m_FN_FootRole_Locator_pos='FootRole.txt'
        # m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','Fast_Rig',m_FN_FootRole_Locator_pos)
        # ReadFile(m_path,'FootRole_loc_gp')
        m_FN_FootRole_Locator_pos='FootRoleV2.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','Fast_Rig',m_FN_FootRole_Locator_pos)
        ReadFile(m_path,'FootRoleV2_loc_gp')
    elif Body_part==5:
        m_Clavical_Locator_pos='Clavical.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','Fast_Rig',m_Clavical_Locator_pos)
        ReadFile(m_path,'Clavical_loc_gp')

def Init_All_Locs():
    Create_init_Locs(1)
    Create_init_Locs(2)
    Create_init_Locs(3)
    Create_init_Locs(4)
    Create_init_Locs(5)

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
    L_Jnt=Create_Joints(locators,name_array,prefix='L_',suffix='_Jnt')
    Joint_Orienting(forward_axis=forward_axis,
                    world_up_axis=up_axis,jnts=L_Jnt,
                    based_on_object=orient_obj,
                    based_on_world=orient_world)
    L_ik_jnt=Duplicate_Joints(L_Jnt,suffix="_ik_Jnt")
    L_fk_jnt=Duplicate_Joints(L_Jnt,suffix="_fk_Jnt")
    # cmd.delete(all=1,ch=1)
    R_jnt=Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_ik_jnt=Miror_Joints(jnt=L_ik_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_fk_jnt=Miror_Joints(jnt=L_fk_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    # cmd.delete(all=1,ch=1)
    cmd.parent(Fk_Setup(L_fk_jnt,fk_ctl1,1)[0],L_fk_gp)
    # cmd.delete(all=1,ch=1)
    cmd.parent(Fk_Setup(R_fk_jnt,fk_ctl2,1)[0],R_fk_gp)
    # cmd.delete(all=1,ch=1)
    cmd.parent(Ik_Setup(ik_jnts=L_ik_jnt,ctl=ctls_ik1,ik_type=ik_type,target=blender_name,start_ik=start_ik,end_ik=end_ik,is_advance_ik=False)[0],L_ik_gp)
    # cmd.delete(all=1,ch=1)
    cmd.parent(Ik_Setup(ik_jnts=R_ik_jnt,ctl=ctls_ik2,ik_type=ik_type,target=blender_name,start_ik=start_ik,end_ik=end_ik,is_advance_ik=False)[0],R_ik_gp)
    # cmd.delete(all=1,ch=1)
    IK2FK(jnts=L_Jnt,fk_jnt=L_fk_jnt,ik_jnt=L_ik_jnt,blend_ctl=blend_ctl1,scaling=True,blender_name=blender_name)
    # cmd.delete(all=1,ch=1)
    IK2FK(jnts=R_jnt,fk_jnt=R_fk_jnt,ik_jnt=R_ik_jnt,blend_ctl=blend_ctl2,scaling=True,blender_name=blender_name)
    # cmd.delete(all=1,ch=1)
    Hide_Joints(L_fk_jnt)
    Hide_Joints(L_ik_jnt)
    Hide_Joints(R_fk_jnt)
    Hide_Joints(R_ik_jnt)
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
    # cmd.delete(all=1,ch=1)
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
    Move_obj(l_wrist_ctl_gp,'L_Wrist_Jnt')
    r_wrist_ctl_gp=cmd.group(n='r_wrist_ctl_gp',w=1,em=1)
    cmd.parent(r_wrist_ctl,r_wrist_ctl_gp)
    Move_obj(r_wrist_ctl_gp,'R_Wrist_Jnt')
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
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=left_attr,min=-90,max=90)
    cmd.connectAttr( "%s.%s"%(rolectl,left_attr),
                     "%s.rotateY"%(jnts[0]), f=1)
    # cmd.delete(all=1,ch=1)
    right_attr='Outter_Rotate'
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=right_attr,min=-90,max=90)
    cmd.connectAttr( "%s.%s"%(rolectl,right_attr),
                     "%s.rotateY"%(jnts[1]), f=1)
    # cmd.delete(all=1,ch=1)
    cmd.connectAttr( "%s.%s"%(rolectl,'rotateY'),
                     "%s.rotateY"%(jnts[2]), f=1)
    # cmd.delete(all=1,ch=1)
    toe_attr='Toe_Rotate'
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=toe_attr,min=-90,max=90)
    cmd.connectAttr( "%s.%s"%(rolectl,toe_attr),
                     "%s.rotateY"%(jnts[3]), f=1)
    # cmd.delete(all=1,ch=1)
    blend_role_up='Blend_Role_Up'
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=blend_role_up,min=0,max=1)
    blend_degree='Blend_Degree'
    blend_deg=60
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=blend_degree,min=0,max=blend_deg,def_vall=30)
    # cmd.delete(all=1,ch=1)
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
    # cmd.delete(all=1,ch=1)
    positive_jnt1=jnts[4]
    positive_jnt2=jnts[3]
    negetive_jnt=jnts[2]
    # cmd.delete(all=1,ch=1)
    node2=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node2,2)
    cmd.setAttr('%s.colorIfFalseR'%node2,0)
    # cmd.delete(all=1,ch=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.firstTerm"%node2, f=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.colorIfFalseG"%node2, f=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.colorIfTrueR"%node2, f=1)
    # cmd.delete(all=1,ch=1)
    node3=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node3,3)
    # cmd.delete(all=1,ch=1)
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
    # cmd.delete(all=1,ch=1)
    mdnode=cmd.createNode('multiplyDivide',n=rolectl+'_MD')
    cmd.setAttr('%s.operation'%mdnode,1)
    cmd.connectAttr( '%s.outColorR'%(node4),
                     '%s.input1X'%mdnode, f=1)
    cmd.connectAttr( '%s.outColorG'%(node4),
                     '%s.input2X'%mdnode, f=1)
    # cmd.delete(all=1,ch=1)
    cmd.connectAttr( '%s.outputX'%(mdnode),
                     '%s.secondTerm'%node3, f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.colorIfFalseR'%node3, f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.colorIfTrueG'%node3, f=1)
    # cmd.delete(all=1,ch=1)
    cmd.connectAttr( "%s.outColorR"%(node2),
                     "%s.firstTerm"%node3, f=1)
    cmd.connectAttr( "%s.outColorR"%(node2),
                     "%s.colorIfFalseG"%node3, f=1)
    cmd.connectAttr( "%s.outColorR"%(node2),
                     "%s.colorIfTrueR"%node3, f=1)
    cmd.connectAttr( "%s.outColorG"%(node2),
                    "%s.rotateX"%(negetive_jnt),
                    f=1)
    # cmd.delete(all=1,ch=1)
    pnode1=cmd.createNode('plusMinusAverage',n=rolectl+'_PMA')
    cmd.setAttr('%s.operation'%pnode1,2)
    cmd.connectAttr( "%s.outColorR"%(node3),
                    "%s.input1D[0]"%(pnode1),
                    f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.input1D[1]'%pnode1, f=1)
    # cmd.delete(all=1,ch=1)
    pnode2=cmd.createNode('plusMinusAverage',n=rolectl+'_PMA')
    cmd.setAttr('%s.operation'%pnode2,2)
    cmd.connectAttr( "%s.outColorG"%(node3),
                    "%s.input1D[0]"%(pnode2),
                    f=1)
    cmd.connectAttr( "%s.output1D"%(pnode1),
                    "%s.input1D[1]"%(pnode2),
                    f=1)
    # cmd.delete(all=1,ch=1)
    cmd.connectAttr( "%s.output1D"%(pnode1),
                    "%s.rotateX"%(positive_jnt2),
                    f=1)
    cmd.connectAttr( "%s.output1D"%(pnode2),
                    "%s.rotateX"%(positive_jnt1),
                    f=1)
    Lock_Hide(ctlname=rolectl,translate=1,scale=1,visibility=1)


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
    L_Jnt=Create_Joints(locators,name_array,prefix='L_',suffix='_Jnt')
    dummy_jnt_orient=[L_Jnt[6],L_Jnt[7]]
    Joint_Orienting(forward_axis=forward_axis,
                    world_up_axis=world_up_axis,jnts=dummy_jnt_orient,
                    based_on_object=1,
                    based_on_world=0)
    # cmd.delete(all=1,ch=1)
    #name correction bc these L_Jnt has some '|' int 0 till 5 indexes
    for i,jnt in enumerate(L_Jnt):
        L_Jnt[i]=str(jnt).replace('|','')
    cmd.parent(L_Jnt[1],L_Jnt[0])
    cmd.parent(L_Jnt[2],L_Jnt[1])
    cmd.parent(L_Jnt[3],L_Jnt[2])
    cmd.parent(L_Jnt[4],L_Jnt[3])
    cmd.parent(L_Jnt[5],L_Jnt[4])
    cmd.parent(L_Jnt[6],L_Jnt[5])
    # cmd.delete(all=1,ch=1)
    Miror_Joints(jnt=L_Jnt[0],Behavoir=1,
                       last_prefix='L_',new_prefix='R_',
                       Axis=mirror_axis)
    R_Jnt=[]
    for i,jnt in enumerate(L_Jnt):
        R_Jnt.append(str(jnt).replace('L_','R_'))
    # cmd.delete(all=1,ch=1)
    Foot_Role_SetupV2(jnts=L_Jnt,rolectl=role_ctl1)
    # cmd.delete(all=1,ch=1)
    Foot_Role_SetupV2(jnts=R_Jnt,rolectl=role_ctl2)
    L_fk_jnt=[L_Jnt[6],L_Jnt[7]]
    R_fk_jnt=[R_Jnt[6],R_Jnt[7]]
    Fk_Setup(L_fk_jnt,fk_ctl1,1,target='L_foot_'+suffix)
    # cmd.delete(all=1,ch=1)
    Fk_Setup(R_fk_jnt,fk_ctl2,1,target='R_foot_'+suffix)
    cmd.parent('%s_FK_Ctl_Gp'%(L_Jnt[6]),L_Jnt[5])
    cmd.orientConstraint(L_Jnt[3],'%s_FK_Ctl_Gp'%(L_Jnt[6]),mo=1)
    cmd.parent('%s_FK_Ctl_Gp'%(R_Jnt[6]),R_Jnt[5])
    cmd.orientConstraint(R_Jnt[3],'%s_FK_Ctl_Gp'%(R_Jnt[6]),mo=1)
    # cmd.delete(all=1,ch=1)
    cmd.select(cl=1)
    Hide_Joints(jnts=L_Jnt)
    Hide_Joints(jnts=R_Jnt)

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
    # cmd.delete(all=1,ch=1)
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
    Show_Joints(L_Jnt)
    Show_Joints(R_Jnt)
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
    IK2FKFootRole(jnts=L_Jnt,fk_jnt=L_P2_Jnt,ik_jnt=L_P1_Jnt,blend_ctl='L_Leg_ik2fk',scaling=True,blender_name='Leg')
    IK2FKFootRole(jnts=R_Jnt,fk_jnt=R_P2_Jnt,ik_jnt=R_P1_Jnt,blend_ctl='R_Leg_ik2fk',scaling=True,blender_name='Leg')

def Clavical_Rig(ctl=''):
    name=['Clavical']
    clavical_Locator=cmd.listRelatives('Clavical_loc_gp',c=1)
    fk_clav_ctl1=cmd.duplicate(ctl)
    fk_clav_ctl2=cmd.duplicate(fk_clav_ctl1)
    fk_clav_ctl1 = cmd.rename(fk_clav_ctl1,'L_Clavical_fk')
    fk_clav_ctl2 = cmd.rename(fk_clav_ctl2,'R_Clavical_fk')
    # cmd.delete(all=1,ch=1)
    L_Jnt=Create_Joints(clavical_Locator,name,prefix='L_',suffix='_Jnt')
    # cmd.delete(all=1,ch=1)
    R_jnt=Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis='YZ')
    # cmd.delete(all=1,ch=1)
    Fk_Setup(L_Jnt,fk_clav_ctl1,1,target='L_Clavical')
    # cmd.delete(all=1,ch=1)
    Fk_Setup(R_jnt,fk_clav_ctl2,1,target='R_Clavical')
    # cmd.delete(all=1,ch=1)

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

def Pure_Axis_Letter(axis_letter='Nx'):
    if ('N' in axis_letter or 'n' in axis_letter):
        if ('X' in axis_letter or 'x' in axis_letter):
            return 'x'
        elif('Y' in axis_letter or 'y' in axis_letter):
            return 'y'
        elif('Z' in axis_letter or 'z' in axis_letter):
            return 'z'
    else:
        return axis_letter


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
            Make_Attribute(ctl=ctl,at_type='double',Attr_name=attrName,min=-720,max=720,def_vall=0)
    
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
    Move_obj(mastergp,start_jnt)
    cmd.pointConstraint(start_jnt,mastergp)
    cmd.pointConstraint(end_jnt,end,mo=0)
    if methode_number==0:
        cmd.orientConstraint(Roler_jnt,end,mo=1)
        cmd.aimConstraint(end,start,mo=0,aim=Letter_To_Axis(forward_axis),
                      u=Letter_To_Axis(up_axis),wut='object',wuo=mastergp,sk=str(Pure_Axis_Letter(forward_axis)).lower())
    else:
        cmd.pointConstraint(end_jnt,Role_end_correction_gp,mo=0)
        cmd.orientConstraint(start_jnt,Role_end_correction_gp,mo=1)
        cmd.orientConstraint(Role_end_corrector,end,mo=1)
        axes=Pure_Axis_Letter(str(forward_axis).lower())
        if add_atribiot_rotator:
            cmd.connectAttr('%s.%s'%(ctl,attrName),'%s.r%s'%(Role_end_corrector,axes))
        else:
            cmd.connectAttr('%s.r%s'%(ctl,axes),'%s.r%s'%(Role_end_corrector,axes))
        cmd.aimConstraint(end,start,mo=0,aim=Letter_To_Axis(forward_axis),
                      u=Letter_To_Axis(up_axis),wut='object',wuo=mastergp)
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
                 ,target_name='Wrist',role_count=3,forward_axis='X',up_axis='z',methode_number=1,ctl='curve5',rotate_order=4,add_atribiot_rotator=False)
    r_wrist_role=Create_Roler(start_jnt='R_Elbow_Jnt',end_jnt='R_Wrist_Jnt',Roler_jnt='R_Wrist_Jnt',
                 target_name='Wrist',role_count=3,forward_axis='nX',up_axis='z',methode_number=1,ctl='curve6',rotate_order=4,add_atribiot_rotator=False)
    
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
    cmd.aimConstraint('L_Tigh_Jnt','L_Foot_Jnt',mo=0,aim=Letter_To_Axis('nx'),
                      u=Letter_To_Axis('Z'),wut='object',wuo='L_Tigh_Jnt',sk=str(Pure_Axis_Letter('x')).lower())
    cmd.aimConstraint('R_Tigh_Jnt','R_Foot_Jnt',mo=0,aim=Letter_To_Axis('x'),
                      u=Letter_To_Axis('Z'),wut='object',wuo='R_Tigh_Jnt',sk=str(Pure_Axis_Letter('x')).lower())
    
    l_leg_role=[l_Leg_role[0],l_Leg_role[1],l_Leg_role[2],l_Leg_role[3],l_ankel_role[0],l_ankel_role[1],l_ankel_role[2],l_ankel_role[3],l_ankel_role[4]]
    r_leg_role=[r_Leg_role[0],r_Leg_role[1],r_Leg_role[2],r_Leg_role[3],r_ankel_role[0],r_ankel_role[1],r_ankel_role[2],r_ankel_role[3],r_ankel_role[4]]
    return [l_leg_role,r_leg_role]


#1=ctl
#2=w_loc
#3=l_loc
#dont name locators and enus the same as each other
#how to use naming ===>wl='w' ll='l' or anything but not the same as enums attrs
# Switch_Space(ctl=selection[0],world_sl=selection[1],local_sl=selection[2],attr_name="Switch"
#             ,enums=['world','pelvise'],b_Snap=True,Do_It_On_Gp=True,auto_rotate=False)
def Switch_Space(ctl='',world_sl='',local_sl='',attr_name='Space',enums=['World','Local'],
                b_Snap=True,Do_It_On_Gp=True,auto_rotate=False,gp_name=''):
    gp=''
    worker=''
    if Do_It_On_Gp:
        if(auto_rotate==True):
            gp=gp_name
        else:
            gp=cmd.listRelatives(ctl,p=1)
        worker=gp
    else:
        worker=ctl
    if worker:
        Make_Attribute(ctl=ctl,at_type='enum',Attr_name=attr_name,enums=enums)
        if(auto_rotate==True):
            pc=cmd.orientConstraint(world_sl,local_sl,worker,mo= (not b_Snap))[0]
        else:
            pc=cmd.parentConstraint(world_sl,local_sl,worker,mo= (not b_Snap))[0]
        cond_node=cmd.createNode('condition',n=ctl+'_CND')
        cmd.setAttr('%s.operation'%(cond_node),0)
        cmd.setAttr('%s.secondTerm'%(cond_node),0)
        cmd.setAttr('%s.colorIfTrueR'%(cond_node),1)
        cmd.setAttr('%s.colorIfTrueG'%(cond_node),0)
        cmd.setAttr('%s.colorIfFalseR'%(cond_node),0)
        cmd.setAttr('%s.colorIfFalseG'%(cond_node),1)
        cmd.connectAttr ("%s.%s"%(ctl, attr_name),
                             '%s.firstTerm'%(cond_node),f=1)
        cmd.connectAttr ("%s.outColorR"%(cond_node),
                             '%s.%sW0'%(pc,world_sl),f=1)
        cmd.connectAttr ("%s.outColorG"%(cond_node),
                              '%s.%sW1'%(pc,local_sl),f=1)      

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
    l_loc_pel=Ceate_Locator_at_position(name='L_Pelvise_loc',obj='L_Leg_Jnt')[0]
    l_loc_foot=Ceate_Locator_at_position(name='L_Foot_loc',obj='L_Foot_Jnt')[0]
    r_loc_pel=Ceate_Locator_at_position(name='R_Pelvise_loc',obj='R_Leg_Jnt')[0]
    r_loc_foot=Ceate_Locator_at_position(name='R_Foot_loc',obj='R_Foot_Jnt')[0]
    l_loc_ctl=cmd.duplicate(selection[0])[0]
    l_ctl_loc_gp=cmd.group(n='L_Loc_Ctl_Gp',w=1,em=1)
    cmd.parent(l_loc_ctl,l_ctl_loc_gp)
    Move_obj(l_ctl_loc_gp,l_loc_foot)
    cmd.scale(0.3,0.3,0.3,l_ctl_loc_gp)
    cmd.parent(l_loc_foot,l_loc_ctl)
    cmd.parentConstraint(l_loc_ctl,l_loc_foot,mo=1)
    r_loc_ctl=cmd.duplicate(selection[0])[0]
    r_ctl_loc_gp=cmd.group(n='R_Loc_Ctl_Gp',w=1,em=1)
    cmd.parent(r_loc_ctl,r_ctl_loc_gp)
    Move_obj(r_ctl_loc_gp,r_loc_foot)
    cmd.scale(0.3,0.3,0.3,r_ctl_loc_gp)
    cmd.parent(r_loc_foot,r_loc_ctl)
    cmd.parentConstraint(r_loc_ctl,r_loc_foot,mo=1)
    cmd.parent(l_loc_pel,'Master_L_Leg_ik_Jnt_IK_Ctl')
    cmd.parent(l_ctl_loc_gp,'Master_L_Leg_ik_Jnt_Ik_Ctl_Gp')
    cmd.parent(r_loc_pel,'Master_R_Leg_ik_Jnt_IK_Ctl')
    cmd.parent(r_ctl_loc_gp,'Master_R_Leg_ik_Jnt_Ik_Ctl_Gp')
    Switch_Space(ctl='L_Foot_ik_Jnt_IK_Ctl',world_sl=l_loc_pel,local_sl=l_loc_foot,attr_name="Space_Switch"
            ,enums=['World','foot'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=False )
    Switch_Space(ctl='R_Foot_ik_Jnt_IK_Ctl',world_sl=r_loc_pel,local_sl=r_loc_foot,attr_name="Space_Switch"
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
    Lock_Hide(l_loc_ctl,scale=1,visibility=1)
    Lock_Hide(r_loc_ctl,scale=1,visibility=1)
    # Create_Legs_Twisters()
    list_of_rolers_legs=Create_Legs_Roler()
    L_folicol_jnt=Create_Ribbon_Bendy_for_limb(ribbon_name='L_Leg',direction='z',devision=10,lenght=10,is_horizontal=True,jnt_f='X',jnt_up='Y',ctl_mode=0,ctl_radius=1,
                                 target_name='L_Ribbon_Leg',cubic_parenting=False,chain_together=False,scaling=True,
                                 in_between_ctls_stay_between_parents=True,main_jnts=['L_Leg_Jnt','L_Tigh_Jnt','L_Foot_Jnt'])
    
    R_folicol_jnt=Create_Ribbon_Bendy_for_limb(ribbon_name='R_Leg',direction='nz',devision=10,lenght=10,is_horizontal=True,jnt_f='nX',jnt_up='Y',ctl_mode=0,ctl_radius=1,
                                 target_name='R_Ribbon_Leg',cubic_parenting=False,chain_together=False,scaling=True,
                                 in_between_ctls_stay_between_parents=True,main_jnts=['R_Leg_Jnt','R_Tigh_Jnt','R_Foot_Jnt'])

    L_folicol_names_jnt=['Org_Tigh','Org_Tigh_Role1','Org_Tigh_Role2','Org_Tigh_Role3','Org_Knee','Org_Ankel_Role1','Org_Ankel_Role2','Org_Ankel_Role3','Org_Foot']
    R_folicol_names_jnt=['Org_Tigh','Org_Tigh_Role1','Org_Tigh_Role2','Org_Tigh_Role3','Org_Knee','Org_Ankel_Role1','Org_Ankel_Role2','Org_Ankel_Role3','Org_Foot']
    
    L_Org_Jnts=Create_Joints(Locators_List=L_folicol_jnt,Name_List=L_folicol_names_jnt,prefix='L_',suffix='_Jnt')
    
    R_Org_Jnts=Create_Joints(Locators_List=R_folicol_jnt,Name_List=R_folicol_names_jnt,prefix='R_',suffix='_Jnt')
    
    Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chain(Orginal_chain=L_Org_Jnts,transform_chain1=L_folicol_jnt,at_t_chain1=True,at_s_chain1=True,transform_chain2=list_of_rolers_legs[0],at_r_chain2=True)

    Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chain(Orginal_chain=R_Org_Jnts,transform_chain1=R_folicol_jnt,at_t_chain1=True,at_s_chain1=True,transform_chain2=list_of_rolers_legs[1],at_r_chain2=True)
    ##############manual twiking for better rotation in elbow
    L_knee_correction_rotation=cmd.orientConstraint('L_Ankel_Role_Start','L_Leg_Role_End','L_Org_Knee_Jnt',mo=0)[0]
    R_knee_correction_rotation=cmd.orientConstraint('R_Ankel_Role_Start','R_Leg_Role_End','R_Org_Knee_Jnt',mo=0)[0]
    cmd.setAttr('%s.L_Ankel_Role_StartW0'%(L_knee_correction_rotation),4)
    cmd.setAttr('%s.R_Ankel_Role_StartW0'%(R_knee_correction_rotation),4)
    Hide_Joints(L_folicol_jnt)
    Hide_Joints(R_folicol_jnt)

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
    l_loc_elbow=Ceate_Locator_at_position(name='L_Elbow_loc',obj='L_Elbow_Jnt')[0]
    l_loc_wrist=Ceate_Locator_at_position(name='L_Wrist_loc',obj='L_Wrist_Jnt')[0]
    r_loc_elbow=Ceate_Locator_at_position(name='R_Elbow_loc',obj='R_Elbow_Jnt')[0]
    r_loc_wrist=Ceate_Locator_at_position(name='R_Wrist_loc',obj='R_Wrist_Jnt')[0]
    cmd.parent(l_loc_elbow,'L_Elbow_Jnt')
    cmd.parent(r_loc_elbow,'R_Elbow_Jnt')
    cmd.parent(l_loc_wrist,'L_Wrist_Jnt')
    cmd.parent(r_loc_wrist,'R_Wrist_Jnt')
    Switch_Space(ctl='L_Wrist_ik_Jnt_IK_Ctl',world_sl=l_loc_elbow,local_sl=l_loc_wrist,attr_name="Space"
                ,enums=['Auto','World'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=True ,gp_name='L_Finger_Gp')
    Switch_Space(ctl='R_Wrist_ik_Jnt_IK_Ctl',world_sl=r_loc_elbow,local_sl=r_loc_wrist,attr_name="Space"
                ,enums=['Auto','World'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=True ,gp_name='R_Finger_Gp')
    L_wrist_p=cmd.xform('L_Wrist_Jnt', q=1, t=1,ws=1)
    R_wrist_p=cmd.xform('R_Wrist_Jnt', q=1, t=1,ws=1)
    cmd.move(L_wrist_p[0],L_wrist_p[1],L_wrist_p[2],'L_Finger_Gp.scalePivot','L_Finger_Gp.rotatePivot',rpr=1)
    cmd.move(R_wrist_p[0],R_wrist_p[1],R_wrist_p[2],'R_Finger_Gp.scalePivot','R_Finger_Gp.rotatePivot',rpr=1)
    cmd.setAttr('%s.visibility'%(l_loc_elbow),0)
    cmd.setAttr('%s.visibility'%(l_loc_wrist),0)
    cmd.setAttr('%s.visibility'%(r_loc_elbow),0)
    cmd.setAttr('%s.visibility'%(r_loc_wrist),0)
    l_loc_shoulder=Ceate_Locator_at_position(name='L_Shoulder_loc',obj='L_Shoulder_Jnt')[0]
    l_loc_clavical=Ceate_Locator_at_position(name='L_Clavical_loc',obj='L_Clavical_Jnt')[0]
    tmp_ct=cmd.orientConstraint('L_Shoulder_loc',l_loc_clavical,mo=0)
    cmd.delete(tmp_ct)
    l_loc_dummy=Ceate_Locator_at_position(name='L_Dummy_loc',obj='L_Shoulder_Jnt')[0]
    r_loc_shoulder=Ceate_Locator_at_position(name='R_Shoulder_loc',obj='R_Shoulder_Jnt')[0]
    r_loc_clavical=Ceate_Locator_at_position(name='R_Clavical_loc',obj='R_Clavical_Jnt')[0]
    tmp_ct=cmd.orientConstraint('R_Shoulder_loc',r_loc_clavical,mo=0)
    cmd.delete(tmp_ct)
    r_loc_dummy=Ceate_Locator_at_position(name='R_Dummy_loc',obj='R_Shoulder_Jnt')[0]
    cmd.parent(l_loc_clavical,'L_Clavical_Jnt_FK_Ctl')
    cmd.parent(l_loc_dummy,'L_Clavical_Jnt_FK_Ctl')
    cmd.parent(l_loc_shoulder,'L_Clavical_Jnt_FK_Ctl_Gp')
    cmd.pointConstraint(l_loc_dummy,l_loc_shoulder,mo=1)
    cmd.parent(r_loc_clavical,'R_Clavical_Jnt_FK_Ctl')
    cmd.parent(r_loc_dummy,'R_Clavical_Jnt_FK_Ctl')
    cmd.parent(r_loc_shoulder,'R_Clavical_Jnt_FK_Ctl_Gp')
    cmd.pointConstraint(r_loc_dummy,r_loc_shoulder,mo=1)
    Switch_Space(ctl='L_Clavical_Jnt_FK_Ctl',world_sl=l_loc_clavical,local_sl=l_loc_shoulder,attr_name="Space"
                ,enums=['clavical','shoulder'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=True ,gp_name='L_Arm_GP')
    Switch_Space(ctl='R_Clavical_Jnt_FK_Ctl',world_sl=r_loc_clavical,local_sl=r_loc_shoulder,attr_name="Space"
                ,enums=['clavical','shoulder'],b_Snap=False,Do_It_On_Gp=True,auto_rotate=True ,gp_name='R_Arm_GP')
    cmd.setAttr('%s.visibility'%(l_loc_shoulder),0)
    cmd.setAttr('%s.visibility'%(l_loc_clavical),0)
    cmd.setAttr('%s.visibility'%(l_loc_dummy),0)
    cmd.setAttr('%s.visibility'%(r_loc_shoulder),0)
    cmd.setAttr('%s.visibility'%(r_loc_clavical),0)
    cmd.setAttr('%s.visibility'%(r_loc_dummy),0)
    # Create_Arms_Twisters()
    list_of_rolers_arms=Create_Arms_Roler()

    L_folicol_jnt=Create_Ribbon_Bendy_for_limb(ribbon_name='L_Arm',direction='z',devision=10,lenght=10,is_horizontal=True,jnt_f='X',jnt_up='Y',ctl_mode=0,ctl_radius=1,
                                 target_name='L_Ribbon_Arm',cubic_parenting=False,chain_together=False,scaling=True,
                                 in_between_ctls_stay_between_parents=True,main_jnts=['L_Shoulder_Jnt','L_Elbow_Jnt','L_Wrist_Jnt'])
    
    R_folicol_jnt=Create_Ribbon_Bendy_for_limb(ribbon_name='R_Arm',direction='nz',devision=10,lenght=10,is_horizontal=True,jnt_f='nX',jnt_up='Y',ctl_mode=0,ctl_radius=1,
                                 target_name='R_Ribbon_Arm',cubic_parenting=False,chain_together=False,scaling=True,
                                 in_between_ctls_stay_between_parents=True,main_jnts=['R_Shoulder_Jnt','R_Elbow_Jnt','R_Wrist_Jnt'])
    
    L_folicol_names_jnt=['Org_Shoulder','Org_Shoulder_Role1','Org_Shoulder_Role2','Org_Shoulder_Role3','Org_Elbow','Org_Wrist_Role1','Org_Wrist_Role2','Org_Wrist_Role3','Org_Wrist']
    R_folicol_names_jnt=['Org_Shoulder','Org_Shoulder_Role1','Org_Shoulder_Role2','Org_Shoulder_Role3','Org_Elbow','Org_Wrist_Role1','Org_Wrist_Role2','Org_Wrist_Role3','Org_Wrist']

    L_Org_Jnts=Create_Joints(Locators_List=L_folicol_jnt,Name_List=L_folicol_names_jnt,prefix='L_',suffix='_Jnt')
    
    R_Org_Jnts=Create_Joints(Locators_List=R_folicol_jnt,Name_List=R_folicol_names_jnt,prefix='R_',suffix='_Jnt')
    
    Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chain(Orginal_chain=L_Org_Jnts,transform_chain1=L_folicol_jnt,at_t_chain1=True,at_s_chain1=True,transform_chain2=list_of_rolers_arms[0],at_r_chain2=True)


    Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chain(Orginal_chain=R_Org_Jnts,transform_chain1=R_folicol_jnt,at_t_chain1=True,at_s_chain1=True,transform_chain2=list_of_rolers_arms[1],at_r_chain2=True)
    ##############manual twiking for better rotation in elbow
    L_elobw_correction_rotation=cmd.orientConstraint('L_Wrist_Role_Start','L_Shoulder_Role_End','L_Org_Elbow_Jnt',mo=0)[0]
    R_elobw_correction_rotation=cmd.orientConstraint('R_Wrist_Role_Start','R_Shoulder_Role_End','R_Org_Elbow_Jnt',mo=0)[0]
    cmd.setAttr('%s.L_Wrist_Role_StartW0'%(L_elobw_correction_rotation),4)
    cmd.setAttr('%s.R_Wrist_Role_StartW0'%(R_elobw_correction_rotation),4)
    Hide_Joints(L_folicol_jnt)
    Hide_Joints(R_folicol_jnt)
    



####curve_type are 1=Linear ,2=quadratic ,3=cubic, 5=quintic defualt is 3
def Creat_Nurbs_Plane(name='',direction='',curve_type=3,U=0,V=0,width=0.0,length=0.0,is_centimeter=True,insert_in_between_isoparm=False,Horizental=False):
    if is_centimeter:
       length = length / 10.0
    nurb=cmd.nurbsPlane(ax=Letter_To_Axis(direction),d=curve_type,lr=length,u=U,v=V,w=width,n=name)
    if insert_in_between_isoparm:
        cmd.insertKnotSurface(nurb,add=1,ib=0,nk=1,ch=1,rpo=1,d=1,p=0.49)
        cmd.insertKnotSurface(nurb,add=1,ib=0,nk=1,ch=1,rpo=1,d=1,p=0.51)
    if Horizental:
        cmd.rotate(0,0,-90,nurb)
        cmd.makeIdentity(nurb,apply=1,r=1)
        cmd.delete(nurb,ch=1)
    gp=cmd.group(n='%s'%(name+'_RBN'),w=1,em=1)
    cmd.parent(nurb[0],gp)
    return  nurb

'''
Author: Chris Lesage, https://rigmarolestudio.com
A script snippet for pinning an object to a nurbs surface in Autodesk Maya.
This results in a surface pin, much like a follicle, but I've found
follicles to be less stable, sometimes flipping since Maya 2018 or so. Details in this thread:
https://tech-artists.org/t/flipping-follicles-in-ribbon-ik/11022/10?u=clesage
sourceObj is an optional parameter. If you pass a PyNode object, it will place the "follicle"
as close to the object as possible. Otherwise, you can specify U and V coordinates.
'''
def pin_to_surface(oNurbs, sourceObj=None, uPos=0.5, vPos=0.5):
    """
    This function replaces what I used to use follicles for.
    It pins an object to a surface's UV coordinates.
    In rare circumstances follicles can flip and jitter. This seems to solve that.
    
    1. oNurbs is the surface you want to pin to.
    Pass a PyNode transform, NurbsSurface or valid string name.
    2. sourceObj is an optional reference transform. If specified the UV coordinates
    will be placed as close as possible. Otherwise, specify U and V coordinates.
    Pass a PyNode transform, shape node or valid string name.
    3. uPos and vPos can be specified, and default to 0.5
    """
    
    #TODO: Can I support polygons?
    # Parse whether it is a nurbsSurface shape or transform
    if type(oNurbs) == str and pm.objExists(oNurbs):
        oNurbs = pm.PyNode(oNurbs)
    if type(oNurbs) == pm.nodetypes.Transform:
        pass
    elif type(oNurbs) == pm.nodetypes.NurbsSurface:
        oNurbs = oNurbs.getTransform()
    elif type(oNurbs) == list:
        pm.warning('Specify a NurbsSurface, not a list.')
        return False
    else:
        pm.warning('Invalid surface object specified.')
        return False
    
    pointOnSurface = pm.createNode('pointOnSurfaceInfo')
    oNurbs.getShape().worldSpace.connect(pointOnSurface.inputSurface)
    # follicles remap from 0-1, but closestPointOnSurface must take minMaxRangeV into account
    paramLengthU = oNurbs.getShape().minMaxRangeU.get()
    paramLengthV = oNurbs.getShape().minMaxRangeV.get()

    if sourceObj:
        # Place the follicle at the position of the sourceObj
        # Otherwise use the UV coordinates passed in the function
        if isinstance(sourceObj, str) and pm.objExists(sourceObj):
            sourceObj = pm.PyNode(sourceObj)
        if isinstance(sourceObj, pm.nodetypes.Transform):
            pass
        elif isinstance(sourceObj, pm.nodetypes.Shape):
            sourceObj = sourceObj.getTransform()
        elif type(sourceObj) == list:
            pm.warning('sourceObj should be a transform, not a list.')
            return False
        else:
            pm.warning('Invalid sourceObj specified.')
            return False        
        oNode = pm.createNode('closestPointOnSurface', n='ZZZTEMP')
        oNurbs.worldSpace.connect(oNode.inputSurface, force=True)
        oNode.inPosition.set(sourceObj.getTranslation(space='world'))
        uPos = oNode.parameterU.get()
        vPos = oNode.parameterV.get()
        pm.delete(oNode)

    pName = '{}_foll#'.format(oNurbs.name())
    result = pm.spaceLocator(n=pName).getShape()
    result.addAttr('parameterU', at='double', keyable=True, dv=uPos)
    result.addAttr('parameterV', at='double', keyable=True, dv=vPos)
    # set min and max ranges for the follicle along the UV limits.
    result.parameterU.setMin(paramLengthU[0])
    result.parameterV.setMin(paramLengthV[0])
    result.parameterU.setMax(paramLengthU[1])
    result.parameterV.setMax(paramLengthV[1])
    result.parameterU.connect(pointOnSurface.parameterU)
    result.parameterV.connect(pointOnSurface.parameterV)
    
    # Compose a 4x4 matrix
    mtx = pm.createNode('fourByFourMatrix')
    outMatrix = pm.createNode('decomposeMatrix')
    mtx.output.connect(outMatrix.inputMatrix)
    outMatrix.outputTranslate.connect(result.getTransform().translate)
    outMatrix.outputRotate.connect(result.getTransform().rotate)

    '''
    Thanks to kiaran at https://forums.cgsociety.org/t/rotations-by-surface-normal/1228039/4
    # Normalize these vectors
    [tanu.x, tanu.y, tanu.z, 0]
    [norm.x, norm.y, norm.z, 0]
    [tanv.x, tanv.y, tanv.z, 0]
    # World space position
    [pos.x, pos.y, pos.z, 1]
    '''

    pointOnSurface.normalizedTangentUX.connect(mtx.in00)
    pointOnSurface.normalizedTangentUY.connect(mtx.in01)
    pointOnSurface.normalizedTangentUZ.connect(mtx.in02)
    mtx.in03.set(0)

    pointOnSurface.normalizedNormalX.connect(mtx.in10)
    pointOnSurface.normalizedNormalY.connect(mtx.in11)
    pointOnSurface.normalizedNormalZ.connect(mtx.in12)
    mtx.in13.set(0)

    pointOnSurface.normalizedTangentVX.connect(mtx.in20)
    pointOnSurface.normalizedTangentVY.connect(mtx.in21)
    pointOnSurface.normalizedTangentVZ.connect(mtx.in22)
    mtx.in23.set(0)

    pointOnSurface.positionX.connect(mtx.in30)
    pointOnSurface.positionY.connect(mtx.in31)
    pointOnSurface.positionZ.connect(mtx.in32)
    mtx.in33.set(1)
    
    return result

########number of ctl ==(0 = all ,1 = every other , 2,every seconde )
def Ribbon_Setup(Nurbs='',numberOfFollicles=10,forward_axis='',have_isoparm=False,world_up_axis='',
                 number_of_ctl=0,ctl_radius=1,target='Ribbon',surface_based=False,closed_loop=False,chain_together=False,scaling=False):
    paramLengthU = pm.PyNode(Nurbs).getShape().minMaxRangeU.get()
    locators=[]
    for i in range(numberOfFollicles):
        if closed_loop and i==0:
            continue
        uPos = (i/float(numberOfFollicles-1)) * paramLengthU[1]
        pin_to_surface(pm.PyNode(Nurbs), uPos=uPos, vPos=0.5)
        if closed_loop:
            locators.append('%s_foll%s'%(Nurbs,i))
        else:
            locators.append('%s_foll%s'%(Nurbs,i+1))

    print(locators)
    numberOfFollicles=len(locators)
    #Groupint locs and ribbon
    loc_gp=cmd.group(n='Folicol_Gp',w=1,em=1)
    for loc in locators:
        cmd.parent(loc,loc_gp)
    folicol_jnt=Create_Joints(Locators_List=locators,Name_List= 
                              Set_Naming_Convention(temp_name_array=[target+'follicole'],prefix='loc_',suffix='_Jnt',Same_Creation=True,joint_count=numberOfFollicles),prefix='',suffix='')
    #create joints in locator pos and parent them under loc
    #create joint for fk control
    if surface_based:
        for i,jnt in enumerate(folicol_jnt):
            Move_obj(jnt,locators[i])
            # tmp=cmd.parentConstraint(locators[i],jnt,mo=0)
            # cmd.delete(tmp)
    else:
        Joint_Orienting(forward_axis=forward_axis,world_up_axis=world_up_axis,
                    jnts=folicol_jnt,based_on_object=1,parenting= 0)
    ctl_jnt=[]
    #naming the jnt of fk ribbon ctls and jnts
    jnt_name=Nurbs
    if number_of_ctl==0:
        for i in range(numberOfFollicles):
            ctl_jnt.append(cmd.duplicate(folicol_jnt[i],name=jnt_name,rc=1)[0])
    elif number_of_ctl==1:
        for i in range(numberOfFollicles):
            if i%2==1:
                continue
            ctl_jnt.append(cmd.duplicate(folicol_jnt[i],name=jnt_name,rc=1)[0])
    else:
        counter=0
        for i in range(numberOfFollicles):
            if i==0 or counter==number_of_ctl:
                ctl_jnt.append(cmd.duplicate(folicol_jnt[i],name=jnt_name,rc=1)[0])
                counter=0
                continue
            counter+=1
    for jnt in ctl_jnt:
        cmd.setAttr('%s.radius'%(jnt),2)
    #skin the fk joints to nurb plane 
    for i,jnt in enumerate(folicol_jnt):
        cmd.parent(jnt,locators[i])
    fk_gp=Fk_Setup(fk_jnts=ctl_jnt,ctl=cmd.circle(r=ctl_radius)[0],scale=scaling,target=target,chain_together=chain_together)
    cmd.skinCluster(ctl_jnt,Nurbs,tsb=1,n='%s_nurbe_skin'%(Nurbs), bm=0, sm=0, nw=1)
    for i,jnt in enumerate(ctl_jnt):
        if i==0:continue
        cmd.parent(jnt,'%s_Jnt_Gp'%(target))

    if scaling:
       for i in range(len(fk_gp[1])):
            cmd.scaleConstraint(str(fk_gp[1][i]).strip('_Gp'),locators[i])

    #create fix joint from elbow to shoulder and wrist to elbow
    if have_isoparm and chain_together==False:
        fix_upper_first = cmd.duplicate(folicol_jnt[0],name=target+'fix_up1_Jnt',rc=1)[0]
        fix_Middle_second=cmd.duplicate(folicol_jnt[numberOfFollicles/2],name=target+'fix_Middle_Jnt',rc=1)[0]
        fix_lower_first =cmd.duplicate(folicol_jnt[numberOfFollicles/2],name=target+'fix_lower1_Jnt',rc=1)[0]
        fix_last_second=cmd.duplicate(folicol_jnt[-1],name=target+'fix_last_Jnt',rc=1)[0]
        cmd.setAttr('%s.radius'%(fix_upper_first),1.5)
        cmd.setAttr('%s.radius'%fix_Middle_second,3)
        cmd.setAttr('%s.radius'%(fix_lower_first),1.5)
        cmd.setAttr('%s.radius'%fix_last_second,3)
        cmd.parent(fix_upper_first,fix_Middle_second)
        cmd.parent(fix_lower_first,fix_last_second)
        first_ctl=str(fk_gp[1][0]).strip('_Gp')
        Mid_ctl=str(fk_gp[1][numberOfFollicles/2]).strip('_Gp')
        last_ctl=str(fk_gp[1][-1]).strip('_Gp')
        first=fix_Middle_second
        last=fix_upper_first
        #add sp_ikh the elb and wrist fix(just the head jnt)
        up_ikhandle=cmd.ikHandle(sj=first,ee=last,n=target+'Fix_up_SCS_IKH',sol='ikSCsolver')[0]
        
        cmd.connectAttr("%s.t"%(str(first_ctl)+'_Gp'),"%s.t"%up_ikhandle)
        cmd.parent(up_ikhandle,target+'_FK_Gp')
        first=fix_last_second
        last=fix_lower_first
        ####Hide ikh
        cmd.setAttr('%s.visibility'%up_ikhandle,0)
        lower_ikhandle=cmd.ikHandle(sj=first,ee=last,n=target+'Fix_lower_SCS_IKH',sol='ikSCsolver')[0]
        
        cmd.connectAttr("%s.t"%(str(Mid_ctl)+'_Gp'),"%s.t"%lower_ikhandle)
        cmd.parent(lower_ikhandle,target+'_FK_Gp')
        cmd.parent(fix_last_second,last_ctl)
        cmd.parent(fix_Middle_second,Mid_ctl)
        ####Hide ikh
        skin_cluster_name='%s_nurbe_skin'%(Nurbs)
        cmd.setAttr('%s.visibility'%lower_ikhandle,0)
        Hide_Joints(jnts=[fix_lower_first,fix_upper_first])
        cmd.skinCluster(skin_cluster_name,e=1,dr=4,ps=0,ns=10,lw=1,wt=0,ai=[fix_last_second,fix_Middle_second])
        cmd.setAttr('%s.liw'%fix_Middle_second,0)
        cmd.setAttr('%s.liw'%fix_last_second,0)
        #skin them first line 1 after that 0.5
        isoparm_count=1
        number_of_cvs_in_column=4
        number_of_cvs_in_row=curve_cvs = (len(cmd.ls( Nurbs+ ".cv[*]", flatten=True))/number_of_cvs_in_column)-isoparm_count
        last_index_cv=number_of_cvs_in_row
        mid_index_cv=(number_of_cvs_in_row/2)-isoparm_count
        for i in range(number_of_cvs_in_column):
           cmd.skinPercent(skin_cluster_name, Nurbs + ".cv[%s][%s]"%(mid_index_cv,i), transformValue=[(fix_Middle_second, 1.0)])
           cmd.skinPercent(skin_cluster_name, Nurbs + ".cv[%s][%s]"%((mid_index_cv-1),i), transformValue=[(fix_Middle_second, 0.5)])
           cmd.skinPercent(skin_cluster_name, Nurbs + ".cv[%s][%s]"%(last_index_cv,i), transformValue=[(fix_last_second, 1.0)])
           cmd.skinPercent(skin_cluster_name, Nurbs + ".cv[%s][%s]"%((last_index_cv-1),i), transformValue=[(fix_last_second, 0.5)])
        ###hide the iksc joints
        Hide_Joints(jnts=[fix_Middle_second,fix_last_second])
    

    master_gp=cmd.group(n=target+'%s_Ribbon_GP'%(Nurbs),w=1,em=1)
    cmd.parent(Nurbs+'_RBN',master_gp)
    cmd.parent(loc_gp,master_gp)
    cmd.parent(target+'_FK_Gp',master_gp)
    #hide the locs and ctl_jnts
    Hide_Locators(locators)
    Hide_Joints(ctl_jnt)

    return [fk_gp[1],[fix_Middle_second,fix_last_second],folicol_jnt]

    
    
#####ctl count mode is ====>(0 = all ,1 = every other , 2 = every seconde )
#####is_horizontal is ====>(False=vertical , True = horizental)
#####have_isoparm is ====> (the 2 inbetween devision for knee or elbow)
#####main_ctl_count is ====> (the main controller that should controll other joins like ,[shoulder, elbow, wrist] for hand) this numberr has influence on the foicols count
#####cubic_parenting is ====> if its Flase parent them like the chain , if True parent them like the bipad or cubic
#####inbetween_ctls_point_toparent is ====> if you want to dont do parenting and the ctls are free from each other and the are not chain to gether but you 
#####       want to the parent (3 main ctls ) point constraint them to gether 
def Cerate_Ribbon(ribbon_optional='',ribbon_name='',ribbon_direction='nZ',devision=10,have_isoparm=False,Length=10,scaling=False,
                  is_horizontal=False,jnt_forward_axis='',jnt_wup_axis='',ctl_count_mode=0,ctl_radius=1,
                  target_name='',main_ctl_count=3,cubic_parenting=True,closed_loop=False,chain_together=True,in_between_ctls_stay_between_parents=True,main_jnts=[]):
    if in_between_ctls_stay_between_parents:
        chain_together=False
        cubic_parenting=False
    oNurbs=''
    if ribbon_optional=='':
        oNurbs=Creat_Nurbs_Plane(name=ribbon_name,direction=ribbon_direction,U=devision,
                  V=1,width=Length,length=1,insert_in_between_isoparm=have_isoparm,Horizental=is_horizontal)[0]
        surface_based=False
    else:
        oNurbs=ribbon_optional
        gp=cmd.group(n='%s'%(oNurbs+'_RBN'),w=1,em=1)
        cmd.parent(oNurbs,gp)
        cubic_parenting=False
        surface_based=True
    if closed_loop:
        all_ctl_count=devision
    else:
        between_ctl_count=(devision/main_ctl_count)
        all_ctl_count=main_ctl_count+((devision-main_ctl_count)/2)*2
        row_count=(all_ctl_count-main_ctl_count)/between_ctl_count
        print(between_ctl_count)
        print(all_ctl_count)
        print(row_count)
    temp=Ribbon_Setup(Nurbs=oNurbs,numberOfFollicles=all_ctl_count,forward_axis=jnt_forward_axis,
              world_up_axis=jnt_wup_axis,have_isoparm=have_isoparm,number_of_ctl=ctl_count_mode,
              ctl_radius=ctl_radius,target=target_name,surface_based=surface_based,closed_loop=closed_loop,chain_together=chain_together,scaling=scaling)
   
    fk_ctl_gps=temp[0]
    ikhandles=temp[1]
    folicol_jnt=temp[2]

    ######ReParenting
    if cubic_parenting:
        for i in range(all_ctl_count):
            cmd.parent(fk_ctl_gps[i],w=1)
        parent_ctl_list=[]
        for i in range(row_count+1):
            index=i*(between_ctl_count+1)
            parent_ctl_list.append(cmd.listRelatives(fk_ctl_gps[index],c=1)[0])
        counter=0
        for i in range(row_count+1):
            counter+=1
            if counter<=row_count:
                child_gp=cmd.listRelatives(parent_ctl_list[counter],p=1)[0]
                cmd.parent(child_gp,parent_ctl_list[i])
        for i in range(row_count+1):
            for j in range(between_ctl_count):
                index=(j+1)+(i*(between_ctl_count+1))
                if index<all_ctl_count:
                    cmd.parent(fk_ctl_gps[index],parent_ctl_list[i])
                    tmp_pc=cmd.pointConstraint(parent_ctl_list[i],parent_ctl_list[i+1],fk_ctl_gps[index], mo=0)[0]
                    if j==0:
                        cmd.setAttr('%s.%s'%(tmp_pc,parent_ctl_list[i]+'W0'),between_ctl_count)
                    # elif j==2:
                    #     cmd.setAttr('%s.%s'%(tmp_pc,parent_ctl_list[i+1]+'W1'),between_ctl_count)
                    elif ((j+1)%2 ==0) and between_ctl_count>2:
                        continue
                    elif j==2 or (j ==1 and between_ctl_count==2):
                        cmd.setAttr('%s.%s'%(tmp_pc,parent_ctl_list[i+1]+'W1'),between_ctl_count)
        cmd.parent(fk_ctl_gps[0],'%s_FK_Gp'%(target_name))
    if in_between_ctls_stay_between_parents:
        parent_ctl_list=[]
        for i in range(row_count+1):
            index=i*(between_ctl_count+1)
            parent_ctl_list.append(cmd.listRelatives(fk_ctl_gps[index],c=1)[0])
        
        cmd.aimConstraint(ikhandles[0],parent_ctl_list[0]+'_Gp',mo=0,aim=Letter_To_Axis(jnt_forward_axis),
                     u=Letter_To_Axis(Pure_Axis_Letter(ribbon_direction)),wut='objectrotation',wuo=ikhandles[0],wu=Letter_To_Axis(Pure_Axis_Letter(ribbon_direction)))
        for i in range(row_count+1):
            for j in range(between_ctl_count):
                index=(j+1)+(i*(between_ctl_count+1))
                if index<all_ctl_count:
                    tmp_pc=cmd.pointConstraint(parent_ctl_list[i],parent_ctl_list[i+1],fk_ctl_gps[index], mo=0)[0]
                    ikh_index=0
                    if index>(all_ctl_count/2):
                        ikh_index+=1
                    cmd.aimConstraint(ikhandles[ikh_index],fk_ctl_gps[index],mo=0,aim=Letter_To_Axis(jnt_forward_axis),
                      u=Letter_To_Axis(Pure_Axis_Letter(ribbon_direction)),wut='objectrotation',wuo=ikhandles[ikh_index],wu=Letter_To_Axis(Pure_Axis_Letter(ribbon_direction)))
                    if j==0:
                        cmd.setAttr('%s.%s'%(tmp_pc,parent_ctl_list[i]+'W0'),between_ctl_count)
                    # elif j==2:
                    #     cmd.setAttr('%s.%s'%(tmp_pc,parent_ctl_list[i+1]+'W1'),between_ctl_count)
                    elif ((j+1)%2 ==0) and between_ctl_count>2:
                        continue
                    elif j==2 or (j ==1 and between_ctl_count==2):
                        cmd.setAttr('%s.%s'%(tmp_pc,parent_ctl_list[i+1]+'W1'),between_ctl_count)
        for i in range(len(fk_ctl_gps)):
            if i==0:
                continue
            cmd.parent(fk_ctl_gps[i],'%s_FK_Gp'%(target_name))
        
        
        cmd.aimConstraint(ikhandles[1],parent_ctl_list[1]+'_Gp',mo=0,aim=Letter_To_Axis(jnt_forward_axis),
                      u=Letter_To_Axis(Pure_Axis_Letter(ribbon_direction)),wut='objectrotation',wuo=ikhandles[ikh_index],wu=Letter_To_Axis(Pure_Axis_Letter(ribbon_direction)))
        cmd.orientConstraint(main_jnts[-1],parent_ctl_list[-1]+'_Gp',mo=0)
       
        
    return [fk_ctl_gps,folicol_jnt]
    

def conver_polymesh_to_curve(objList=''):
    edgeNum = cmd.polyEvaluate(edge=1)
    edgeList = []
    i=0
    while i<edgeNum:    
        edgeList.append(i)    
        i+=1
    CurveList = []
    while edgeList:    
        usedEdgeList=cmd.polySelect(objList[0],edgeLoop=edgeList[0])    
        tmpCurveList=cmd.polyToCurve(form=3,degree=1)    
        cmd.matchTransform(tmpCurveList[0],objList[0],pivots=True)    
        CurveList.append(tmpCurveList[0])    
        for j in usedEdgeList:        
            if j in edgeList:            
                edgeList.remove(j)   
    for c in CurveList:    
        if (c!=CurveList[0]):        
            curveShapeList=cmd.pickWalk(c,direction="down",type="nodes")        
            cmd.parent(curveShapeList[0],CurveList[0],relative=True,shape=True)        
            cmd.delete(c)

def Convert_Edges_To_Curve():
    selected_edges=cmd.ls(sl=1)[0]
    edgeNum = cmd.polyEvaluate(selected_edges,ec=1)
    cmd.polyToCurve(form=2,degree=3,conformToSmoothMeshPreview=1)
    return edgeNum

def Create_Ribbon_From_Curve(curve1='',curve2='',ribbon_name='ribbon',ctl_count_mode=0,edge_count=1,closed_loop=True,chain_together=False,scaling=False,):
    nurbe=cmd.loft(curve1,curve2,ch=1,u=1,c=0,ar=1,d=3,ss=1,rn=0,po=0,rsn=1)[0]
    Cerate_Ribbon(ribbon_optional=nurbe,ribbon_name=ribbon_name,devision=edge_count+1,Length=10,scaling=scaling,
                  is_horizontal=False,ctl_count_mode=ctl_count_mode,ctl_radius=0.5,
                  target_name='Rifbbon2',cubic_parenting=0,closed_loop=closed_loop,chain_together=chain_together)

def Create_Ribbon_Bendy_for_limb(ribbon_name='',scaling=False,direction='nz',devision=10,lenght=10,is_horizontal=False,jnt_f='x',jnt_up='y',ctl_mode=0,ctl_radius=1,target_name='',
                                cubic_parenting=False,chain_together=False,in_between_ctls_stay_between_parents=True,main_jnts=[]):
    


    temp=Cerate_Ribbon(ribbon_optional='',ribbon_name=ribbon_name,ribbon_direction=direction,devision=devision,have_isoparm=True,Length=lenght,
                        is_horizontal=is_horizontal,jnt_forward_axis=jnt_f,jnt_wup_axis=jnt_up,ctl_count_mode=ctl_mode,ctl_radius=ctl_radius,scaling=scaling,
                        target_name=target_name,main_ctl_count=3,cubic_parenting=cubic_parenting,chain_together=chain_together,closed_loop=False,
                        in_between_ctls_stay_between_parents=in_between_ctls_stay_between_parents,main_jnts=main_jnts)
    all_ribbon_ctl_gps=temp[0]
    folicol_jnt=temp[1]
    Move_obj(all_ribbon_ctl_gps[0],main_jnts[0])
    cmd.pointConstraint(main_jnts[0],all_ribbon_ctl_gps[0],mo=0)

    midle_index=len(all_ribbon_ctl_gps)/2
    if midle_index%2 != 0:
        midle_index+=1
    print(midle_index)

    Move_obj(all_ribbon_ctl_gps[midle_index],main_jnts[1])
    cmd.pointConstraint(main_jnts[1],all_ribbon_ctl_gps[midle_index],mo=0)


    Move_obj(all_ribbon_ctl_gps[-1],main_jnts[-1])
    cmd.pointConstraint(main_jnts[-1],all_ribbon_ctl_gps[-1],mo=0)

    cmd.orientConstraint(main_jnts[0],target_name+'Fix_up_SCS_IKH',mo=0)
    cmd.orientConstraint(main_jnts[0],target_name+'Fix_lower_SCS_IKH',mo=0)
    # R_Ribbon_ArmFix_up_SCS_IKH
    # R_Ribbon_ArmFix_lower_SCS_IKH
    return folicol_jnt

def Controle_Orginal_Join_Chain_Based_On_Other_Transform_Chain(Orginal_chain=[],transform_chain1=[],at_t_chain1=False,at_r_chain1=False,at_s_chain1=False,transform_chain2=[],at_t_chain2=False,at_r_chain2=False,at_s_chain2=False,transform_chain3=[],at_t_chain3=False,at_r_chain3=False,at_s_chain3=False):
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
    

####USAGE Number 1 +++++++(Curve from edge)###########

#### Start o fPart 1 execution+++++++
# edge_count=Convert_Edges_To_Curve()
# print(edge_count)
#### End of Part 1 execution+++++++

#### Start of Part 2 execution+++++++
# edge_count=Convert_Edges_To_Curve()
# print(edge_count)
#### End of Part 2 execution+++++++

#### Start of Part 3 execution+++++++
# Create_Ribbon_From_Curve(curve1=cmd.ls(sl=1)[0],curve2=cmd.ls(sl=1)[1],ribbon_name='MyRibbon',ctl_count_mode=1,
#                         edge_count=5,closed_loop=0,chain_together=False)
#### End of Part 3 execution+++++++

####USAGE Number 1 +++++++(Curve from edge)###########


####USAGE Number 2 +++++++(Curve for limbs )###########

#########cubic parenting just work with 10 divesion and 3 or 4 main_ctl_count or it work with 2 or 3 in btw ctl between the relative main ctl(between_ctl_count=(devision/main_ctl_count))
# arm lengh = 10 
# leg lengh = 13
# Cerate_Ribbon(ribbon_optional='',ribbon_name='L_Arm',ribbon_direction='Z',devision=10,have_isoparm=1,Length=9.5,
#                   is_horizontal=False,jnt_forward_axis='X',jnt_wup_axis='Y',ctl_count_mode=0,ctl_radius=1,
#                   target_name='Ribbon_Arm',main_ctl_count=3,cubic_parenting=True,closed_loop=False,chain_together=True)

####USAGE Number 2 +++++++(Curve for limbs )###########
# Write_FootRole_Loc_File()

# selection=cmd.ls(sl=1)
# Write_Leg_Loc_File()
# Write_Hand_Loc_File()
# Write_finger_Loc_File() 
# Write_FootRoleV2_Loc_File()
# Write_Clavical_Loc_File()

# Full_Hands()
Full_Legs()
# Init_All_Locs()
