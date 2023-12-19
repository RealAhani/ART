import os
import maya.cmds as cmd

def importMayaScript():
    import sys 
    path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','src')
    print(path)
    sys.path.append(path)

importMayaScript()

import Utility as ut

def Create_Locator(name='',obj=''):
    loc=cmd.spaceLocator(n=name)
    ut.Move_obj(loc,obj)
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


def Hide_Locators(locs=[]):
    for loc in locs:
       cmd.setAttr("%sShape.visibility"%loc,0)

def Show_Locators(locs=[]):
    for loc in locs:
       cmd.setAttr("%sShape.visibility"%loc,1)
