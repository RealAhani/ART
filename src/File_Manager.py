import os
import maya.cmds as cmd
import Locator as ltc1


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
    ltc1.Create_Locator_From_Cordinate(loc_poses=locs,name=name)

#Dont use this func unlless you know what you are doing
def Path_Setup():
    folder_name='loc_cordinate'
    m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T',folder_name)
    m_folder=''
    try:
        os.mkdir(m_path)
        m_folder=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T',folder_name)
        print(m_folder)
    except:
        m_folder=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T',folder_name)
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
def Write_FootRoleV2_Loc_File():
    m_FN_FootRole_Locator_pos='FootRoleV2.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_FN_FootRole_Locator_pos,folder_path)

#This functions are just for create locators for Specific Body part and to create .txt for locs positions
def Write_FootRole_Loc_File():
    m_FN_FootRole_Locator_pos='FootRole.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_FN_FootRole_Locator_pos,folder_path)

def Write_Clavical_Loc_File():
    m_Clavical_Locator_pos='Clavical.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_Clavical_Locator_pos,folder_path)

def Write_Corrective_Loc_File():
    m_Corrective_Locator_pos='Correctives.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_Corrective_Locator_pos,folder_path)

def Write_Spine_Loc_File():
    m_Spine_Locator_pos='Spine.txt'
    folder_path=Path_Setup()
    save_loc_pos_to_file(m_Spine_Locator_pos,folder_path)

#Use this func freely
def Create_init_Locs(Body_part=1):
    if Body_part==1:
        m_FN_Fingers_Locator_pos='Fingers.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','loc_cordinate',m_FN_Fingers_Locator_pos)
        ReadFile(m_path,'Finger_loc_gp')
    elif Body_part==2:
        m_FN_Leg_Locator_pos='Leg.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','loc_cordinate',m_FN_Leg_Locator_pos)
        ReadFile(m_path,'Leg_loc_gp')
    elif Body_part==3:
        m_FN_Hand_Locator_pos='Hand.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','loc_cordinate',m_FN_Hand_Locator_pos)
        ReadFile(m_path,'Hand_loc_gp')
    elif Body_part==4:
        # m_FN_FootRole_Locator_pos='FootRole.txt'
        # m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','Fast_Rig',m_FN_FootRole_Locator_pos)
        # ReadFile(m_path,'FootRole_loc_gp')
        m_FN_FootRole_Locator_pos='FootRoleV2.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','loc_cordinate',m_FN_FootRole_Locator_pos)
        ReadFile(m_path,'FootRoleV2_loc_gp')
    elif Body_part==5:
        m_Clavical_Locator_pos='Clavical.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','loc_cordinate',m_Clavical_Locator_pos)
        ReadFile(m_path,'Clavical_loc_gp')
    elif Body_part==6:
        m_Clavical_Locator_pos='Correctives.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','loc_cordinate',m_Clavical_Locator_pos)
        ReadFile(m_path,'Correctives_loc_gp')
    elif Body_part==7:
        m_Spine_Locator_pos='Spine.txt'
        m_path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','loc_cordinate',m_Spine_Locator_pos)
        ReadFile(m_path,'Spine_loc_gp')

def Init_All_Locs():
    Create_init_Locs(1)
    Create_init_Locs(2)
    Create_init_Locs(3)
    Create_init_Locs(4)
    Create_init_Locs(5)
    Create_init_Locs(6)
    Create_init_Locs(7)