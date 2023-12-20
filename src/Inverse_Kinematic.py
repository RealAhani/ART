import maya.cmds as cmd
import Utility as ut1
import Locator as ltc1
import Joint as jc1
def Create_PoleVector(ik_jnts=[],pv_ctl='',ikh='',master_ctl=''):
    ut1.Array_check1D(ik_jnts,"Create_PoleVector")
    print('=====================[BEST IK PV POS FOR LOCATORS OF  LEGS IS  0.1<OR BEYOND 0.51 AND FOR ARMS IS -0.51<OR GRATER ]==========================')
    pv_ctl=cmd.rename(pv_ctl,ik_jnts[1]+'_PV_Ctl')
    pv_gp=cmd.group(pv_ctl,n=ik_jnts[1]+'_Pv_Gp',a=1,w=1)
    p1=cmd.xform( ik_jnts[0], q=1, t=1,ws=1)
    p2=cmd.xform( ik_jnts[1], q=1, t=1,ws=1)
    p3=cmd.xform( ik_jnts[2], q=1, t=1,ws=1)
    L_along_zero=False
    R_along_zero=False
    if p2[2]==0:
        print('=====================[ Error prone ik middle jnt location  plz check your middle limb locator position to ba not zero if you want zero locate it at 0.1 or -0.1 ]==========================')
        cmd.error()
        return
    if p2[2]<=0.5 and p2[2]>=0:
        L_along_zero=True
        p2[2]=1
    if p2[2]>=-0.5 and p2[2]<=0:
        R_along_zero=True
        p2[2]=-1
    poly=cmd.polyCreateFacet(p=[(p1),(p2),(p3)])
    
    x=(p3[0]+p1[0])/2
    y=(p1[1]+p3[1])/2
    z=(p1[2]+p3[2])/2
    cmd.move(x,y,z,'%s.scalePivot'%(poly[0]),'%s.rotatePivot'%(poly[0]),rpr=1)
    cmd.scale(7,7,7,poly,r=1)
    point2=cmd.pointPosition(poly[0]+'.vtx[1]',w=1)
    if L_along_zero:
        point2[2]=7
    if R_along_zero:
        point2[2]=-7
    # if point2[2]<7:
    #     point2[2]=-7
    #     for jnt in ik_jnts:
    #             cmd.setAttr('%s.preferredAngleY'%(jnt),-90)
    # if (point2[2]>=(-4) and point2[2]<=0) or (point2[2]<=(4) and point2[2]>=0):
    #     print('=====================[ No ]==========================')
    #     cmd.scale(3,3,3,poly,r=1)
    #     point2=cmd.pointPosition(poly[0]+'.vtx[1]',w=1)
    # if point2[2]<1 and point2[2]>=0:
    #     if 'Leg' in master_ctl:
    #         print('=====================[ Ik Leg is now working ]==========================')
    #         point2[2]+=5
    #         for jnt in ik_jnts:
    #             cmd.setAttr('%s.preferredAngleY'%(jnt),90)
            
    #     else:
    #         print('=====================[ Ik Arm is now working ]==========================')
    #         point2[2]+=-5
    #         for jnt in ik_jnts:
    #             cmd.setAttr('%s.preferredAngleY'%(jnt),-90)
    
    cmd.move(point2[0],point2[1],point2[2],pv_gp,a=1)
    cmd.delete(poly)
    cmd.poleVectorConstraint(pv_ctl,ikh)
    annotate=cmd.annotate(pv_ctl,tx=ik_jnts[0][0]+'_PV',p=point2)
    cmd.setAttr('%s.template'%(annotate),1)
    annotation_name=str(annotate).replace('Shape','')
    ut1.Move_obj(annotation_name,ik_jnts[1])
    jntorg=str(ik_jnts[1]).replace('_ik','')
    cmd.parent(annotation_name,jntorg)
    cmd.select(cl=1)
    ut1.Lock_Hide(pv_ctl,scale=1,visibility=1,rotate=1)
    if master_ctl!='':
        cmd.parent(pv_gp,master_ctl)
    cmd.setAttr('%s.rotateOrder'%(pv_ctl),cmd.getAttr('%s.rotateOrder'%(ik_jnts[1])))
    loc=ltc1.Create_Locator_From_Selected_Object([pv_ctl])
    return loc

#ik handle 
#ik_type are these
# ikRPS
# ikSCS
def Create_IKH(ik_jnts=[],ctl=[],ik_type='ikRPS',start_ik=0,end_ik=-1,master_ctl=''):
    ut1.Array_check2D(ik_jnts,ctl,'Create_IKH')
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
    ut1.Lock_Hide(ikh_ctl,scale=1,visibility=1)
    return dummy_loc

### create ikspline with ctl in specific index that given and retutn a list
def Create_IKSpline(ik_jnts=[],first_ik_jnt='',last_ik_jnt='',curve='',name='',ctl_indexes=[]):
    master_ctl=cmd.group(n='Master_%s_Ikspline_Ctl_GP'%(name),w=1,em=1)
    ctl_jnts=[]
    ctls=[]
    ikhandle=cmd.ikHandle(sj=first_ik_jnt,ee=last_ik_jnt,c=curve,ccv=0,n=str(name)+'_SPLINE_IKH',sol='ikSplineSolver')[0]
    
    for index,i in enumerate(ctl_indexes):
        tmp_name=str(name)+'_'+str(index)
        temp=ut1.Cerate_Circle_CTL(name=tmp_name+'_IKSP_Ctl',destinatin_obj=ik_jnts[i],radius=3)
        gp=temp[0]
        ctl=temp[1]
        ctl_jnt= jc1.Create_Joints(Locators_List=[gp],Name_List=[tmp_name],prefix='IKSp_',suffix='_Jnt',radius=2)[0]
        tempoc=cmd.orientConstraint(ik_jnts[i],ctl_jnt,mo=0)
        cmd.delete(tempoc)
        cmd.makeIdentity(ctl_jnt,a=1,r=1)
        ctl_jnts.append(ctl_jnt)
        ctls.append(ctl)
        cmd.parent(gp,master_ctl)
        cmd.parent(ctl_jnt,ctl)


    return [ikhandle,ctl_jnts,ctls,master_ctl]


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
        ut1.Move_obj(obj=transform,destinatin=jnt)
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
    ut1.Make_Attribute(ctl=ctl,at_type="long",Attr_name=Attr_name,min=0,max=1,def_vall=0)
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
    ut1.Make_Attribute(ctl=ctl,at_type="double",Attr_name=Attr_name,min=-6500,max=6500,def_vall=0)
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
    ut1.Make_Attribute(ctl=ctl,at_type="long",Attr_name=Attr_name,min=0,max=1,def_vall=0)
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
    ut1.Make_Attribute(ctl=ctl,at_type="double",Attr_name=Attr_name,min=-6500,max=6500,def_vall=0)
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
    ut1.Array_check2D(ik_jnts,ctl,'Ik_Setup')
    dummy_loc=''
    #naming ctl and position that
    gp_suffix= "_Ik_Ctl_Gp"
    ctl_suffix="_IK_Ctl"
    master_ctl=cmd.rename(cmd.duplicate(ctl[0]),'Master_'+ik_jnts[0]+ctl_suffix)
    master_gp_name='Master_'+ik_jnts[0]+gp_suffix
    master_gp=cmd.group(master_ctl,n=master_gp_name,a=1,w=1)
    ut1.Move_obj(master_gp,ik_jnts[0])
    cmd.setAttr('%s.rotateOrder'%(master_ctl),cmd.getAttr('%s.rotateOrder'%(ik_jnts[0])))
    ikh_ctl=ctl[0]=cmd.rename(ctl[0],ik_jnts[-1]+ctl_suffix)
    ikh_gp=cmd.group(ctl[0],n=ik_jnts[-1]+gp_suffix,a=1,w=1)
    ut1.Move_obj(ikh_gp,ik_jnts[-1])
    pv_ctl=ik_jnts[1]+'_PV_Ctl'
    cmd.parent(ikh_gp,master_ctl)
    dummy_loc=Create_IKH(ik_jnts=ik_jnts,ctl=ctl,ik_type=ik_type,start_ik=start_ik,end_ik=end_ik,master_ctl=master_ctl)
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
    ut1.Lock_Hide(master_ctl,scale=1,visibility=1)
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
        ut1.Lock_Hide(blend_ctl,scale=1,rotate=1,translate=1,visibility=1)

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
