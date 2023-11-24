import os
import maya.cmds as cmd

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
def Set_Naming_Convention(temp_name_array=['Shoulder', 'Elbow', 'Wrist'],prefix='',suffix=''):
    for index,jnt in enumerate(temp_name_array):
        # temp_name_array[index]='L_'+jnt+'_Jnt'
        temp_name_array[index]=prefix+jnt+suffix
    return temp_name_array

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

def Hid_Joints(jnts=[]):
    for jnt in jnts:
        cmd.setAttr('%s.drawStyle'%(jnt),2)

def Show_Joints(jnts=[]):
    for jnt in jnts:
        cmd.setAttr('%s.drawStyle'%(jnt),0)

def Move_obj(obj='',destinatin=''):
    cnt=cmd.parentConstraint(destinatin,obj,mo=0,dc=1,dr=1)
    cmd.delete(cnt)

# types long double enum bool
def Make_Attribute(ctl='',at_type="double",Attr_name='',min=0,max=1,def_vall=0):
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
def Joint_Orienting(forward_axis='X',world_up_axis='Y',jnts=[],based_on_object=1,based_on_world=0):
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


def Fk_Setup(fk_jnts=[],ctl='',scale=0,target=''):
    Array_check1D(fk_jnts,func_name='Fk_Setup')
    Ctl_Gp=[]
    Ctls=[]
    cmd.delete(all=1,ch=1)
#create gp for each jnt
    gp_suffix= "_Fk_Ctl_Gp"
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
    child =None
    for i,Ch in enumerate(Ctl_Gp):
        if i==0:
            child=cmd.listRelatives(Ch,c=1)
        else:
            cmd.parent(Ch,child)
            child=cmd.listRelatives(Ch,c=1)
    cmd.delete(all=1,ch=1)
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

def Create_PoleVector(ik_jnts=[],pv_ctl='',ikh='',master_ctl='',is_advance=False):
    Array_check1D(ik_jnts,"Create_PoleVector")
    pv_ctl=cmd.rename(pv_ctl,ik_jnts[1]+'_PV_Ctl')
    pv_gp=cmd.group(pv_ctl,n=ik_jnts[1]+'_Pv_Gp',a=1,w=1)
    # if is_advance==0:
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
    # else :
    #     Move_obj(pv_gp,ik_jnts[1])
    #     cmd.poleVectorConstraint(pv_ctl,ikh)
    #     Lock_Hide(pv_ctl,scale=1,visibility=1,rotate=1)
    #     if master_ctl!='':
    #         cmd.parent(pv_gp,master_ctl)
    cmd.setAttr('%s.rotateOrder'%(pv_ctl),cmd.getAttr('%s.rotateOrder'%(ik_jnts[1])))

#ik handle 
#ik_type are these
# ikRPS
# ikSCS
def Create_IKH(ik_jnts=[],ctl=[],ik_type='ikRPS',start_ik=0,end_ik=-1,master_ctl='',is_advance=False):
    Array_check2D(ik_jnts,ctl,'Create_IKH')
    cmd.select(cl=1)
    ikh_ctl=ctl[0]
    if ik_type=='ikRPS':
        ikpv_ctl=ctl[1]
        first=ik_jnts[start_ik]
        last=ik_jnts[end_ik]
        ikhandle=cmd.ikHandle(sj=first,ee=last,n=ik_jnts[2]+'_RPS_IKH',sol='ikRPsolver')[0]
        cmd.parent(ikhandle,ikh_ctl)
        cmd.orientConstraint(ikh_ctl,ik_jnts[2],mo=1)
        cmd.setAttr('%s.visibility'%ikhandle,0)
        Create_PoleVector(ik_jnts,ikpv_ctl,ikhandle,master_ctl,is_advance)
    elif ik_type=='ikSCS':
        first=ik_jnts[start_ik]
        last=ik_jnts[end_ik]
        ikhandle=cmd.ikHandle(sj=first,ee=last,n=ik_jnts[2]+'_SCS_IKH',sol='ikSCsolver')[0]
        cmd.parent(ikhandle,ikh_ctl)
        cmd.orientConstraint(ikh_ctl,ik_jnts[2],mo=1)
        cmd.setAttr('%s.visibility'%ikhandle,0)
    cmd.setAttr('%s.rotateOrder'%(ikh_ctl),cmd.getAttr('%s.rotateOrder'%(ik_jnts[-1])))
    Lock_Hide(ikh_ctl,scale=1,visibility=1)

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
    #naming ctl and position that
    gp_suffix= "_Ik_Ctl_Gp"
    ctl_suffix="_IK_Ctl"
    master_ctl=cmd.rename(cmd.duplicate(ctl[0]),'Master_'+ik_jnts[0]+ctl_suffix)
    master_gp_name='Master_'+ik_jnts[0]+gp_suffix
    master_gp=cmd.group(master_ctl,n=master_gp_name,a=1,w=1)
    Move_obj(master_gp,ik_jnts[0])
    # cmd.makeIdentity(master_gp,apply=1,r=1,t=1)
    cmd.setAttr('%s.rotateOrder'%(master_ctl),cmd.getAttr('%s.rotateOrder'%(ik_jnts[0])))
    ikh_ctl=ctl[0]=cmd.rename(ctl[0],ik_jnts[-1]+ctl_suffix)
    ikh_gp=cmd.group(ctl[0],n=ik_jnts[-1]+gp_suffix,a=1,w=1)
    Move_obj(ikh_gp,ik_jnts[-1])
    pv_ctl=ik_jnts[1]+'_PV_Ctl'
    cmd.parent(ikh_gp,master_ctl)
    Create_IKH(ik_jnts=ik_jnts,ctl=ctl,ik_type=ik_type,start_ik=start_ik,end_ik=end_ik,master_ctl=master_ctl,is_advance=is_advance_ik)
    cmd.parentConstraint(master_ctl,ik_jnts[0],mo=0)
    # # these functions order is important for create all streachy nudge pin slide nodes 
    if is_advance_ik and ik_type=='ikRPS':
        pin_list=Create_Extra_Transform(ik_jnts=ik_jnts,prefix_name='Pin',master_gp=master_gp,target=target)
        slid_list=Create_Extra_Transform(ik_jnts=ik_jnts,prefix_name='Slide',master_gp=master_gp,target=target)
        # print(pin_list)
        # print(slid_list)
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

def IK2FK(jnts=[],fk_jnt=[],ik_jnt=[],blend_ctl='',blender_name=''):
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
        
        if just_ik==1:
            cmd.setAttr('%s.blender'%blendColors_rotate,1)
            cmd.setAttr('%s.blender'%blendColors_translate,1)

        attr_rotate = "rotate"
        attr_translate = "translate"

        cmd.connectAttr( "%s.%s"%(ik, attr_rotate),
                         "%s.color1"%blendColors_rotate, f=1)
        
        cmd.connectAttr( "%s.%s"%(ik, attr_translate),
                         "%s.color1"%blendColors_translate, f=1)
        if just_ik==0:
            cmd.connectAttr( "%s.%s"%(fk, attr_rotate), "%s.color2"%blendColors_rotate, f=1)
            cmd.connectAttr( "%s.%s"%(fk, attr_translate), "%s.color2"%blendColors_translate, f=1)

        cmd.connectAttr( "%s.output"%blendColors_rotate, "%s.%s"%(skin, attr_rotate), f=1)
        cmd.connectAttr( "%s.output"%blendColors_translate, "%s.%s"%(skin, attr_translate), f=1)

        if just_ik==0:
            attrExists = cmd.attributeQuery(attrName, node = blend_ctl, exists = True)
            if not attrExists:
                cmd.addAttr(blend_ctl, ln=attrName, at = "double", dv=0, min=0, max=1, keyable = True)
            cmd.connectAttr( "%s.%s"%(blend_ctl, attrName), "%s.blender"%blendColors_rotate, f=1)
            cmd.connectAttr( "%s.%s"%(blend_ctl, attrName), "%s.blender"%blendColors_translate, f=1)
    #hide fk and ik ctls based on ik2fk value
    if just_ik==0:
        rvs=cmd.createNode('reverse',n=blender_name+jnts[0]+'_Vis_RVS')
        # master_gp_name='Master_'+ik_jnts[0]+'_Ik_Ctl_Gp'
        cmd.connectAttr('%s.%s'%(blend_ctl,attrName),'Master_'+ik_jnt[0]+'_Ik_Ctl_Gp.visibility',f=1)
        cmd.connectAttr('%s.%s'%(blend_ctl,attrName),'%s.inputX'%(rvs),f=1)
        namegp=fk_jnt[0]+'_Fk_Ctl_Gp'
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
            cmd.move(negate*25,35,0,blend_gp)
            cmd.scale(7,7,7,blend_gp)
        elif blender_name=='Leg':
            cmd.move(negate*15,8,0,blend_gp)
            cmd.scale(5,5,5,blend_gp)
        elif blender_name=='Finger' and 'pinky_1' in jnts[0]:
            blend_gp=cmd.group(n=blend_ctl+'_Gp',a=1,w=1,em=1)
            cmd.parent(blend_ctl,blend_gp)
            negate=0
            if jnts[0][0]=='L':
                negate=1
            else:
                negate=-1
            cmd.move(negate*15,15,0,blend_gp)
            cmd.scale(1.5,1.5,1.5,blend_gp)
        Lock_Hide(blend_ctl,scale=1,rotate=1,translate=1,visibility=1)

# def IK2FK(jnts=[],fk_jnt=[],ik_jnt=[],blend_ctl='',blender_name=''):
#     ik = ''
#     fk = '' 
#     skin = ''
#     just_ik=0
#     if blender_name =='':
#         just_ik=1
#     # blender ctl name === L_Arm_ik2fk
#     if just_ik==0:
#         if blend_ctl!=jnts[0][0]+'_'+blender_name+'_ik2fk':
#             blend_ctl = cmd.rename(blend_ctl,jnts[0][0]+'_'+blender_name+'_ik2fk')
#         if blender_name=='Leg':
#             attrName=blender_name+"_ik2fk"
#         else:
#         # attr Name === currentjntname_Arm_ik2fk
#             attrName =jnts[0]+"_"+ blender_name+"_ik2fk"
#             attrName=str(attrName).replace(jnts[0][0]+'_','')
#     for i,jnt in enumerate(jnts):
#         ik = ik_jnt[i]
#         if just_ik==0:
#             fk = fk_jnt[i]
#         skin = jnt
#         blendColors = cmd.createNode("blendColors", 
#                                      n = "%s_BLEND"%skin )
#         if just_ik==1:
#             cmd.setAttr('%s.blender'%(blendColors),1)
#         attr = "rotate"
#         cmd.connectAttr( "%s.%s"%(ik, attr),
#                          "%s.color1"%blendColors, f=1)
#         if just_ik==0:
#             cmd.connectAttr( "%s.%s"%(fk, attr), "%s.color2"%blendColors, f=1)
#         cmd.connectAttr( "%s.output"%blendColors, "%s.%s"%(skin, attr), f=1)
#         if just_ik==0:
#             attrExists = cmd.attributeQuery(attrName, node = blend_ctl, exists = True)
#             if not attrExists:
#                 cmd.addAttr(blend_ctl, ln=attrName, at = "double", dv=0, min=0, max=1, keyable = True)
#             cmd.connectAttr( "%s.%s"%(blend_ctl, attrName), "%s.blender"%blendColors, f=1)
#     #hide fk and ik ctls based on ik2fk value
#     if just_ik==0:
#         rvs=cmd.createNode('reverse',n=blender_name+jnts[0]+'_Vis_RVS')
#         # master_gp_name='Master_'+ik_jnts[0]+'_Ik_Ctl_Gp'
#         cmd.connectAttr('%s.%s'%(blend_ctl,attrName),'Master_'+ik_jnt[0]+'_Ik_Ctl_Gp.visibility',f=1)
#         cmd.connectAttr('%s.%s'%(blend_ctl,attrName),'%s.inputX'%(rvs),f=1)
#         namegp=fk_jnt[0]+'_Fk_Ctl_Gp'
#         cmd.connectAttr('%s.outputX'%(rvs),'%s.visibility'%(namegp),f=1)
#         if blender_name!='Finger':
#             blend_gp=cmd.group(n=blend_ctl+'_Gp',a=1,w=1,em=1)
#             cmd.parent(blend_ctl,blend_gp)
#             negate=0
#             if jnts[0][0]=='L':
#                 negate=1
#             else:
#                 negate=-1
#         if blender_name=='Arm':
#             cmd.move(negate*25,35,0,blend_gp)
#             cmd.scale(7,7,7,blend_gp)
#         elif blender_name=='Leg':
#             cmd.move(negate*15,8,0,blend_gp)
#             cmd.scale(5,5,5,blend_gp)
#         elif blender_name=='Finger' and 'pinky_1' in jnts[0]:
#             blend_gp=cmd.group(n=blend_ctl+'_Gp',a=1,w=1,em=1)
#             cmd.parent(blend_ctl,blend_gp)
#             negate=0
#             if jnts[0][0]=='L':
#                 negate=1
#             else:
#                 negate=-1
#             cmd.move(negate*15,15,0,blend_gp)
#             cmd.scale(1.5,1.5,1.5,blend_gp)
#         Lock_Hide(blend_ctl,scale=1,rotate=1,translate=1,visibility=1)


def IK2FKFootRole(jnts=[],fk_jnt=[],ik_jnt=[],blend_ctl='',blender_name=''):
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
    cmd.delete(all=1,ch=1)
    L_Jnt=Create_Joints(Locators,Name,prefix='L_',suffix='_Jnt')
    Joint_Orienting(forward_axis=forward_axis,world_up_axis=up_axis,jnts=L_Jnt,based_on_object=orient_obj,based_on_world=orient_world)
    L_ik_jnt=Duplicate_Joints(L_Jnt,suffix="_ik_Jnt")
    if just_ik==0:
        L_fk_jnt=Duplicate_Joints(L_Jnt,suffix="_fk_Jnt")
    cmd.delete(all=1,ch=1)
    R_Jnt=Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_ik_jnt=Miror_Joints(jnt=L_ik_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    if just_ik==0:
        R_fk_jnt=Miror_Joints(jnt=L_fk_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    cmd.delete(all=1,ch=1)
    ################################################################
    l_target=L_Jnt[0][0]+'_'+blender_name
    r_target=R_Jnt[0][0]+'_'+blender_name
    ################################################################
    if just_ik==0:
        Fk_Setup(fk_jnts=L_fk_jnt,ctl=fk_ctl1,target=l_target)
        cmd.delete(all=1,ch=1)
        Fk_Setup(fk_jnts=R_fk_jnt,ctl=fk_ctl2,target=r_target)
        cmd.delete(all=1,ch=1)
    Ik_Setup(ik_jnts=L_ik_jnt,ctl=ctls_ik1,ik_type=ik_type,target=l_target,start_ik=0,end_ik=-1,is_advance_ik=is_Advance)
    cmd.delete(all=1,ch=1)
    Ik_Setup(ik_jnts=R_ik_jnt,ctl=ctls_ik2,ik_type=ik_type,target=r_target,start_ik=0,end_ik=-1,is_advance_ik=is_Advance)
    cmd.delete(all=1,ch=1)
    if just_ik==0:
        IK2FK(jnts=L_Jnt,fk_jnt=L_fk_jnt,ik_jnt=L_ik_jnt,blend_ctl=blend_ctl1,blender_name=blender_name)
        cmd.delete(all=1,ch=1)
        IK2FK(jnts=R_Jnt,fk_jnt=R_fk_jnt,ik_jnt=R_ik_jnt,blend_ctl=blend_ctl2,blender_name=blender_name)
        cmd.delete(all=1,ch=1)
    else:
        IK2FK(jnts=L_Jnt,ik_jnt=L_ik_jnt,blender_name='')
        cmd.delete(all=1,ch=1)
        IK2FK(jnts=R_Jnt,ik_jnt=R_ik_jnt,blender_name='')
        cmd.delete(all=1,ch=1)
    for i,jnt in enumerate(L_Jnt):
        cmd.setAttr("%s.drawStyle"%(L_ik_jnt[i]),2)
        cmd.setAttr("%s.drawStyle"%(R_ik_jnt[i]),2)
        if just_ik==0:
            cmd.setAttr("%s.drawStyle"%(L_fk_jnt[i]),2)
            cmd.setAttr("%s.drawStyle"%(R_fk_jnt[i]),2)

def Create_loc(loc_poses=[],name=''):
        loc_gp=cmd.group(a=1,n=name,em=1,w=1)
        for i in loc_poses:
            loc=cmd.spaceLocator()
            cmd.move(float(i[0]),float(i[1]),float(i[2]),loc,a=1)
            cmd.scale(0.2,0.2,0.2,loc,xyz=1,)
            cmd.parent(loc,loc_gp)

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
    ctls_ik1=[cmd.duplicate(ik_ctl)]
    ctls_ik2=[cmd.duplicate(ik_ctl)]
    fk_ctl1=cmd.duplicate(fk_ctl)
    fk_ctl2=cmd.duplicate(fk_ctl1)
    cmd.delete(all=1,ch=1)
    L_Jnt=Create_Joints(locators,name_array,prefix='L_',suffix='_Jnt')
    Joint_Orienting(forward_axis=forward_axis,
                    world_up_axis=up_axis,jnts=L_Jnt,
                    based_on_object=orient_obj,
                    based_on_world=orient_world)
    L_ik_jnt=Duplicate_Joints(L_Jnt,suffix="_ik_Jnt")
    L_fk_jnt=Duplicate_Joints(L_Jnt,suffix="_fk_Jnt")
    cmd.delete(all=1,ch=1)
    R_jnt=Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_ik_jnt=Miror_Joints(jnt=L_ik_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_fk_jnt=Miror_Joints(jnt=L_fk_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    cmd.delete(all=1,ch=1)
    Fk_Setup(L_fk_jnt,fk_ctl1,1)
    cmd.delete(all=1,ch=1)
    Fk_Setup(R_fk_jnt,fk_ctl2,1)
    cmd.delete(all=1,ch=1)
    Ik_Setup(ik_jnts=L_ik_jnt,ctl=ctls_ik1,ik_type=ik_type,target=blender_name,start_ik=start_ik,end_ik=end_ik,is_advance_ik=False)
    cmd.delete(all=1,ch=1)
    Ik_Setup(ik_jnts=R_ik_jnt,ctl=ctls_ik2,ik_type=ik_type,target=blender_name,start_ik=start_ik,end_ik=end_ik,is_advance_ik=False)
    cmd.delete(all=1,ch=1)
    IK2FK(jnts=L_Jnt,fk_jnt=L_fk_jnt,ik_jnt=L_ik_jnt,blend_ctl=blend_ctl1,blender_name=blender_name)
    cmd.delete(all=1,ch=1)
    IK2FK(jnts=R_jnt,fk_jnt=R_fk_jnt,ik_jnt=R_ik_jnt,blend_ctl=blend_ctl2,blender_name=blender_name)
    cmd.delete(all=1,ch=1)
    for i,jnt in enumerate(L_Jnt):
        cmd.setAttr("%s.drawStyle"%(L_fk_jnt[i]),2)
        cmd.setAttr("%s.drawStyle"%(L_ik_jnt[i]),2)
        cmd.setAttr("%s.drawStyle"%(R_fk_jnt[i]),2)
        cmd.setAttr("%s.drawStyle"%(R_ik_jnt[i]),2)

def All_Fingers_Rig():
    Fingers_Locators=cmd.listRelatives('Finger_loc_gp',c=1)
    selection=cmd.ls(sl=1)
    blend_ctl1=cmd.duplicate(selection[0])
    blend_ctl2=cmd.duplicate(blend_ctl1)
    blend_ctl1 = cmd.rename(blend_ctl1,'L_Finger_ik2fk')
    blend_ctl2 = cmd.rename(blend_ctl2,'R_Finger_ik2fk')
    fk_ctl=selection[1]
    ik_ctl=selection[2]
    cmd.delete(all=1,ch=1)
    thumb_jnt=['thumb_1','thumb_2','thumb_3','thumb_4']
    thumb_locs=[Fingers_Locators[0],Fingers_Locators[1],Fingers_Locators[2],Fingers_Locators[3]]
    Finger_Rig(name_array=thumb_jnt,forward_axis='X',up_axis='Z',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=thumb_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=0,end_ik=-1)
    index_jnt=['index_1','index_2','index_3','index_4','index_5']
    index_locs=[Fingers_Locators[4],Fingers_Locators[5],Fingers_Locators[6],Fingers_Locators[7],Fingers_Locators[8]]
    Finger_Rig(name_array=index_jnt,forward_axis='X',up_axis='Z',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=index_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    middle_jnt=['middle1','middle2','middle3','middle4','middle5']
    middle_locs=[Fingers_Locators[9],Fingers_Locators[10],Fingers_Locators[11],Fingers_Locators[12],Fingers_Locators[13]]
    Finger_Rig(name_array=middle_jnt,forward_axis='X',up_axis='Z',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=middle_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    ring_jnt=['ring_1','ring_2','ring_3','ring_4','ring_5']
    ring_locs=[Fingers_Locators[14],Fingers_Locators[15],Fingers_Locators[16],Fingers_Locators[17],Fingers_Locators[18]]
    Finger_Rig(name_array=ring_jnt,forward_axis='X',up_axis='Z',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=ring_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    pinky_jnt=['pinky_1','pinky_2','pinky_3','pinky_4','pinky_5']
    pinky_locs=[Fingers_Locators[19],Fingers_Locators[20],Fingers_Locators[21],Fingers_Locators[22],Fingers_Locators[23]]
    Finger_Rig(name_array=pinky_jnt,forward_axis='X',up_axis='Z',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=pinky_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)

def Foot_Role_Setup(jnts=[],rolectl=''):
    positive_jnt=jnts[0]
    negetive_jnt=jnts[2]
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
    
    positive_jnt=jnts[4]
    negetive_jnt=jnts[1]

    node2=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node2,2)
    cmd.setAttr('%s.colorIfFalseR'%node2,0)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.firstTerm"%node2, f=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.colorIfFalseG"%node2, f=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.colorIfTrueR"%node2, f=1)
    
    cmd.connectAttr( "%s.outColorR"%(node2),
                    "%s.rotateX"%(positive_jnt),
                    f=1)
    cmd.connectAttr( "%s.outColorG"%(node2),
                    "%s.rotateX"%(negetive_jnt),
                    f=1)
    
    cmd.connectAttr( "%s.rotateY"%(rolectl),
                     "%s.rotateY"%(jnts[0][0]+'_Indie_Jnt'), f=1)
    attr_name='Toe_Role'
    attrnode=cmd.addAttr(rolectl, ln=attr_name, at = "double",
                 dv=0, keyable = True)
    cmd.connectAttr( "%s.%s"%(rolectl,attr_name),
                     "%s.rotateZ"%(jnts[0][0]+'_Indie_Jnt'), f=1)

def Foot_Rig(name_array=[],forward_axis='',up_axis='',
             mirror_axis='',locators=[],
             role_ctl='',fk_ctl=''):
    fk_ctl1=cmd.duplicate(fk_ctl)
    fk_ctl2=cmd.duplicate(fk_ctl1)
    role_ctl1=cmd.duplicate(role_ctl)[0]
    role_ctl1=cmd.rename(role_ctl1,'L_Role_Ctl')
    role_ctl2=cmd.duplicate(role_ctl1)
    role_ctl2=cmd.rename(role_ctl2,'R_Role_Ctl')
    gp1=cmd.group(n=role_ctl1+'_Gp',a=1,w=1,em=1)
    gp2=cmd.group(n=role_ctl2+'_Gp',a=1,w=1,em=1)
    cmd.parent(role_ctl1,gp1)
    cmd.parent(role_ctl2,gp2)
    cmd.move(15,5,0,gp1)
    cmd.move(-15,5,0,gp2)
    L_Jnt=Create_Joints(locators,name_array,prefix='L_',suffix='_Jnt')
    dummy_jnt_orient=[L_Jnt[5],L_Jnt[7]]
    Joint_Orienting(forward_axis=forward_axis,
                    world_up_axis=up_axis,jnts=dummy_jnt_orient,
                    based_on_object=0,
                    based_on_world=1)
    cmd.delete(all=1,ch=1)
    cmd.parent(L_Jnt[6],L_Jnt[4])
    cmd.parent(L_Jnt[4],L_Jnt[3])
    cmd.parent(L_Jnt[5],L_Jnt[3])
    cmd.parent(L_Jnt[3],L_Jnt[1])
    cmd.parent(L_Jnt[1],L_Jnt[2])
    cmd.parent(L_Jnt[2],L_Jnt[0])
    cmd.delete(all=1,ch=1)
    Miror_Joints(jnt=L_Jnt[0],Behavoir=1,
                       last_prefix='L_',new_prefix='R_',
                       Axis=mirror_axis)
    R_Jnt=[]
    for i,jnt in enumerate(L_Jnt):
        R_Jnt.append(str(jnt).replace('L_','R_'))
    cmd.delete(all=1,ch=1)
    L_fk_jnt=[L_Jnt[7]]
    R_fk_jnt=[R_Jnt[7]]
    Fk_Setup(L_fk_jnt,fk_ctl1)
    cmd.delete(all=1,ch=1)
    Fk_Setup(R_fk_jnt,fk_ctl2)
    cmd.delete(all=1,ch=1)
    cmd.parent(L_Jnt[7]+'_Fk_Ctl_Gp',L_Jnt[5])
    cmd.parent(R_Jnt[7]+'_Fk_Ctl_Gp',R_Jnt[5])
    Foot_Role_Setup(jnts=L_Jnt,rolectl=role_ctl1)
    cmd.delete(all=1,ch=1)
    Foot_Role_Setup(jnts=R_Jnt,rolectl=role_ctl2)



def Foot_Role_SetupV2(jnts=[],rolectl=''):
    left_attr='Inner_Rotate'
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=left_attr,min=-90,max=90)
    cmd.connectAttr( "%s.%s"%(rolectl,left_attr),
                     "%s.rotateY"%(jnts[0]), f=1)
    cmd.delete(all=1,ch=1)
    right_attr='Outter_Rotate'
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=right_attr,min=-90,max=90)
    cmd.connectAttr( "%s.%s"%(rolectl,right_attr),
                     "%s.rotateY"%(jnts[1]), f=1)
    cmd.delete(all=1,ch=1)
    cmd.connectAttr( "%s.%s"%(rolectl,'rotateY'),
                     "%s.rotateY"%(jnts[2]), f=1)
    cmd.delete(all=1,ch=1)
    toe_attr='Toe_Rotate'
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=toe_attr,min=-90,max=90)
    cmd.connectAttr( "%s.%s"%(rolectl,toe_attr),
                     "%s.rotateY"%(jnts[3]), f=1)
    cmd.delete(all=1,ch=1)
    blend_role_up='Blend_Role_Up'
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=blend_role_up,min=0,max=1)

    blend_degree='Blend_Degree'
    blend_deg=60
    Make_Attribute(ctl=rolectl,at_type="double",Attr_name=blend_degree,min=0,max=blend_deg,def_vall=30)
    cmd.delete(all=1,ch=1)
    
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
    cmd.delete(all=1,ch=1)
    positive_jnt1=jnts[4]
    positive_jnt2=jnts[3]
    negetive_jnt=jnts[2]
    cmd.delete(all=1,ch=1)
    node2=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node2,2)
    cmd.setAttr('%s.colorIfFalseR'%node2,0)
    cmd.delete(all=1,ch=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.firstTerm"%node2, f=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.colorIfFalseG"%node2, f=1)
    cmd.connectAttr( "%s.rotateX"%(rolectl),
                     "%s.colorIfTrueR"%node2, f=1)
    cmd.delete(all=1,ch=1)
    node3=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node3,3)
    cmd.delete(all=1,ch=1)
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
    cmd.delete(all=1,ch=1)
    mdnode=cmd.createNode('multiplyDivide',n=rolectl+'_MD')
    cmd.setAttr('%s.operation'%mdnode,1)
    cmd.connectAttr( '%s.outColorR'%(node4),
                     '%s.input1X'%mdnode, f=1)
    cmd.connectAttr( '%s.outColorG'%(node4),
                     '%s.input2X'%mdnode, f=1)
    cmd.delete(all=1,ch=1)
    cmd.connectAttr( '%s.outputX'%(mdnode),
                     '%s.secondTerm'%node3, f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.colorIfFalseR'%node3, f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.colorIfTrueG'%node3, f=1)
    cmd.delete(all=1,ch=1)
    cmd.connectAttr( "%s.outColorR"%(node2),
                     "%s.firstTerm"%node3, f=1)
    cmd.connectAttr( "%s.outColorR"%(node2),
                     "%s.colorIfFalseG"%node3, f=1)
    cmd.connectAttr( "%s.outColorR"%(node2),
                     "%s.colorIfTrueR"%node3, f=1)
    cmd.connectAttr( "%s.outColorG"%(node2),
                    "%s.rotateX"%(negetive_jnt),
                    f=1)
    cmd.delete(all=1,ch=1)
    pnode1=cmd.createNode('plusMinusAverage',n=rolectl+'_PMA')
    cmd.setAttr('%s.operation'%pnode1,2)
    cmd.connectAttr( "%s.outColorR"%(node3),
                    "%s.input1D[0]"%(pnode1),
                    f=1)
    cmd.connectAttr( '%s.Blend_Degree'%(rolectl),
                     '%s.input1D[1]'%pnode1, f=1)
    cmd.delete(all=1,ch=1)
    pnode2=cmd.createNode('plusMinusAverage',n=rolectl+'_PMA')
    cmd.setAttr('%s.operation'%pnode2,2)
    cmd.connectAttr( "%s.outColorG"%(node3),
                    "%s.input1D[0]"%(pnode2),
                    f=1)
    cmd.connectAttr( "%s.output1D"%(pnode1),
                    "%s.input1D[1]"%(pnode2),
                    f=1)
    cmd.delete(all=1,ch=1)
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
    cmd.move(4,0,0,gp1)
    cmd.move(-4,0,0,gp2)
    L_Jnt=Create_Joints(locators,name_array,prefix='L_',suffix='_Jnt')
    dummy_jnt_orient=[L_Jnt[6],L_Jnt[7]]
    Joint_Orienting(forward_axis=forward_axis,
                    world_up_axis=world_up_axis,jnts=dummy_jnt_orient,
                    based_on_object=1,
                    based_on_world=0)
    cmd.delete(all=1,ch=1)
    #name correction bc these L_Jnt has some '|' int 0 till 5 indexes
    for i,jnt in enumerate(L_Jnt):
        L_Jnt[i]=str(jnt).replace('|','')
    cmd.parent(L_Jnt[1],L_Jnt[0])
    cmd.parent(L_Jnt[2],L_Jnt[1])
    cmd.parent(L_Jnt[3],L_Jnt[2])
    cmd.parent(L_Jnt[4],L_Jnt[3])
    cmd.parent(L_Jnt[5],L_Jnt[4])
    cmd.parent(L_Jnt[6],L_Jnt[5])
    cmd.delete(all=1,ch=1)
    Miror_Joints(jnt=L_Jnt[0],Behavoir=1,
                       last_prefix='L_',new_prefix='R_',
                       Axis=mirror_axis)
    R_Jnt=[]
    for i,jnt in enumerate(L_Jnt):
        R_Jnt.append(str(jnt).replace('L_','R_'))
    cmd.delete(all=1,ch=1)
    Foot_Role_SetupV2(jnts=L_Jnt,rolectl=role_ctl1)
    cmd.delete(all=1,ch=1)
    Foot_Role_SetupV2(jnts=R_Jnt,rolectl=role_ctl2)
    L_fk_jnt=[L_Jnt[6],L_Jnt[7]]
    R_fk_jnt=[R_Jnt[6],R_Jnt[7]]
    Fk_Setup(L_fk_jnt,fk_ctl1,1,target='L_foot_'+suffix)
    cmd.delete(all=1,ch=1)
    Fk_Setup(R_fk_jnt,fk_ctl2,1,target='R_foot_'+suffix)

    cmd.parent('%s_Fk_Ctl_Gp'%(L_Jnt[6]),L_Jnt[5])
    cmd.orientConstraint(L_Jnt[3],'%s_Fk_Ctl_Gp'%(L_Jnt[6]),mo=1)
    cmd.parent('%s_Fk_Ctl_Gp'%(R_Jnt[6]),R_Jnt[5])
    cmd.orientConstraint(R_Jnt[3],'%s_Fk_Ctl_Gp'%(R_Jnt[6]),mo=1)

    cmd.delete(all=1,ch=1)
    cmd.select(cl=1)
    Hid_Joints(jnts=L_Jnt)
    Hid_Joints(jnts=R_Jnt)
    

def Feets():
    names=['Left','Heel','Right','Dummy','Tip','Indie',
           'Ankle','Indie_end']
    Foot_Locators=cmd.listRelatives('FootRole_loc_gp',c=1)
    selection=cmd.ls(sl=1)
    role_ctl=selection[0]
    fk_tip_ctl=selection[1]
    cmd.delete(all=1,ch=1)
    Foot_Rig(name_array=names,forward_axis='X',up_axis='Z',
             mirror_axis='YZ',locators=Foot_Locators,
             role_ctl=role_ctl,fk_ctl=fk_tip_ctl)

def Feets_V2():
    names=['Left','Right','Heel','Toe','Middle','Ankel','Finger','Finger_End']
    #ik=p1
    #fk=p2
    part_1='_P1'
    part_2='_P2'

    p1_names=[jnt+part_1 for jnt in names]
    p2_names=[jnt+part_2 for jnt in names]

    Foot_Locators=cmd.listRelatives('FootRoleV2_loc_gp',c=1)
    Foot_Locators.append(Foot_Locators[4])
    Foot_Locators.append(Foot_Locators[3])
    selection=cmd.ls(sl=1)
    role_ctl=selection[0]
    fk_ctl=selection[1]
    cmd.delete(all=1,ch=1)
    #last f rotation in last code mantain was Z upw is Y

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
    print(tmp_l_jnt)
    print(tmp_r_jnt)
    L_Jnt.append(tmp_l_jnt[0])
    cmd.delete(tmp_l_jnt[1])
    R_Jnt.append(tmp_r_jnt[0])
    cmd.delete(tmp_r_jnt[1])
    for i,j in enumerate(L_Jnt):
        L_Jnt[i]=cmd.rename(L_Jnt[i],str(L_Jnt[i]).replace('_P1_Jnt1','_Jnt'))
        R_Jnt[i]=cmd.rename(R_Jnt[i],str(R_Jnt[i]).replace('_P1_Jnt1','_Jnt'))
    cmd.parent(L_Jnt[0],w=1)
    cmd.parent(R_Jnt[0],w=1)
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
    IK2FKFootRole(jnts=L_Jnt,fk_jnt=L_P2_Jnt,ik_jnt=L_P1_Jnt,blend_ctl='L_Leg_ik2fk',blender_name='Leg')
    IK2FKFootRole(jnts=R_Jnt,fk_jnt=R_P2_Jnt,ik_jnt=R_P1_Jnt,blend_ctl='R_Leg_ik2fk',blender_name='Leg')



def Clavical_Rig():
    name=['Clavical']
    clavical_Locator=cmd.listRelatives('Clavical_loc_gp',c=1)
    fk_clav_ctl1=selection=cmd.ls(sl=1)
    fk_clav_ctl2=cmd.duplicate(selection[0])
    fk_clav_ctl1 = cmd.rename(fk_clav_ctl1,'L_Clavical_fk')
    fk_clav_ctl2 = cmd.rename(fk_clav_ctl2,'R_Clavical_fk')
    cmd.delete(all=1,ch=1)
    L_Jnt=Create_Joints(clavical_Locator,name,prefix='L_',suffix='_Jnt')
    cmd.delete(all=1,ch=1)
    R_jnt=Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis='YZ')
    cmd.delete(all=1,ch=1)
    Fk_Setup(L_Jnt,fk_clav_ctl1,1)
    cmd.delete(all=1,ch=1)
    Fk_Setup(R_jnt,fk_clav_ctl2,1)
    cmd.delete(all=1,ch=1)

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

def Set_Up_GPS():
    cmd.parent('L_Shoulder_Jnt','L_Clavical_Jnt')
    cmd.parent('L_Shoulder_ik_Jnt','L_Clavical_Jnt')
    cmd.parent('L_Shoulder_fk_Jnt','L_Clavical_Jnt')
    cmd.parent('L_Shoulder_fk_Jnt_Fk_Ctl_Gp','L_Clavical_Jnt')
    cmd.parent('R_Shoulder_Jnt','R_Clavical_Jnt')
    cmd.parent('R_Shoulder_ik_Jnt','R_Clavical_Jnt')
    cmd.parent('R_Shoulder_fk_Jnt','R_Clavical_Jnt')
    cmd.parent('R_Shoulder_fk_Jnt_Fk_Ctl_Gp','R_Clavical_Jnt')
    cmd.parent('L_Elbow_ik_Jnt_Pv_Gp','L_L_Shoulder_ik_Jnt_Arm_ik')
    cmd.parent('R_Elbow_ik_Jnt_Pv_Gp','R_R_Shoulder_ik_Jnt_Arm_ik')
    cmd.parent('L_L_Shoulder_ik_Jnt_Arm_ik','L_Clavical_Jnt')
    cmd.parent('R_R_Shoulder_ik_Jnt_Arm_ik','R_Clavical_Jnt')
    cmd.parent('L_thumb_1_Jnt','L_Wrist_Jnt')
    cmd.parent('L_thumb_1_ik_Jnt','L_Wrist_Jnt')
    cmd.parent('L_thumb_1_fk_Jnt','L_Wrist_Jnt')
    cmd.parent('L_index_1_Jnt','L_Wrist_Jnt')
    cmd.parent('L_index_1_ik_Jnt','L_Wrist_Jnt')
    cmd.parent('L_index_1_fk_Jnt','L_Wrist_Jnt')
    cmd.parent('L_middle1_Jnt','L_Wrist_Jnt')
    cmd.parent('L_middle1_ik_Jnt','L_Wrist_Jnt')
    cmd.parent('L_middle1_fk_Jnt','L_Wrist_Jnt')
    cmd.parent('L_ring_1_Jnt','L_Wrist_Jnt')
    cmd.parent('L_ring_1_ik_Jnt','L_Wrist_Jnt')
    cmd.parent('L_ring_1_fk_Jnt','L_Wrist_Jnt')
    cmd.parent('L_pinky_1_Jnt','L_Wrist_Jnt')
    cmd.parent('L_pinky_1_ik_Jnt','L_Wrist_Jnt')
    cmd.parent('L_pinky_1_fk_Jnt','L_Wrist_Jnt')
    cmd.parent('R_thumb_1_Jnt','R_Wrist_Jnt')
    cmd.parent('R_thumb_1_ik_Jnt','R_Wrist_Jnt')
    cmd.parent('R_thumb_1_fk_Jnt','R_Wrist_Jnt')
    cmd.parent('R_index_1_Jnt','R_Wrist_Jnt')
    cmd.parent('R_index_1_ik_Jnt','R_Wrist_Jnt')
    cmd.parent('R_index_1_fk_Jnt','R_Wrist_Jnt')
    cmd.parent('R_middle1_Jnt','R_Wrist_Jnt')
    cmd.parent('R_middle1_ik_Jnt','R_Wrist_Jnt')
    cmd.parent('R_middle1_fk_Jnt','R_Wrist_Jnt')
    cmd.parent('R_ring_1_Jnt','R_Wrist_Jnt')
    cmd.parent('R_ring_1_ik_Jnt','R_Wrist_Jnt')
    cmd.parent('R_ring_1_fk_Jnt','R_Wrist_Jnt')
    cmd.parent('R_pinky_1_Jnt','R_Wrist_Jnt')
    cmd.parent('R_pinky_1_ik_Jnt','R_Wrist_Jnt')
    cmd.parent('R_pinky_1_fk_Jnt','R_Wrist_Jnt')
    cmd.parent('L_L_thumb_1_ik_Jnt_Finger_ik','L_Wrist_Jnt')
    cmd.parent('L_L_index_1_ik_Jnt_Finger_ik','L_Wrist_Jnt')
    cmd.parent('L_L_middle1_ik_Jnt_Finger_ik','L_Wrist_Jnt')
    cmd.parent('L_L_ring_1_ik_Jnt_Finger_ik','L_Wrist_Jnt')
    cmd.parent('L_L_pinky_1_ik_Jnt_Finger_ik','L_Wrist_Jnt')
    cmd.parent('R_R_thumb_1_ik_Jnt_Finger_ik','R_Wrist_Jnt')
    cmd.parent('R_R_index_1_ik_Jnt_Finger_ik','R_Wrist_Jnt')
    cmd.parent('R_R_middle1_ik_Jnt_Finger_ik','R_Wrist_Jnt')
    cmd.parent('R_R_ring_1_ik_Jnt_Finger_ik','R_Wrist_Jnt')
    cmd.parent('R_R_pinky_1_ik_Jnt_Finger_ik','R_Wrist_Jnt')
    cmd.parent('L_thumb_1_fk_Jnt_Fk_Ctl_Gp','L_Wrist_Jnt')
    cmd.parent('L_index_1_fk_Jnt_Fk_Ctl_Gp','L_Wrist_Jnt')
    cmd.parent('L_middle1_fk_Jnt_Fk_Ctl_Gp','L_Wrist_Jnt')
    cmd.parent('L_ring_1_fk_Jnt_Fk_Ctl_Gp','L_Wrist_Jnt')
    cmd.parent('L_pinky_1_fk_Jnt_Fk_Ctl_Gp','L_Wrist_Jnt')
    cmd.parent('R_thumb_1_fk_Jnt_Fk_Ctl_Gp','R_Wrist_Jnt')
    cmd.parent('R_index_1_fk_Jnt_Fk_Ctl_Gp','R_Wrist_Jnt')
    cmd.parent('R_middle1_fk_Jnt_Fk_Ctl_Gp','R_Wrist_Jnt')
    cmd.parent('R_ring_1_fk_Jnt_Fk_Ctl_Gp','R_Wrist_Jnt')
    cmd.parent('R_pinky_1_fk_Jnt_Fk_Ctl_Gp','R_Wrist_Jnt')
    cmd.parent('L_Tigh_ik_Jnt_Pv_Gp','L_L_Leg_ik_Jnt__ik')
    cmd.parent('R_Tigh_ik_Jnt_Pv_Gp','R_R_Leg_ik_Jnt__ik')
    cmd.parent('L_RoleV2_Ctl_Gp','L_L_Leg_ik_Jnt__ik')
    cmd.parent('R_RoleV2_Ctl_Gp','R_R_Leg_ik_Jnt__ik')
    dn=cmd.group(n='Dont_Touch',em=1,w=1)
    cmd.parent('L_Finger_ik2fk_Gp',dn)
    cmd.parent('R_Finger_ik2fk_Gp',dn)
    cmd.parent('L_Arm_ik2fk_Gp',dn)
    cmd.parent('R_Arm_ik2fk_Gp',dn)
    cmd.parent('L_Left_Jnt','L_Foot_ik_Jnt_IK_Ctl')
    cmd.parent('R_Left_Jnt','R_Foot_ik_Jnt_IK_Ctl')
    cmd.parent('L_Foot_ik_Jnt_RPS_IKH','L_Ankel_Jnt')
    cmd.parent('R_Foot_ik_Jnt_RPS_IKH','R_Ankel_Jnt')



# Write_Leg_Loc_File()
# Write_Hand_Loc_File()
# Write_finger_Loc_File()
# Write_FootRole_Loc_File()
# Write_FootRoleV2_Loc_File()
# Write_Clavical_Loc_File()

# Init_All_Locs()
# Hand_Rig()
# Leg_Rig()
Feets_V2()
# Clavical_Rig()
# All_Fingers_Rig()
# Create_All_Twisters()
# Set_Up_GPS()
