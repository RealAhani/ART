import maya.cmds as cmd

def Convert_Polymesh_To_Curve(objList=''):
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

def Calcualate_Knot_List(length,degree):
    #### 4 points: 0 0 0 1 1 1
    #### 5 points: 0 0 0 1 2 2 2
    #### 6 points: 0 0 0 1 2 3 3 3
    #### 7 points: 0 0 0 1 2 3 4 4 4
    #### 8 points: 0 0 0 1 2 3 4 5 5 5
    #### 9 points: 0 0 0 1 2 3 4 5 6 6 6
    #### 10 points: 0 0 0 1 2 3 4 5 6 7 7 7
    k_list=[]
    k_range=length+degree-1
    k_num=1
    temp_rarnge=k_range
    for i in range(k_range):
        if i<=2:
            k_list.append(0)
        elif i>2 and temp_rarnge-6!=0:
            k_list.append(k_num)
            k_num+=1
            temp_rarnge-=1
        else:
            k_list.append(k_num)
    return k_list

def Create_Curve_From_Locators(locator_list=[],name='',degree=3):
    # Check if there are at least two locators in the list
    if len(locator_list) < 2:
        print("At least two locators are required to create a curve.")
        return
    # Get positions of all locators
    positions = [cmd.xform(locator, q=True, translation=True, worldSpace=True) for locator in locator_list]
    # Create a smooth cubic curve using the positions

    curve = cmd.curve(n=name,d=degree,p=positions,k=Calcualate_Knot_List(length=(len(positions)),degree=degree))
    return curve
