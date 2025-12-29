#!/usr/bin/python
# -*- coding: UTF-8 -*-
'''按名称批量传递蒙皮权重工具
源模型组和目标模型组下的模型按名称匹配进行权重传递
作者：chaoweichen
版本：2.01
日期：2025-12-28
使用说明：
1. 将源模型组和目标模型组导入Maya场景中
2. 运行此脚本，打开UI界面
3. 选择源模型组和目标模型组
4. 点击“传递权重”按钮，开始按名称传递权重
注意事项：
- 源模型和目标模型的命名规则需一致，脚本会根据名称的最后两部分进行匹配
- 确保源模型已绑定蒙皮权重
- 传递过程中会打印成功和失败的模型列表，便于检查结果
更新内容：
- 2.01版本：
1、新增了自动打入最新模型文件的功能，方便用户快速获取最新模型进行权重传递；
2、导入模型后会自动更新ui中的目标模型组；
- 2.0版本：
1、修复了重复模型名称导致的传递错误问题;
2、新增了源模型组选择功能;
3、支持不同角色之间传递权重，可以按相同名称特征的部件来匹配权重传递;
4、优化了UI界面布局;
- 1.0版本：
1、初始版本，实现了按名称批量传递蒙皮权重的基本功能
2、增加了UI界面，方便用户操作
后续优化方向：
- 支持按文件路径获取目标模型并导入场景后传递权重
- 支持更多的权重传递选项，如按顶点顺序传递等
- 增添单对单模型权重传递功能按钮
- 提供日志文件输出，记录传递过程和结果
- UI界面美化
'''
import maya.cmds as cmds
import maya.mel as mel

def transferSingleSkinWeight(sourceModel,targetModel):
    '''传递单个模型的蒙皮权重'''
    if not (cmds.objExists(sourceModel) and cmds.objExists(targetModel)):
        cmds.warning(u'目标模型或源模型不存在')
        return False
    try:
        #查找源模型蒙皮节点和获取影响骨骼
        sourceSkinCluster = mel.eval('findRelatedSkinCluster "{}"'.format(sourceModel))#查找源模型蒙皮节点
        if not sourceSkinCluster:
            cmds.warning(u'在源模型{}上未找到蒙皮节点'.format(sourceModel))
            return False
        influenceJoints = cmds.skinCluster(sourceSkinCluster,query = True,influence = True )
        '''
        print u"源模型{}的影响骨骼有{}个".format(sourceModel,len(influenceJoints))
        for joint in influenceJoints:
            print joint
        '''
        #获取目标模型蒙皮节点，没有的话创建
        targetSkinCluster = mel.eval('findRelatedSkinCluster "{}"'.format(targetModel))
        if not targetSkinCluster:
            targetSkinCluster = cmds.skinCluster(
                influenceJoints,targetModel,toSelectedBones=True,
                maximumInfluences=4)#使用相同的骨骼列表为目标模型创建蒙皮节点
        #使用maya自带传递权重工具传递
        cmds.select(sourceModel, targetModel, replace=True)
        mel.eval('copySkinWeights -noMirror -surfaceAssociation closestPoint -influenceAssociation oneToOne;')
        print u"权重已成功传递{}>>>{}".format(sourceModel,targetModel)
        return True
    except Exception as e :
        cmds.warning(u"传递错误：{}".format(str(e)))
        return False


def transferSkinClusterByName(sourceGroup,targetGroup):
    '''按名称批量传递蒙皮权重'''
    successfulTransfers = []
    failedTransfers = []
    
    if not cmds.objExists(sourceGroup):
        cmds.warning(u"源模型组{}不存在".format(sourceGroup))
        return
    if not cmds.objExists(targetGroup):
        cmds.warning(u"目标模型组{}不存在".format(targetGroup))
        return
    def getModelsInGroup(group):
        '''获取组下所有模型的transform节点'''
        modelShapes = cmds.listRelatives(group,allDescendents=True,type="mesh", fullPath=False) or []
        if not modelShapes:
            print u"{}下不存在模型节点".format(group)
            return
        return list({cmds.listRelatives(shape, parent=True, fullPath=False)[0] for shape in modelShapes if not shape.endswith("Orig")})
    
    sourceModels = getModelsInGroup(sourceGroup)
    
    #调试 print allModels
    if not sourceModelShapes:
        print u"{}下不存在源模型节点".format(sourceGroup)
        return
    if not targetModelShapes:
        print u"{}下不存在目标模型节点".format(targetGroup)
        return

    
    '''
    #调试 打印所有源模型列表和目标模型列表
    print u"源模型列表:一共{}个模型".format(len(allSourceModels))
    for model in allSourceModels:
        print model
    print u"目标模型列表:一共{}个模型".format(len(allTargetModels))
    for model in allTargetModels:
        print model
    '''
    
    #按找名称批量寻找源模型并传递权重
    for targetModel in allTargetModels:
        print u"正在处理目标模型{}".format(targetModel)
        #按部件名称获取源模型名称
        targetPart = targetModel.rsplit('_',2)[-2:]
        #遍历AllSourceModels寻找匹配名称的源模型
        sourceModel = None
        for srcModel in allSourceModels:
            sourcePart = srcModel.rsplit('_',2)[-2:]
            if sourcePart == targetPart:
                sourceModel = srcModel
                break
        if not sourceModel:
            cmds.warning(u"未找到与目标模型{}名称匹配的源模型".format(targetModel))
            failedTransfers.append(targetModel)
            continue

        #print u"{}>>>{}".format(sourceModel,targetModel)
        if transferSingleSkinWeight(sourceModel,targetModel):
            successfulTransfers.append(targetModel)
        else:
            failedTransfers.append(targetModel)
            
    #批量打印处理结果
    if successfulTransfers:
        print u"\n===批量传递完成==="
        print u"成功传递权重的模型（{}个）".format(len(successfulTransfers))
        for model in successfulTransfers:
            print u"√ {}".format(model)
            
    if failedTransfers:
        print u"\n传递权重失败的模型（{}个）".format(len(failedTransfers))
        for model in failedTransfers:
            print u"× {}".format(model)
    if not failedTransfers:
        cmds.warning(u"所有模型权重均传递成功！")

    return successfulTransfers

#读取当前文件路径并导入最新模型
def importLatestModelsFromPath():
    '''读取指定路径下的最新模型文件并导入场景'''
    import os #注释：导入os模块用于文件路径操作
    import glob #注释：导入glob模块用于文件模式匹配
    #获取当前打开文件的路径
    currentFile = cmds.file(q=True, sn=True)
    if not currentFile:
        cmds.warning(u"请先保存当前场景文件以获取路径")
        return False
    #获取文件夹路径
    folderPath = os.path.dirname(currentFile)#获取当前文件所在文件夹路径，
    '''
    例：
    绑定文件路径：S:\Character\PlayerDisplay\F_Mona\F_Mona402\Mesh
    模型文件夹路径：S:\Character\PlayerDisplay\F_Mona\F_Mona402\Model
    -使用os.path.join连接路径片段，".."表示上一级目录,model代表Model文件夹
    -使用os.path.normpath函数
    -怎么用：os.path.normpath("S://Character//PlayerDisplay//F_Mona//F_Mona402//Model")会返回"S:\Character\PlayerDisplay\F_Mona\F_Mona402\Model"
    '''
    #构建模型文件夹路径
    filePath = os.path.join(folderPath, "..", "Model")#假设模型文件夹在当前文件夹的上一级目录下的Model文件夹中
    filePath = os.path.normpath(filePath)#规范化路径，去除多余的分隔符等，
    #检查路径是否存在
    if not os.path.exists(filePath):
        cmds.warning(u"指定路径{}不存在".format(filePath))
        return False
    #查找最新的模型文件
    modelFiles = glob.glob(os.path.join(filePath, "Model_*.ma"))#查找所有.ma文件
    if not modelFiles:
        cmds.warning(u"路径{}下未找到模型文件".format(filePath))
        return False
    if len(modelFiles) >1:
        cmds.warning(u"路径{}下存在多个模型文件，请检查".format(filePath))
        return False
    latestFile = max(modelFiles, key=os.path.getmtime)#获取最新修改时间的文件，原理是使用os.path.getmtime获取文件的修改时间，然后用max函数找出时间最大的文件
    currentFileTime = os.path.getmtime(currentFile)
    if os.path.getmtime(latestFile) <= currentFileTime:
        cmds.warning(u"model文件{}早于当前文件时间，请检查更新".format(latestFile))
        #弹窗是否继续导入
        result = cmds.confirmDialog(
            title=u"确认导入",
            message=u"最新模型文件时间早于当前文件，可能未更新，是否继续导入？",
            button=[u"是", u"否"],
            defaultButton=u"是",
            cancelButton=u"否",
            dismissString=u"否"
        )
        if result == u"否":
            return False
    try:
        cmds.file(latestFile, i=True, type="mayaAscii" if latestFile.endswith(".ma") else "mayaBinary",
                ignoreVersion=True, ra=True, mergeNamespacesOnClash=False,
                namespace="temp", options="v=0;", pr=True
                )
        print(u"已成功导入最新模型文件: {}".format(latestFile))
        return True
    except Exception as e:
        cmds.warning(u"导入模型文件{}时出错: {}".format(latestFile, str(e)))
        return False

# ==================== UI 界面 ====================
def createSkinWeightTransferUI():
    """创建权重传递UI窗口"""
    windowName = "skinWeightTransferWindow"
    
    if cmds.window(windowName, exists=True):
        cmds.deleteUI(windowName)
    
    cmds.window(windowName, title=u"按名称传递权重工具", widthHeight=(320, 300), sizeable=False)
    cmds.columnLayout(adjustableColumn=True, rowSpacing=5)#注释：创建一个可调整列宽的布局，行间距为5像素
    cmds.text(label=u"获取目标模型组与源模型组", align="center",font ="smallPlainLabelFont")
    #获取目标模型组
    cmds.rowLayout(numberOfColumns=3,
                columnWidth3=[80, 180, 60],
                columnAlign3=["right", "left", "center"],
                adjustableColumn=2,
                height=30)
    cmds.text(label=u"目标模型组：",align="right",width=80)
    cmds.textField("targetGroupField", editable=False, width=180)
    cmds.button(label=u"获取",
                command=lambda *args: updateSelectedTargetGroup(),
                width=60,
                height=25)
    cmds.setParent('..')
    #获取源模型组
    cmds.rowLayout(numberOfColumns=3,
                columnWidth3=[80, 180, 60],
                columnAlign3=["right", "left", "center"],
                adjustableColumn=2,
                height=30)
    cmds.text(label=u"源模型组：",align="right",width=80)
    cmds.textField("sourceGroupField", editable=False, width=180,text="LOD_Group_1")
    cmds.button(label=u"获取",
                command=lambda *args: updateSelectedSourceGroup(),
                width=60,
                height=25)
    cmds.setParent('..')
    
    cmds.rowLayout(numberOfColumns=1,
                columnWidth1=320,
                columnAlign1="center",
                height=40)
    cmds.button(label=u"导入最新模型",
                command=lambda *args: importAndUpdateUi(),
                backgroundColor=[0.25, 0.65, 0.25],
                width=320,
                height=30)
    cmds.setParent('..')

    cmds.rowLayout(numberOfColumns=1,
                columnWidth1=320,
                columnAlign1="center",
                height=40)
    cmds.button(label=u"传递权重",
                command=lambda *args: executeTransfer(),
                backgroundColor=[0.25, 0.65, 0.25],
                width=320,
                height=30)
    cmds.setParent('..')
    
    
    cmds.showWindow()

def updateSelectedTargetGroup():
    """更新当前选择的组"""
    selection = cmds.ls(selection=True)
    if not selection:
        cmds.warning(u"请先选择一个组")
        return

    cmds.textField("targetGroupField", edit=True, text=selection[0])

def updateSelectedSourceGroup():
    """更新当前选择的源模型组"""
    selection = cmds.ls(selection=True)
    if not selection:
        cmds.warning(u"请先选择一个组")
        return

    cmds.textField("sourceGroupField", edit=True, text=selection[0])

def importAndUpdateUi():
    existing_nodes = set(cmds.ls(assemblies=True))# 步骤1：记录当前场景状态
    importLatestModelsFromPath()# 步骤2：导入文件
    current_nodes = set(cmds.ls(assemblies=True))
    new_nodes = current_nodes - existing_nodes# 步骤3：获取新增组
    # 过滤出新增的模型组，假设模型组名称以 "LOD_Group_1" 结尾
    targetGroup = []
    for group in new_nodes:
        if cmds.objectType(group) == "lodGroup" and group.endswith("LOD_Group_1"):
            targetGroup = [group]
            break
    if targetGroup:
        cmds.textField("targetGroupField", e=True, text=targetGroup[0])# 步骤4：更新UI
        #print(u"已导入组: {}".format(targetGroup[0]))
    else:
        cmds.warning("未检测到新的模型组")
    return targetGroup

def executeTransfer():
    """执行权重传递"""
    targetGroup = cmds.textField("targetGroupField", query=True, text=True)
    sourceGroup = cmds.textField("sourceGroupField", query=True, text=True)
    if not targetGroup or not sourceGroup:
        cmds.warning(u"请先选择目标模型组和源模型组")
        return
    print u"\n===开始按名称传递权重===\n源模型组:{}\n目标模型组:{}".format(sourceGroup,targetGroup)
    print u"=========================\n"
    transferSkinClusterByName(sourceGroup, targetGroup)


# ==================== 主入口 ====================
def main():
    """主函数"""
    createSkinWeightTransferUI()

if __name__ == "__main__":
    main()
