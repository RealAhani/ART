import maya.cmds as cmd
import pymel.core as pm
import Utility as ut1
import Forward_Kinematic as fk1
import Joint as jc1
import Locator as ltc1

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

####curve_type are 1=Linear ,2=quadratic ,3=cubic, 5=quintic defualt is 3
def Creat_Nurbs_Plane(name='',direction='',curve_type=3,U=0,V=0,width=0.0,length=0.0,is_centimeter=True,insert_in_between_isoparm=False,Horizental=False):
    if is_centimeter:
       length = length / 10.0
    nurb=cmd.nurbsPlane(ax=ut1.Letter_To_Axis(direction),d=curve_type,lr=length,u=U,v=V,w=width,n=name)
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
    #Grouping locs and ribbon
    loc_gp=cmd.group(n='Folicol_Gp',w=1,em=1)
    for loc in locators:
        cmd.parent(loc,loc_gp)
    folicol_jnt=jc1.Create_Joints(Locators_List=locators,Name_List= 
                              ut1.Set_Naming_Convention(temp_name_array=[target+'follicole'],prefix='loc_',suffix='_Jnt',Same_Creation=True,joint_count=numberOfFollicles),prefix='',suffix='')
    #create joints in locator pos and parent them under loc
    #create joint for fk control
    if surface_based:
        for i,jnt in enumerate(folicol_jnt):
            ut1.Move_obj(jnt,locators[i])
            # tmp=cmd.parentConstraint(locators[i],jnt,mo=0)
            # cmd.delete(tmp)
    else:
        jc1.Joint_Orienting(forward_axis=forward_axis,world_up_axis=world_up_axis,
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
    fk_gp=fk1.Fk_Setup(fk_jnts=ctl_jnt,ctl=cmd.circle(r=ctl_radius)[0],scale=scaling,target=target,chain_together=chain_together)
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
        jc1.Hide_Joints(jnts=[fix_lower_first,fix_upper_first])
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
        jc1.Hide_Joints(jnts=[fix_Middle_second,fix_last_second])
    

    master_gp=cmd.group(n=target+'%s_Ribbon_GP'%(Nurbs),w=1,em=1)
    cmd.parent(Nurbs+'_RBN',master_gp)
    cmd.parent(loc_gp,master_gp)
    cmd.parent(target+'_FK_Gp',master_gp)
    #hide the locs and ctl_jnts
    ltc1.Hide_Locators(locators)
    jc1.Hide_Joints(ctl_jnt)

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
        
        cmd.aimConstraint(ikhandles[0],parent_ctl_list[0]+'_Gp',mo=0,aim=ut1.Letter_To_Axis(jnt_forward_axis),
                     u=ut1.Letter_To_Axis(ut1.Pure_Axis_Letter(ribbon_direction)),wut='objectrotation',wuo=ikhandles[0],wu=ut1.Letter_To_Axis(ut1.Pure_Axis_Letter(ribbon_direction)))
        for i in range(row_count+1):
            for j in range(between_ctl_count):
                index=(j+1)+(i*(between_ctl_count+1))
                if index<all_ctl_count:
                    tmp_pc=cmd.pointConstraint(parent_ctl_list[i],parent_ctl_list[i+1],fk_ctl_gps[index], mo=0)[0]
                    ikh_index=0
                    if index>(all_ctl_count/2):
                        ikh_index+=1
                    cmd.aimConstraint(ikhandles[ikh_index],fk_ctl_gps[index],mo=0,aim=ut1.Letter_To_Axis(jnt_forward_axis),
                      u=ut1.Letter_To_Axis(ut1.Pure_Axis_Letter(ribbon_direction)),wut='objectrotation',wuo=ikhandles[ikh_index],wu=ut1.Letter_To_Axis(ut1.Pure_Axis_Letter(ribbon_direction)))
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
        
        
        cmd.aimConstraint(ikhandles[1],parent_ctl_list[1]+'_Gp',mo=0,aim=ut1.Letter_To_Axis(jnt_forward_axis),
                      u=ut1.Letter_To_Axis(ut1.Pure_Axis_Letter(ribbon_direction)),wut='objectrotation',wuo=ikhandles[ikh_index],wu=ut1.Letter_To_Axis(ut1.Pure_Axis_Letter(ribbon_direction)))
        cmd.orientConstraint(main_jnts[-1],parent_ctl_list[-1]+'_Gp',mo=0)
       
        
    return [fk_ctl_gps,folicol_jnt]

def Create_Ribbon_From_Curve(curve1='',curve2='',ribbon_name='ribbon',ctl_count_mode=0,edge_count=1,closed_loop=True,chain_together=False,scaling=False,):
    nurbe=cmd.loft(curve1,curve2,ch=1,u=1,c=0,ar=1,d=3,ss=1,rn=0,po=0,rsn=1)[0]
    Cerate_Ribbon(ribbon_optional=nurbe,ribbon_name=ribbon_name,devision=edge_count+1,Length=10,scaling=scaling,
                  is_horizontal=False,ctl_count_mode=ctl_count_mode,ctl_radius=0.5,
                  target_name='Rifbbon2',cubic_parenting=0,closed_loop=closed_loop,chain_together=chain_together)

###Create a Ribbon from one cv with specific direction
def Create_Ribbon_From_Curve(curve='',ribbon_name='',ribbon_direction=''):
    cv_direction='x'
    b_strait=True
    if str(ribbon_direction).lower()=='x':
        cv_direction='z'
    elif  str(ribbon_direction).lower()=='y' or str(ribbon_direction).lower()=='ny':
        print('the y axis is not supported')
        return
    elif str(ribbon_direction).lower()=='z':
        cv_direction='x'
    elif str(ribbon_direction).lower()=='nx':
        cv_direction='z'
        b_strait=False  
    elif str(ribbon_direction).lower()=='nz':
        cv_direction='x'
        b_strait=False
    cv1=cmd.duplicate(curve,n='L_Spine_cv')[0]
    l_pos=ut1.Letter_To_Axis(cv_direction)
    cmd.move(l_pos[0],l_pos[1],l_pos[2],cv1)
    cv2=cmd.duplicate(curve,n='R_Spine_cv')[0]
    r_pos=ut1.Letter_To_Axis(ut1.Negate_Axis(cv_direction))
    cmd.move(r_pos[0],r_pos[1],r_pos[2],cv2)
    if b_strait:
        nurbe=cmd.loft(cv1,cv2,ch=1,u=1,c=0,ar=1,d=3,ss=1,rn=0,po=0,rsn=1)[0]
    else:
        nurbe=cmd.loft(cv2,cv1,ch=1,u=1,c=0,ar=1,d=3,ss=1,rn=0,po=0,rsn=1)[0]
    nurbe=cmd.rename(nurbe,ribbon_name)
    cmd.delete(nurbe,ch=1)
    cmd.delete(cv1)
    cmd.delete(cv2)
    return nurbe

#########cubic parenting just work with 10 divesion and 3 or 4 main_ctl_count or it work with 2 or 3 in btw ctl between the relative main ctl(between_ctl_count=(devision/main_ctl_count))
# arm lengh e.g = 10 
# leg lengh e.g = 13
# Cerate_Ribbon(ribbon_optional='',ribbon_name='L_Arm',ribbon_direction='Z',devision=10,have_isoparm=1,Length=9.5,
#                   is_horizontal=False,jnt_forward_axis='X',jnt_wup_axis='Y',ctl_count_mode=0,ctl_radius=1,
#                   target_name='Ribbon_Arm',main_ctl_count=3,cubic_parenting=True,closed_loop=False,chain_together=True)
def Create_Ribbon_Bendy_for_limb(ribbon_name='',scaling=False,direction='nz',devision=10,lenght=10,is_horizontal=False,jnt_f='x',jnt_up='y',ctl_mode=0,ctl_radius=1,target_name='',
                                cubic_parenting=False,chain_together=False,in_between_ctls_stay_between_parents=True,main_jnts=[]):
    
    temp=Cerate_Ribbon(ribbon_optional='',ribbon_name=ribbon_name,ribbon_direction=direction,devision=devision,have_isoparm=True,Length=lenght,
                        is_horizontal=is_horizontal,jnt_forward_axis=jnt_f,jnt_wup_axis=jnt_up,ctl_count_mode=ctl_mode,ctl_radius=ctl_radius,scaling=scaling,
                        target_name=target_name,main_ctl_count=3,cubic_parenting=cubic_parenting,chain_together=chain_together,closed_loop=False,
                        in_between_ctls_stay_between_parents=in_between_ctls_stay_between_parents,main_jnts=main_jnts)
    all_ribbon_ctl_gps=temp[0]
    folicol_jnt=temp[1]
    ut1.Move_obj(all_ribbon_ctl_gps[0],main_jnts[0])
    cmd.pointConstraint(main_jnts[0],all_ribbon_ctl_gps[0],mo=0)

    midle_index=len(all_ribbon_ctl_gps)/2
    if midle_index%2 != 0:
        midle_index+=1
    print(midle_index)

    ut1.Move_obj(all_ribbon_ctl_gps[midle_index],main_jnts[1])
    cmd.pointConstraint(main_jnts[1],all_ribbon_ctl_gps[midle_index],mo=0)


    ut1.Move_obj(all_ribbon_ctl_gps[-1],main_jnts[-1])
    cmd.pointConstraint(main_jnts[-1],all_ribbon_ctl_gps[-1],mo=0)

    cmd.orientConstraint(main_jnts[0],target_name+'Fix_up_SCS_IKH',mo=0)
    cmd.orientConstraint(main_jnts[0],target_name+'Fix_lower_SCS_IKH',mo=0)
    # R_Ribbon_ArmFix_up_SCS_IKH
    # R_Ribbon_ArmFix_lower_SCS_IKH
    return folicol_jnt



###raw ribbon does not have fk or any ctl just ribbon and folicols and jnts
###return first folicol jnts and last nurb ribbonn
def Create_Raw_Ribbon(ribbon_name='',ribbon_direction='',devision=0,Length=0.0,have_isoparm=False,is_horizontal=False,forward_axis='',world_up_axis='',target=''):
    master_gp=cmd.group(n=target+'_Master_Ribbon_Gp',w=1,em=1)
    numberOfFollicles=devision-1
    Nurbs=Creat_Nurbs_Plane(name=ribbon_name,direction=ribbon_direction,U=devision,
                                V=1,width=Length,length=1,insert_in_between_isoparm=have_isoparm,Horizental=is_horizontal)[0]
    paramLengthU = pm.PyNode(Nurbs).getShape().minMaxRangeU.get()
    locators=[]
    for i in range(numberOfFollicles):
        uPos = (i/float(numberOfFollicles-1)) * paramLengthU[1]
        pin_to_surface(pm.PyNode(Nurbs), uPos=uPos, vPos=0.5)
        locators.append('%s_foll%s'%(Nurbs,i+1))
    numberOfFollicles=len(locators)
    #Grouping locs and ribbon
    loc_gp=cmd.group(n='Folicol_Gp',w=1,em=1)
    for loc in locators:
        cmd.parent(loc,loc_gp)
    folicol_jnt=jc1.Create_Joints(Locators_List=locators,Name_List= 
                              ut1.Set_Naming_Convention(temp_name_array=[target+'follicole'],prefix='loc_',suffix='_Jnt',Same_Creation=True,joint_count=numberOfFollicles),prefix='',suffix='')
    #create joints in locator pos and parent them under loc
    jc1.Joint_Orienting(forward_axis=forward_axis,world_up_axis=world_up_axis,
                    jnts=folicol_jnt,based_on_object=1,parenting= 0)
    #parent folicol locs to folicol jnts
    for i , jnt in enumerate(folicol_jnt):
        cmd.parent(jnt,locators[i])
    #Clean up the parenting and gps
    cmd.parent(ribbon_name+'_RBN',master_gp)
    cmd.parent(loc_gp,master_gp)
    ltc1.Hide_Locators(locators)
    return [folicol_jnt,Nurbs]

###raw ribbon does not have fk or any ctl just ribbon and folicols and jnts
###return folicol jnts 
def Create_Raw_Ribbon(ribbon_optional='',devision=0,forward_axis='',world_up_axis='',target=''):
    master_gp=cmd.group(n=target+'_Master_Ribbon_Gp',w=1,em=1)
    if devision==0:
        devision=cmd.getAttr('%s.spansU'%(ut1.Get_Shape_Node_Of_Object(ribbon_optional)[0]))+3
    numberOfFollicles=devision-1
    Nurbs=ribbon_optional
    paramLengthU = pm.PyNode(Nurbs).getShape().minMaxRangeU.get()
    locators=[]
    for i in range(numberOfFollicles):
        uPos = (i/float(numberOfFollicles-1)) * paramLengthU[1]
        pin_to_surface(pm.PyNode(Nurbs), uPos=uPos, vPos=0.5)
        locators.append('%s_foll%s'%(Nurbs,i+1))
    numberOfFollicles=len(locators)
    #Grouping locs and ribbon
    loc_gp=cmd.group(n='Folicol_Gp',w=1,em=1)
    for loc in locators:
        cmd.parent(loc,loc_gp)
    folicol_jnt=jc1.Create_Joints(Locators_List=locators,Name_List= 
                              ut1.Set_Naming_Convention(temp_name_array=[target+'follicole'],prefix='loc_',suffix='_Jnt',Same_Creation=True,joint_count=numberOfFollicles),prefix='',suffix='')
    #create joints in locator pos and parent them under loc
    jc1.Joint_Orienting(forward_axis=forward_axis,world_up_axis=world_up_axis,
                    jnts=folicol_jnt,based_on_object=1,parenting= 0)
    #parent folicol locs to folicol jnts
    for i , jnt in enumerate(folicol_jnt):
        cmd.parent(jnt,locators[i])
    #Clean up the parenting and gps
    cmd.parent(Nurbs,master_gp)
    cmd.parent(loc_gp,master_gp)
    ltc1.Hide_Locators(locators)
    return folicol_jnt