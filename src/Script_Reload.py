from imp import reload
import os
import shutil

def importMayaScript():
    import sys 
    path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','src')
    print(path)
    sys.path.append(path)

def delete_and_copy_files(address, files_to_copy):
    try:
        # Delete everything in the specified address
        for file_name in os.listdir(address):
            file_path_to_delete = os.path.join(address, file_name)
            if os.path.isfile(file_path_to_delete):
                os.remove(file_path_to_delete)
            elif os.path.isdir(file_path_to_delete):
                shutil.rmtree(file_path_to_delete)

        # Copy each file from the list to the specified address
        for file_path in files_to_copy:
            shutil.copy(file_path, address)

        print("Operation completed successfully: (%s) files copied to %s"%(len(files_to_copy),address))

    except Exception as e:
        print("Error: %s "%(e))

def print_files_in_current_directory(file_extention='.txt',current_directory=''):
    try:
        files=[]
        # Get the current directory
        # current_directory = os.getcwd()
        # List all .py files in the current directory
        py_files_in_directory = [f for f in os.listdir(current_directory) if f.endswith(file_extention) and os.path.isfile(os.path.join(current_directory, f))]

        if py_files_in_directory:
            print("Python files (%s) in the current directory:"%(file_extention))
            for file_name in py_files_in_directory:
                print(file_name)
                files.append(file_name)
        else:
            print("No Python files (%s) found in the current directory."%(file_extention))
        return files
    except Exception as e:
        print("Error: %s "%(e))

def Correct_Maya_Scrript_Folder():
    maya_script_path=os.path.join(os.path.expanduser('~'),'maya','scripts','A_R_T','src')
    print(maya_script_path)
    current_diectory='C:/Users/gigabyte/Desktop/A_R_T/src'
    files_name=print_files_in_current_directory('.py',current_diectory)
    print(files_name)
    files=[current_diectory+'/'+file for file in files_name]
    print(files)
    delete_and_copy_files(address=maya_script_path,files_to_copy=files)
    importMayaScript()
    import main as mymain
    import Utility as ut1
    import Forward_Kinematic as fk1
    import Inverse_Kinematic as ik1
    import Ribbon as rb1
    import File_Manager as fm1
    import Curve as cv1
    import Joint as jc1
    import Locator as ltc1
    import Corrective as cr1
    import Spine as sp1
    reload(ut1)
    reload(fk1)
    reload(ik1)
    reload(rb1)
    reload(fm1)
    reload(cv1)
    reload(jc1)
    reload(ltc1)
    reload(cr1)
    reload(sp1)
    reload(mymain)

Correct_Maya_Scrript_Folder()