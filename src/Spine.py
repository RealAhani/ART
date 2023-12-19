import maya.cmds as cmd
import Ribbon as rb1
import Curve as cv1
import Inverse_Kinematic as ik1

def Create_Ik_Spine():
    ### Create the org curve from locators
    Spine_Locators=cmd.listRelatives('Spine_loc_gp',c=1)
    org_cv=cv1.Create_Curve_From_Locators(Spine_Locators,name='Org_Spine_Cv',degree=3)
    ### Create two curve form org cv to create the ribbon
    nurbs=rb1.Create_Ribbon_From_Curve(curve=org_cv,ribbon_name='C_Spine_RBN',ribbon_direction='z')
    ### Create the raw ribbon
    folicol_jnts=rb1.Create_Raw_Ribbon(ribbon_optional=nurbs,forward_axis='X',world_up_axis='Z',target='Spine')
    ### duplicate folicol jnts to ikspline jnts
    print(folicol_jnts)
    iksp_jnts=[cmd.duplicate(jnt,n='Spine_%s_iksp_Jnt'%i)[0] for i,jnt in enumerate(folicol_jnts)]
    iksp_jnt_gp=cmd.group(n='Spine_ikspline_Jnt_Gp',w=1,em=1)
    print(iksp_jnts)
    for jnt in iksp_jnts:
        cmd.parent(jnt,iksp_jnt_gp)
    ### paprent the joint together to create the chain
    i=len(iksp_jnts)-1
    for jnt in reversed(iksp_jnts):
       i-=1
       if i<0:
           continue
       cmd.parent(jnt,iksp_jnts[i])
    cmd.xform(org_cv, cp=True)
    ### create the ikh spline
    ikh=ik1.Create_IKH(ik_jnts=iksp_jnts,ik_type='IkSP',curve=org_cv)
    
    ###create ikspilne controlers

    ### skin the iksplline controles jnts to org cv

    ### skin ikspline joint chain to ribbon 

    ###clean up the hirarchy


def Create_Fk_Spine():
    pass
def Create_Rev_Fk_Spine():
    pass

def Create_Spine():
    Create_Ik_Spine()
    Create_Fk_Spine()
    Create_Rev_Fk_Spine()

Create_Spine()