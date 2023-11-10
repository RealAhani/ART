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
    end=len(jnts) - 2
    for jnt in reversed(jnts):
        if not end<0:
            cmd.parent(jnt,jnts[end])
            end-=1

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


def Fk_Setup(fk_jnts=[],ctl=''):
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
        cnstr=cmd.parentConstraint(fk_jnts[index],gp,mo=0,dc=1,dr=1)
        cmd.delete(cnstr)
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

def Create_PoleVector(ik_jnts=[],pv_ctl='',ikh=''):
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
    cmd.move(point2[0],point2[1],point2[2],pv_gp,a=1)
    cmd.poleVectorConstraint(pv_ctl,ikh)
    cmd.delete(poly)
    annotate=cmd.annotate(pv_ctl,tx=ik_jnts[0][0]+'_PV',p=point2)
    cmd.setAttr('%s.template'%(annotate),1)
    annotation_name=str(annotate).replace('Shape','')
    cntr1=cmd.parentConstraint(ik_jnts[1],annotation_name,mo=0,dc=1,dr=1)
    cmd.delete(cntr1)
    jntorg=str(ik_jnts[1]).replace('_ik','')
    cmd.parent(annotation_name,jntorg)
    cmd.select(cl=1)

#ik handle 
#ik_type are these
# ikRPS
# ikSCS
def Create_IKH(ik_jnts=[],ctl=[],ik_type='ikRPS',start_ik=0,end_ik=-1):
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
        Create_PoleVector(ik_jnts,ikpv_ctl,ikhandle)
    elif ik_type=='ikSCS':
        first=ik_jnts[start_ik]
        last=ik_jnts[end_ik]
        ikhandle=cmd.ikHandle(sj=first,ee=last,n=ik_jnts[2]+'_SCS_IKH',sol='ikSCsolver')[0]
        cmd.parent(ikhandle,ikh_ctl)
        cmd.orientConstraint(ikh_ctl,ik_jnts[2],mo=1)
        cmd.setAttr('%s.visibility'%ikhandle,0)

#Ik _setup for both sides
def Ik_Setup(ik_jnts=[],ctl=[],ik_type='ikRPS',target='default',start_ik=0,end_ik=-1):
    Array_check2D(ik_jnts,ctl,'Ik_Setup')
    #naming ctl and position that
    gp_suffix= "_Ik_Ctl_Gp"
    ctl_suffix="_IK_Ctl"
    ikh_ctl=ctl[0]=cmd.rename(ctl[0],ik_jnts[-1]+ctl_suffix)
    ikh_gp=cmd.group(ctl[0],n=ik_jnts[-1]+gp_suffix,a=1,w=1)
    cnstr1=cmd.parentConstraint(ik_jnts[-1],ikh_gp,mo=0,dc=1,dr=1)
    cmd.delete(cnstr1)
    ik_gp=cmd.group(em=1,a=1,n=ik_jnts[0][0]+'_'+ik_jnts[0]+'_'+target+'_ik',w=1)
    cmd.parent(ikh_gp,ik_gp)
    Create_IKH(ik_jnts=ik_jnts,ctl=ctl,ik_type=ik_type,start_ik=start_ik,end_ik=end_ik)

def IK2FK(jnts=[],fk_jnt=[],ik_jnt=[],blend_ctl='',blender_name=''):
    ik = ''
    fk = '' 
    skin = ''
    # blender ctl name === L_Arm_ik2fk
    blend_ctl = cmd.rename(blend_ctl,jnts[0][0]+'_'+blender_name+'_ik2fk')
    # attr Name === currentjntname_Arm_ik2fk
    attrName =jnts[0]+"_"+ blender_name+"_ik2fk"
    for i,jnt in enumerate(jnts):
        ik = ik_jnt[i]
        fk = fk_jnt[i]
        skin = jnt
        blendColors = cmd.createNode("blendColors", 
                                     n = "%s_BLEND"%skin )
        attr = "rotate"
        cmd.connectAttr( "%s.%s"%(ik, attr),
                         "%s.color1"%blendColors, f=1)
        cmd.connectAttr( "%s.%s"%(fk, attr), "%s.color2"%blendColors, f=1)
        cmd.connectAttr( "%s.output"%blendColors, "%s.%s"%(skin, attr), f=1)
        attrExists = cmd.attributeQuery(attrName, node = blend_ctl, exists = True)
        if not attrExists:
            cmd.addAttr(blend_ctl, ln=attrName, at = "double", dv=0, min=0, max=1, keyable = True)
        cmd.connectAttr( "%s.%s"%(blend_ctl, attrName), "%s.blender"%blendColors, f=1)
    #hide fk and ik ctls based on ik2fk value
    rvs=cmd.createNode('reverse',n=blender_name+jnts[0]+'_Vis_RVS')
    cmd.connectAttr('%s.%s'%(blend_ctl,attrName),ik_jnt[0][0]+'_'+ik_jnt[0]+'_'+blender_name+'_ik.visibility',f=1)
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
    fk_ctl1=''
    ik_ctl1=''
    pv_ctl1=''
    ik_ctl2=''
    pv_ctl2=''
    blend_ctl1=''
    blend_ctl2=''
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
        if ik_type=='ikRPS':
            #last index of selection is pv_ctl
            if(i==(len(selection)-1)):
                pv_ctl1=cmd.duplicate(selection[i])
                fk_ctl2=cmd.duplicate(fk_ctl1)
                ik_ctl2=cmd.duplicate(ik_ctl1)
                pv_ctl2=cmd.duplicate(pv_ctl1)
                blend_ctl2=cmd.duplicate(blend_ctl1)
                ctls_ik1=[ik_ctl1,pv_ctl1]
                ctls_ik2=[ik_ctl2,pv_ctl2]
            elif(i==(len(selection)-2)):
                ik_ctl1=cmd.duplicate(selection[i])
            elif(i==(len(selection)-3)):
                fk_ctl1=cmd.duplicate(selection[i])
            elif(i==(len(selection)-4)):
                blend_ctl1=cmd.duplicate(selection[i])
            # else:
            #     Locators.append(selection[i])
        else:
            #last index of selection is pv_ctl
            if(i==(len(selection)-1)):
                fk_ctl1=cmd.duplicate(selection[i])
                fk_ctl2=cmd.duplicate(fk_ctl1)
                ik_ctl2=cmd.duplicate(ik_ctl1)
                blend_ctl2=cmd.duplicate(blend_ctl1)
                ctls_ik1=[ik_ctl1]
                ctls_ik2=[ik_ctl2]
            elif(i==(len(selection)-2)):
                ik_ctl1=cmd.duplicate(selection[i])
            elif(i==(len(selection)-3)):
                blend_ctl1=cmd.duplicate(selection[i])
            # else:
            #     Locators.append(selection[i])
    Name=name_array
    cmd.delete(all=1,ch=1)
    L_Jnt=Create_Joints(Locators,Name,prefix='L_',suffix='_Jnt')
    Joint_Orienting(forward_axis=forward_axis,world_up_axis=up_axis,jnts=L_Jnt,based_on_object=orient_obj,based_on_world=orient_world)
    L_ik_jnt=Duplicate_Joints(L_Jnt,suffix="_ik_Jnt")
    L_fk_jnt=Duplicate_Joints(L_Jnt,suffix="_fk_Jnt")
    cmd.delete(all=1,ch=1)
    R_jnt=Miror_Joints(jnt=L_Jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_ik_jnt=Miror_Joints(jnt=L_ik_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    R_fk_jnt=Miror_Joints(jnt=L_fk_jnt[0],Behavoir=1,last_prefix='L_',new_prefix='R_',Axis=mirror_axis)
    cmd.delete(all=1,ch=1)
    Fk_Setup(L_fk_jnt,fk_ctl1)
    cmd.delete(all=1,ch=1)
    Fk_Setup(R_fk_jnt,fk_ctl2)
    cmd.delete(all=1,ch=1)
    Ik_Setup(ik_jnts=L_ik_jnt,ctl=ctls_ik1,ik_type=ik_type,target=blender_name,start_ik=0,end_ik=-1)
    cmd.delete(all=1,ch=1)
    Ik_Setup(ik_jnts=R_ik_jnt,ctl=ctls_ik2,ik_type=ik_type,target=blender_name,start_ik=0,end_ik=-1)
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
def Write_FootRole_Loc_File():
    m_FN_FootRole_Locator_pos='FootRole.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_FN_FootRole_Locator_pos,folder_path)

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
        m_FN_FootRole_Locator_pos='FootRole.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','Fast_Rig',m_FN_FootRole_Locator_pos)
        ReadFile(m_path,'FootRole_loc_gp')

def Init_All_Locs():
    Create_init_Locs(1)
    Create_init_Locs(2)
    Create_init_Locs(3)
    Create_init_Locs(4)

def Hand_Rig():
    Hand_Locators=cmd.listRelatives('Hand_loc_gp',c=1)
    Start_Rig(name_array=['Shoulder','Elbow','Wrist'],locatorlist=Hand_Locators,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikRPS',blender_name='Arm')

def Leg_Rig():
    Leg_Locators=cmd.listRelatives('Leg_loc_gp',c=1)
    Start_Rig(name_array=['Leg','Tigh','Foot'],locatorlist=Leg_Locators,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikRPS',blender_name='Leg')

def Finger_Rig(name_array=[],forward_axis='',up_axis='',mirror_axis=''
              ,orient_obj=1,orient_world=0,ik_type='ikRPS',blender_name='',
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
    Fk_Setup(L_fk_jnt,fk_ctl1)
    cmd.delete(all=1,ch=1)
    Fk_Setup(R_fk_jnt,fk_ctl2)
    cmd.delete(all=1,ch=1)
    Ik_Setup(ik_jnts=L_ik_jnt,ctl=ctls_ik1,ik_type=ik_type,target=blender_name,start_ik=start_ik,end_ik=end_ik)
    cmd.delete(all=1,ch=1)
    Ik_Setup(ik_jnts=R_ik_jnt,ctl=ctls_ik2,ik_type=ik_type,target=blender_name,start_ik=start_ik,end_ik=end_ik)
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
    Finger_Rig(name_array=thumb_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=thumb_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=0,end_ik=-1)
    index_jnt=['index_1','index_2','index_3','index_4','index_5']
    index_locs=[Fingers_Locators[4],Fingers_Locators[5],Fingers_Locators[6],Fingers_Locators[7],Fingers_Locators[8]]
    Finger_Rig(name_array=index_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=index_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    middle_jnt=['middle1','middle2','middle3','middle4','middle5']
    middle_locs=[Fingers_Locators[9],Fingers_Locators[10],Fingers_Locators[11],Fingers_Locators[12],Fingers_Locators[13]]
    Finger_Rig(name_array=middle_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=middle_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    ring_jnt=['ring_1','ring_2','ring_3','ring_4','ring_5']
    ring_locs=[Fingers_Locators[14],Fingers_Locators[15],Fingers_Locators[16],Fingers_Locators[17],Fingers_Locators[18]]
    Finger_Rig(name_array=ring_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=ring_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)
    pinky_jnt=['pinky_1','pinky_2','pinky_3','pinky_4','pinky_5']
    pinky_locs=[Fingers_Locators[19],Fingers_Locators[20],Fingers_Locators[21],Fingers_Locators[22],Fingers_Locators[23]]
    Finger_Rig(name_array=pinky_jnt,forward_axis='X',up_axis='Y',mirror_axis='YZ',
              orient_obj=1,orient_world=0,ik_type='ikSCS',blender_name='Finger',
              locators=pinky_locs,blend_ctl1=blend_ctl1,blend_ctl2=blend_ctl2,fk_ctl=fk_ctl,ik_ctl=ik_ctl,start_ik=1,end_ik=-1)

def Foot_Role_Setup(jnts=[],rolectl=''):
    positive_jnt=jnts[0]
    negetive_jnt=jnts[2]
    node=cmd.createNode('condition',n=rolectl+'_CND')
    cmd.setAttr('%s.operation'%node,2)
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

# Write_Leg_Loc_File()
# Write_Hand_Loc_File()
# Write_finger_Loc_File()
# Write_FootRole_Loc_File()

Init_All_Locs()
Hand_Rig()
Leg_Rig()
Feets()
All_Fingers_Rig()