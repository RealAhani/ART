import maya.cmds as cmd
import Ribbon as rb1
import Curve as cv1
import Inverse_Kinematic as ik1
import Joint as jc1
import Utility as ut1


### the most important thing is the
### 1. the locators location
### 2. the devision that should be grater than 10
### 3. the number of ctl and the index of them
### 4. the ribbon direction
### 5. the joints forward and up axis
def Create_Ik_Spine():
    number_of_joint_that_needed = 12
    ctl_count = 3
    my_ctl_indexes = [0, 5, 10]
    ### Create the org curve from locators
    Spine_Locators = cmd.listRelatives("Spine_loc_gp", c=1)
    org_cv = cv1.Create_Curve_From_Locators(
        Spine_Locators, name="Org_Spine_Cv", degree=3
    )
    ### Create two curve form org cv to create the ribbon
    nurbs = rb1.Create_Ribbon_From_Curve(
        curve=org_cv, ribbon_name="C_Spine_RBN", ribbon_direction="z"
    )
    ### Create the raw ribbon
    folicol_jnts = rb1.Create_Raw_Ribbon(
        ribbon_optional=nurbs,
        devision=number_of_joint_that_needed,
        forward_axis="X",
        world_up_axis="Z",
        target="Spine",
    )
    ### duplicate folicol jnts to ikspline jnts
    iksp_jnts = [
        cmd.duplicate(jnt, n="Spine_%s_iksp_Jnt" % i)[0]
        for i, jnt in enumerate(folicol_jnts)
    ]
    iksp_jnt_gp = cmd.group(n="Spine_ikspline_Jnt_Gp", w=1, em=1)
    for jnt in iksp_jnts:
        cmd.parent(jnt, iksp_jnt_gp)
    ### parent the joint together to create the chain
    i = len(iksp_jnts) - 1
    for jnt in reversed(iksp_jnts):
        i -= 1
        if i < 0:
            continue
        cmd.parent(jnt, iksp_jnts[i])
    cmd.xform(org_cv, cp=True)
    ### create the ikh spline with  ikspilne controlers
    list = ik1.Create_IKSpline(
        ik_jnts=iksp_jnts,
        first_ik_jnt=iksp_jnts[0],
        last_ik_jnt=iksp_jnts[-1],
        curve=org_cv,
        name="Spine",
        ctl_indexes=my_ctl_indexes,
    )
    cmd.parent(list[0], iksp_jnt_gp)
    ### skin the iksplline controles jnts to org cv
    ut1.Create_Skin_Cluster(
        joints=list[1], cv_or_nurbs=org_cv, name=str(org_cv) + "_cv"
    )
    ### skin ikspline joint chain to ribbon
    ut1.Create_Skin_Cluster(
        joints=iksp_jnts, cv_or_nurbs=nurbs, name=str(nurbs) + "_nurbs"
    )
    ### twist and role with first and last ctl
    first_ctl = list[2][0]
    last_ctl = list[2][-1]
    ik_SpH = list[0]
    twist_node = cmd.createNode("multiplyDivide", n="Spine_twist_MD")
    cmd.setAttr("%s.input2X" % (twist_node), -1)
    cmd.connectAttr("%s.rx" % (first_ctl), "%s.input1X" % (twist_node))
    add_node = cmd.createNode("addDoubleLinear", n="Spine_twist_ADL")
    cmd.connectAttr("%s.rx" % (last_ctl), "%s.input1" % (add_node))
    cmd.connectAttr("%s.outputX" % (twist_node), "%s.input2" % (add_node))
    cmd.connectAttr("%s.rx" % (first_ctl), "%s.roll" % (ik_SpH))
    cmd.connectAttr("%s.output" % (add_node), "%s.twist" % (ik_SpH))
    ### stretch option
    curve_info_node = cmd.createNode("curveInfo", n="Spine_CVIN")
    cmd.connectAttr(
        "%s.worldSpace[0]" % (ut1.Get_Shape_Node_Of_Object(org_cv)[0]),
        "%s.inputCurve" % (curve_info_node),
    )
    stretch_md_node = cmd.createNode("multiplyDivide", n="Spine_stretch_MD")
    cmd.setAttr("%s.operation" % stretch_md_node, 2)
    cmd.connectAttr(
        "%s.arcLength" % (curve_info_node), "%s.input1X" % (stretch_md_node)
    )
    cmd.setAttr(
        "%s.input2X" % stretch_md_node, cmd.getAttr("%s.arcLength" % (curve_info_node))
    )
    stretch_attr_name = "Squash_Stretch"
    ut1.Make_Attribute(
        ctl=first_ctl,
        at_type="long",
        Attr_name=stretch_attr_name,
        min=0,
        max=1,
        def_vall=0,
    )
    condition_node = cmd.createNode("condition", n="Spine_stretch_CND")
    cmd.connectAttr(
        "%s.%s" % (first_ctl, stretch_attr_name), "%s.firstTerm" % (condition_node)
    )
    cmd.setAttr("%s.colorIfTrueR" % (condition_node), 1)
    cmd.connectAttr(
        "%s.outputX" % (stretch_md_node), "%s.colorIfFalseR" % (condition_node)
    )
    for jnt in iksp_jnts:
        cmd.connectAttr("%s.outColorR" % (condition_node), "%s.sx" % (jnt))
    ### volume preservation option
    ### adding 3 attribute on the hip ctl
    ut1.Make_Attribute(
        ctl=first_ctl,
        at_type="long",
        Attr_name="Preserve_Volume",
        min=0,
        max=1,
        def_vall=0,
    )
    attr_upper = "Upper_Volume"
    attr_middle = "Middle_Volume"
    attr_lower = "Lower_Volume"
    ut1.Make_Attribute(ctl=first_ctl, Attr_name=attr_upper, min=-50, def_vall=1, max=60)
    ut1.Make_Attribute(
        ctl=first_ctl, Attr_name=attr_middle, min=-50, def_vall=1, max=60
    )
    ut1.Make_Attribute(ctl=first_ctl, Attr_name=attr_lower, min=-50, def_vall=1, max=60)
    ### create the first volume preservation node with this formula ===> 1/rootsquerof(x) so we can do this simplify with power(x,-0.5)
    volume_md_node = cmd.createNode("multiplyDivide", n="Spine_volume_MD")
    cmd.setAttr("%s.operation" % volume_md_node, 3)
    cmd.setAttr("%s.input2X" % volume_md_node, -0.5)
    cmd.connectAttr("%s.outColorR" % (condition_node), "%s.input1X" % (volume_md_node))
    ### create the option for animator that can on and off the volume preservation attribute created on hip ctl
    volume_condition_node = cmd.createNode("condition", n="Spine_volume_CND")
    cmd.connectAttr(
        "%s.Preserve_Volume" % (first_ctl), "%s.firstTerm" % (volume_condition_node)
    )
    cmd.setAttr("%s.colorIfTrueR" % (volume_condition_node), 1)
    cmd.connectAttr(
        "%s.outputX" % (volume_md_node), "%s.colorIfFalseR" % (volume_condition_node)
    )
    ### calculate the volume with remap value and adding the 3 attribute editation on it to preserve volume with more contorl
    jnt_numbers = len(folicol_jnts)
    number_of_volume_preserved_jnts = jnt_numbers - 2
    ###                              number_ofjoints / (end+start=2) + (offset from end=1)
    mid_index_volume_preserved_jnts = (number_of_volume_preserved_jnts / 2) + 1
    ### you can change this numbers very carefully with knowing the number of influence jnt and mid index and the influence increase and decrease rate (in this case its = 2)
    middle_jnt_min_influence = -4
    middle_jnt_max_influence = 6
    current_attr = attr_lower
    mid_index = mid_index_volume_preserved_jnts
    reverse = False
    ### folicol joints  scale is inherited from ikspline joints with pure direct connection from iksjnts to folicol jnts
    ###exept the first and last joints in each chain (just scale in x (up direction for create the stretch and squash ))
    for i, jnt in enumerate(iksp_jnts):
        if i == 0 or i == (len(iksp_jnts) - 1):
            continue
        else:
            if i == mid_index:
                current_attr = attr_middle
                reverse = not reverse
            elif i < mid_index:
                current_attr = attr_lower
            elif i > mid_index:
                current_attr = attr_upper
            remap = cmd.createNode("remapValue", n="Spine_volume_%s_RV" % (str(i)))
            cmd.connectAttr(
                "%s.outColorR" % (volume_condition_node), "%s.inputValue" % (remap)
            )
            offset_index = (mid_index_volume_preserved_jnts) * 2
            min = middle_jnt_min_influence + offset_index
            max = middle_jnt_max_influence - offset_index
            ut1.Setup_Remap(
                node=remap, input_min=0, input_max=2, output_min=min, output_max=max
            )
            node_remap_md = cmd.createNode(
                "multDoubleLinear", n="Spine_volume_%s_MDL" % (str(i))
            )
            cmd.connectAttr("%s.outColorR" % (remap), "%s.input1" % (node_remap_md))
            cmd.connectAttr(
                "%s.%s" % (first_ctl, current_attr), "%s.input2" % (node_remap_md)
            )
            cmd.connectAttr("%s.output" % (node_remap_md), "%s.sy" % (jnt))
            cmd.connectAttr("%s.output" % (node_remap_md), "%s.sz" % (jnt))
            ### connect scale of folicol jnt to iksjoints
            cmd.connectAttr("%s.s" % (jnt), "%s.s" % (folicol_jnts[i]))
            if reverse:
                ### going down the joint chain
                mid_index_volume_preserved_jnts += 1
            else:
                ### going up the joint chain
                mid_index_volume_preserved_jnts -= 1

    ###clean up the hirarchy
    jc1.Hide_Joints(list[1])
    jc1.Hide_Joints(iksp_jnts)
    ###hide ikhandl
    cmd.setAttr("%s.visibility" % (ik_SpH), 0)
    ###hide curve
    cmd.setAttr("%s.visibility" % (org_cv), 0)


def Create_Fk_Spine():
    ### todo create a chian of joints from the ik spine
    ### todo : solution 1 = create the fk chain ctl for the joints
    ### todo : solution 2 = create the fk chain by attribute chaining to master spine ctl
    ### todo :
    pass


def Create_Rev_Fk_Spine():
    pass


def Create_Spine():
    Create_Ik_Spine()
    Create_Fk_Spine()
    Create_Rev_Fk_Spine()


Create_Spine()
