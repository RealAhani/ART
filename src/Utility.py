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

#lock and hide the attribute boolean 0=fase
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

def Move_obj(obj='',destinatin=''):
    cnt=cmd.parentConstraint(destinatin,obj,mo=0,dc=1,dr=1)
    cmd.delete(cnt)

def Cerate_Circle_CTL(name='',radius=1,destinatin_obj=''):
    ctl=cmd.circle(n=name,r=radius)[0]
    ctl_gp=cmd.group(n=name+'_Gp',w=1,em=1)
    cmd.parent(ctl,ctl_gp)
    Move_obj(ctl_gp,destinatin_obj)
    return [ctl_gp,ctl]

# types long double enum bool
def Make_Attribute(ctl='',at_type="double",Attr_name='',min=0,max=1,def_vall=0,enums=[]):
    if at_type=='enum':
        cmd.addAttr(ctl, ln=Attr_name, at = at_type,
                 dv=def_vall, keyable = True ,hxv=1,hnv=1,en='%s:%s:'%(enums[0],enums[1]))
    else:
        cmd.addAttr(ctl, ln=Attr_name, at = at_type,
                 dv=def_vall, keyable = True ,hxv=1,hnv=1,min=min,max=max)
    return Attr_name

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


def Get_Shape_Node_Of_Object(selected_object=''):
    # Get the selected object(s)
    if not selected_object:
        print("Please select an object.")
        return
    # Use listRelatives with the shapes flag to get the shape node(s)
    shape_nodes = cmd.listRelatives(selected_object, shapes=True)
    if shape_nodes:
        print("The shape node(s) of the selected object (%s): %s" %(selected_object,shape_nodes))
    else:
        print("The selected object (%s) has no shape node."%(selected_object))
        return 
    return shape_nodes

def Center_Pivot(obj=''):
    cmd.xform(obj,cp=1)

def Create_Skin_Cluster( joints=[] , cv_or_nurbs='' , name=''):
    cmd.skinCluster(joints,cv_or_nurbs,tsb=1,n='%s_skin'%(name), bm=0, sm=0, nw=1)
    
def Setup_Remap(node='',input_min=0.0,input_max=2.0,output_min=-4.0,output_max=6.0):
    cmd.setAttr('%s.inputMin'%(node),input_min)
    cmd.setAttr('%s.inputMax'%(node),input_max)
    cmd.setAttr('%s.outputMin'%(node),output_min)
    cmd.setAttr('%s.outputMax'%(node),output_max)