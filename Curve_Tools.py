import pymel.core as pm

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



########-------------------------------------CHANGED FROM LINE 42 TO 46-----------------------(Same_Ccreation=False,joint_count=0)------------------------------- 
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
########-------------------------------------CHANGED FROM LINE 42 TO 46-----------------------(Same_Ccreation=False,joint_count=0)------------------------------- 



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
    cmd.delete(all=1,ch=1)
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
    return [master_gp,Ctl_Gp]


###### pass Direction in this format
###### e.g X Y Z or nX nY nZ
###### return an array of float 
###### e.g input(X) return [1.0,0.0,0.0]
def Is_Negation(desired_direction=''):
    if ('N' in desired_direction or 'n' in desired_direction):
        return -1
    else:
        return 1
def Letter_To_Axis(desired_direction=''):
    negate=-1
    if ('X' in desired_direction or 'x' in desired_direction):
        return [Is_Negation(desired_direction),0,0]
    elif('Y' in desired_direction or 'y' in desired_direction):
        return [0,Is_Negation(desired_direction),0]
    elif('Z' in desired_direction or 'z' in desired_direction):
        return [0,0,Is_Negation(desired_direction)]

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
        cmd.delete(all=1,ch=1)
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
                 number_of_ctl=0,ctl_radius=1,target='Ribbon',surface_based=False,closed_loop=False,chain_together=False):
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
                              Set_Naming_Convention(temp_name_array=['follicole'],prefix='loc_',suffix='_Jnt',Same_Creation=True,joint_count=numberOfFollicles),prefix='',suffix='')
    #create joints in locator pos and parent them under loc
    #create joint for fk control
    if surface_based:
        for i,jnt in enumerate(folicol_jnt):
            tmp=cmd.parentConstraint(locators[i],jnt,mo=0)
            cmd.delete(tmp)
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
    fk_gp=Fk_Setup(fk_jnts=ctl_jnt,ctl=cmd.circle(r=ctl_radius)[0],scale=0,target=target,chain_together=chain_together)
    cmd.skinCluster(ctl_jnt,Nurbs,tsb=1,n='%s_nurbe_skin'%(Nurbs), bm=0, sm=0, nw=1)
    for i,jnt in enumerate(ctl_jnt):
        if i==0:continue
        cmd.parent(jnt,'%s_Jnt_Gp'%(target))
    #create fix joint from elbow to shoulder and wrist to elbow
    if have_isoparm :
        fix_upper_first = cmd.duplicate(folicol_jnt[0],name='fix_up1_Jnt',rc=1)[0]
        fix_Middle_second=cmd.duplicate(folicol_jnt[numberOfFollicles/2],name='fix_Middle_Jnt',rc=1)[0]
        fix_lower_first =cmd.duplicate(folicol_jnt[numberOfFollicles/2],name='fix_lower1_Jnt',rc=1)[0]
        fix_last_second=cmd.duplicate(folicol_jnt[-1],name='fix_last_Jnt',rc=1)[0]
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
        ikhandle=cmd.ikHandle(sj=first,ee=last,n='Fix_up_SCS_IKH',sol='ikSCsolver')[0]
        cmd.parent(ikhandle,first_ctl)
        first=fix_last_second
        last=fix_lower_first
        ####Hide ikh
        cmd.setAttr('%s.visibility'%(ikhandle),0)
        ikhandle=cmd.ikHandle(sj=first,ee=last,n='Fix_lower_SCS_IKH',sol='ikSCsolver')[0]
        cmd.parent(ikhandle,Mid_ctl)
        cmd.parent(fix_last_second,last_ctl)
        cmd.parent(fix_Middle_second,Mid_ctl)
        ####Hide ikh
        skin_cluster_name='%s_nurbe_skin'%(Nurbs)
        cmd.setAttr('%s.visibility'%(ikhandle),0)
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
    

    master_gp=cmd.group(n='%s_Ribbon_GP'%(Nurbs),w=1,em=1)
    cmd.parent(Nurbs+'_RBN',master_gp)
    cmd.parent(loc_gp,master_gp)
    cmd.parent(target+'_FK_Gp',master_gp)
    #hide the locs and ctl_jnts
    Hide_Locators(locators)
    Hide_Joints(ctl_jnt)
    return fk_gp[1]
    
    
#####ctl count mode is ====>(0 = all ,1 = every other , 2 = every seconde )
#####is_horizontal is ====>(False=vertical , True = horizental)
#####have_isoparm is ====> (the 2 inbetween devision for knee or elbow)
#####main_ctl_count is ====> (the main controller that should controll other joins like ,[shoulder, elbow, wrist] for hand) this numberr has influence on the foicols count
#####cubic_parenting is ====> if its Flase parent them like the chain , if True parent them like the bipad or cubic
def Cerate_Ribbon(ribbon_optional='',ribbon_name='',ribbon_direction='nZ',devision=10,have_isoparm=False,Length=10,
                  is_horizontal=False,jnt_forward_axis='',jnt_wup_axis='',ctl_count_mode=0,ctl_radius=1,
                  target_name='',main_ctl_count=3,cubic_parenting=True,closed_loop=False,chain_together=True):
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
    fk_ctl_gps=Ribbon_Setup(Nurbs=oNurbs,numberOfFollicles=all_ctl_count,forward_axis=jnt_forward_axis,
              world_up_axis=jnt_wup_axis,have_isoparm=have_isoparm,number_of_ctl=ctl_count_mode,
              ctl_radius=ctl_radius,target=target_name,surface_based=surface_based,closed_loop=closed_loop,chain_together=chain_together)
    print(fk_ctl_gps)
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
    return fk_ctl_gps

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

def Create_Ribbon_From_Curve(curve1='',curve2='',ribbon_name='ribbon',ctl_count_mode=0,edge_count=1,closed_loop=True,chain_together=False):
    nurbe=cmd.loft(curve1,curve2,ch=1,u=1,c=0,ar=1,d=3,ss=1,rn=0,po=0,rsn=1)[0]
    Cerate_Ribbon(ribbon_optional=nurbe,ribbon_name=ribbon_name,devision=edge_count+1,Length=10,
                  is_horizontal=False,ctl_count_mode=ctl_count_mode,ctl_radius=0.5,
                  target_name='Rifbbon2',cubic_parenting=0,closed_loop=closed_loop,chain_together=chain_together)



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
Cerate_Ribbon(ribbon_optional='',ribbon_name='L_Leg',ribbon_direction='nZ',devision=10,have_isoparm=True,Length=10,
                  is_horizontal=False,jnt_forward_axis='X',jnt_wup_axis='Y',ctl_count_mode=0,ctl_radius=1,
                  target_name='Ribbon_Leg',main_ctl_count=3,cubic_parenting=True,closed_loop=False,chain_together=True)

####USAGE Number 2 +++++++(Curve for limbs )###########









#parent ikh and fix jnt to ctls

#ceate point cnstriant btw 3main ctls(  shoulder_ctl , elbow_ctl , wrist_ctl ) and in between ctl to maintain offset btw each ctls

#place each main ctl to the desired loc based on parent constraint

#turn of the visibility of main ctls 


##at last i want to use it like this 
# first set the number of span and check the checkbox for isoparm 
# the direction of nurb and rotation of joints 
# the number of fk joints 
# select the destination joint that i want to place this system
# the ability to reverse the face of the nurb
# 
# ============================================================
# create the nurb from selected curve 
# 1.select the edge loop of the mesh to create outer curve 
# 2. select again for inner loop to create second curve 
# 3.. create the nurbe at location  and then create the system but not need for isoparm and fix joints and edditng the skinnig 
# 
# 
# 
# -------------------NEW SYSTEM IS: IK SPLINE ---------------------------------##
# ITS SIMPLE JUST CREATE SOME IK SPLINE WHIT SPECIFIC JOINT ROTATINO AND THE CUREVE DIRECTION AND THE NUMBER OF CURVE POINTS##
# ---------------------------------------------------------------------------------
#  ---------------------------------------------------------------------------------
# 
# -------------------NEW SYSTEM IS :SPINE ADVANCE ---------------------------------------------------------##
# ---------------------------------------------------------------------------------
#  ---------------------------------------------------------------------------------
# 
# -------------------NEW SYSTEM IS :FK AND IK NECK  ---------------------------------------------------------##
# ---------------------------------------------------------------------------------
#  ---------------------------------------------------------------------------------
# 
# -------------------NEW SYSTEM IS :JAW AND EYE AND EARS AND NOSE AND TEETH AND TOUNG ---------------------------------------------------------##
# ---------------------------------------------------------------------------------
#  ---------------------------------------------------------------------------------
# 
# -------------------NEW SYSTEM IS :LIPS NOSTROLS CHIKS EYLEAD EYEBROW  ---------------------------------------------------------##
# ---------------------------------------------------------------------------------
#  ---------------------------------------------------------------------------------
# 
# -------------------NEW SYSTEM IS :CREATE THE UI FOR ALL SYSTEM BUT ITS BETTER TO BE ALL IN ONE ---------------------------------------------------------##



##====================================================NOW I HAVE THE FULL RIG SYSTEM THAT CAN CREATE FULL HUMAN BODY IN 2MIN BUT TRUST ME ITS ADVANCE AND CLEAN AND REUSABLE 
# =========================================================================