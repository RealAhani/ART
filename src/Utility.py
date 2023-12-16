import maya.cmds as cmd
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
    return Attr_name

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

def Create_Locator(name='',obj=''):
    loc=cmd.spaceLocator(n=name)
    Move_obj(loc,obj)
    return loc

def Create_Locator_From_Cordinate(loc_poses=[],name=''):
        loc_gp=cmd.group(a=1,n=name,em=1,w=1)
        for i in loc_poses:
            loc=cmd.spaceLocator()[0]
            cmd.move(float(i[0]),float(i[1]),float(i[2]),loc,a=1)
            cmd.scale(0.2,0.2,0.2,loc,xyz=1,)
            cmd.parent(loc,loc_gp)

def Create_Locator_From_Selected_Object(obj_list=[],name=''):
    if len(obj_list)!=0:
        spec_loc_arr=[]
        if len(obj_list)==1:
            if name=='':
                name=str(obj_list[0]).lower()+'_loc'
            spec_loc_arr.append(Create_Locator(name=name,obj=obj_list[0])[0])
        else:    
            for obj in obj_list:
                if name=='':
                    name=str(obj).lower()+'_loc'
                spec_loc_arr.append(Create_Locator(name=name,obj=obj)[0])
        return spec_loc_arr

#1=ctl
#2=w_loc
#3=l_loc
#dont name locators and enums the same as each other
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