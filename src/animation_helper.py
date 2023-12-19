import maya.cmds as cmd
import sys
#################################################################
#################################################################
####                                                         ####
####                   IK2FK_CTL_CONVERTOR                   ####
####                                                         ####
#################################################################
#################################################################
def Current_state_Recognization(ctl_name='',blender_attr_name=''):
    state=''
    is_ik=0
    if '2fk' in blender_attr_name:
        value=cmd.getAttr("%s.%s"%(ctl_name,blender_attr_name))
        if value==0:
            state="Fk"
            is_ik=0
        else:
            state='Ik'
            is_ik=1
    sys.stdout1.write("this %s is in %s state"%(str(ctl_name).split('_ik2fk')[0],state))
    return is_ik

def Match_Transfomr(object='',destinatin=''):
    cmd.matchTransform(destinatin,object,pos=1,rot=1,scl=1)


def Convert_State(ctl_name='',blender_attr_name=''):
    if(Current_state_Recognization(ctl_name=ik2fk_ctl,blender_attr_name=blender_attr_name)==0):
        ### we are in Fk and want  to convert to Ik 
        Match_Transfomr(up_loc,ik_master)
        Match_Transfomr(lower_loc,ik_ctl)
        Match_Transfomr(fk_pv_loc,pv_ctl)
        cmd.setAttr('%s.%s'%(ctl_name,blender_attr_name),1)
    else:
         ### we are in Ik and want  to convert to Fk
        Match_Transfomr(up_loc,fk_ctl_up)
        Match_Transfomr(mid_loc,fk_ctl_mid)
        Match_Transfomr(lower_loc,fk_ctl_down)

        Match_Transfomr(pv_ctl,fk_pv_loc)
        cmd.setAttr('%s.%s'%(ctl_name,blender_attr_name),0)

ik2fk_ctl=cmd.ls(sl=1)[0]
blender_attr_name='Shoulder_Jnt_Arm_ik2fk'
fk_ctl_up='L_Shoulder_fk_Jnt_FK_Ctl'
fk_ctl_mid='L_Elbow_fk_Jnt_FK_Ctl'
fk_ctl_down='L_Wrist_fk_Jnt_FK_Ctl'

ik_master='Master_L_Shoulder_ik_Jnt_IK_Ctl'
ik_ctl='L_Wrist_ik_Jnt_IK_Ctl'
pv_ctl='L_Elbow_ik_Jnt_PV_Ctl'


up_loc='locator40'
mid_loc='locator41'
lower_loc='locator42'

fk_pv_loc='locator38'

Convert_State(ctl_name=ik2fk_ctl,blender_attr_name=blender_attr_name)