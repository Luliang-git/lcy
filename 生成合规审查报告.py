#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成招标文件合规审查 Excel 报告"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

issues = [
    (1,'采购需求明确性','服务周期表述严重模糊——"合同签订之日起至项目结束"，无明确截止日期或里程碑节点','供应商须知前附表第1项"服务周期"','《政府采购法实施条例》第十五条：采购需求应当完整、明确；财库〔2014〕214号第十条：磋商文件应明确服务期限','修改为具体时间，如"合同签订之日起至2024年12月31日"或分解为阶段性里程碑节点','高'),
    (2,'采购需求明确性','服务地点表述模糊——"采购人指定地点"缺乏具体范围，另第四章"北疆部分地区"范围不确定','供应商须知前附表第1项"服务地点"；第四章服务标准和要求第2条','《政府采购法实施条例》第十五条','明确列出具体城市/县市名称，或约定按实际演出排期提前通知的具体机制','高'),
    (3,'采购需求完整性','第四章"服务标准和要求"仅6条，内容过于简略。本项目涉及55人演职团队、跨度60天、覆盖17个县市，缺少:①服务质量验收标准 ②安全保障要求 ③应急预案 ④人员资质要求 ⑤设备技术参数 ⑥知识产权归属约定','第四章 服务标准和要求（共6条）','财库〔2014〕214号第十条：磋商文件应包含"采购需求"；《政府采购法实施条例》第十五条','大幅补充：验收标准、安全责任、应急预案、演职人员资质要求、设备清单与技术参数、知识产权归属、保密义务等','高'),
    (4,'采购需求匹配','项目名称为"文创服务采购"，但采购内容实为演出活动保障（演职人员行程、车辆租赁、舞台设备租赁等），与服务类目定义明显不匹配','竞争性磋商公告"项目名称"；第四章 服务标准和要求','《政府采购法实施条例》第十五条','修正项目名称为"演出服务保障采购"或"文化活动服务采购"，并相应调整服务类目编码','高'),
    (5,'联系方式','采购代理机构电话格式异常："132012392030991-4661782"，疑似两个号码"13201239203"和"0991-4661782"错误拼接','竞争性磋商公告"联系人"栏','《政府采购法实施条例》第二十条：采购信息应当准确、完整','拆分为两个独立号码，分别标注用途（如手机/座机）','高'),
    (6,'评审办法','商务技术评分中"内容缺陷"扣分项定义包含11种情形，主观性过强，缺乏客观量化标准，每处扣2分可能导致评分差异过大','第五章 评审办法——详细评审标准 备注说明','财库〔2014〕214号第十条；财库〔2019〕38号','将"内容缺陷"扣分项按严重程度分档（轻微/一般/严重），每档对应不同扣分，并对各情形给出客观判断标准','中'),
    (7,'评审办法','价格分权重为10%，处于法规允许的下限（10%-30%），分值过低可能弱化价格竞争','第五章 评审办法——价格分（10分）','财库〔2014〕214号第二十四条','评估是否可将价格分权重上调至15%-20%，以促进更充分的竞争','中'),
    (8,'评审办法','未明确报价轮次规则和"最终报价"确定方式','第五章 评审办法——报价得分计算方法','财库〔2014〕214号第二十三条','明确报价轮次规则：是否允许多轮报价、如何确定最终报价','中'),
    (9,'评审办法','服务方案评审要素与第四章服务标准和要求严重脱节——第四章未定义具体"活动"内容，供应商缺乏评分靶向','第五章 详细评审标准 第1项"服务方案"','财库〔2014〕214号；《政府采购法实施条例》第三十四条','在第四章中补充具体的活动清单、类型、规模等需求描述','中'),
    (10,'制度引用','采购代理服务费参照"计价格[2002]1980号文"执行，该文件已于2016年被发改价格[2015]299号废止','供应商须知前附表第16项','发改价格[2015]299号；财库〔2019〕38号','修改为"参照发改价格[2015]299号精神，由采购人与代理机构协商确定"','中'),
    (11,'操作流程','磋商文件获取方式为"线上获取"，但要求线下提供纸质授权书、身份证复印件和营业执照复印件——线上线下流程冲突','竞争性磋商公告"购买磋商文件时须提供"','财库〔2019〕38号','统一为全线上流程——供应商线上提交电子版资料（加盖电子签章），取消线下纸质材料要求','低'),
    (12,'采购方式','文件多处使用"重新招标"表述，本项目为竞争性磋商，法定术语应为"重新开展采购活动"','供应商须知 第2.2.4条；第4.4条','财库〔2014〕214号第三十四条','统一替换为"重新开展采购活动"或"重新组织竞争性磋商"','低'),
    (13,'合同条款','合同模板关键条款大面积留白：付款方式、履约担保、违约责任比例、争议解决方式均未约定','第五章附件一 采购合同 第6、7、10、13条','财库〔2014〕214号第十条；《民法典》第四百七十条','在合同模板中填入兜底条款或明确可选范围','低'),
    (14,'格式规范性','磋商文件日期标注"二〇二四年六月"，未写明具体日期；公告发布日期为2024年6月28日','封面日期','规范性建议','补充具体日期，如"二〇二四年六月二十八日"','低'),
    (15,'操作流程','响应文件解密要求"未能按时解密视为撤销"，未说明解密失败的技术处理或补救机制','供应商须知 第4.5条','《电子招标投标办法》第三十条、第三十一条','增加补救条款：因平台系统原因导致解密失败的，经确认后可补传','低'),
    (16,'政策合规','中小企业声明函中行业分类标注为"其他未列明行业"，本项目有明确行业归属','第五章 中小企业声明函 行业分类','财库〔2020〕46号','根据《中小企业划型标准规定》确认为"租赁和商务服务业"或"文化、体育和娱乐业"','低'),
    (17,'政策合规','中小企业声明函联合体条款完整嵌入，但本项目明确不接受联合体投标','第五章 中小企业声明函 第(4)、(5)款','财库〔2020〕46号第四条、第九条','保留标准格式即可；或在前附表补充"本项目不接受联合体，联合体相关条款不适用"','低'),
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = '合规审查报告'
for i,w in enumerate([6,16,60,36,56,48,10],1):
    ws.column_dimensions[get_column_letter(i)].width = w

hfont = Font(name='微软雅黑',size=11,bold=True,color='FFFFFF')
hfill = PatternFill(start_color='1F4E79',end_color='1F4E79',fill_type='solid')
bfont = Font(name='微软雅黑',size=10)
wrap = Alignment(wrap_text=True,vertical='top')
cwrap = Alignment(wrap_text=True,vertical='top',horizontal='center')
border = Border(left=Side(style='thin',color='B0B0B0'),right=Side(style='thin',color='B0B0B0'),top=Side(style='thin',color='B0B0B0'),bottom=Side(style='thin',color='B0B0B0'))
rf = PatternFill(start_color='FFC7CE',end_color='FFC7CE',fill_type='solid')
yf = PatternFill(start_color='FFEB9C',end_color='FFEB9C',fill_type='solid')
gf = PatternFill(start_color='C6EFCE',end_color='C6EFCE',fill_type='solid')

for c,h in enumerate(['序号','问题类别','问题描述','原文定位','法规/标准依据','修改建议','风险等级'],1):
    cell=ws.cell(row=1,column=c,value=h);cell.font=hfont;cell.fill=hfill;cell.alignment=cwrap;cell.border=border
ws.row_dimensions[1].height=28

for idx,(iid,cat,iss,loc,basis,sugg,risk) in enumerate(issues):
    row=idx+2
    for c,v in enumerate([iid,cat,iss,loc,basis,sugg,risk],1):
        cell=ws.cell(row=row,column=c,value=v);cell.font=bfont;cell.alignment=cwrap if c in(1,7) else wrap;cell.border=border
    rc=ws.cell(row=row,column=7)
    if risk=='高':rc.fill=rf;rc.font=Font(name='微软雅黑',size=10,bold=True,color='9C0006')
    elif risk=='中':rc.fill=yf;rc.font=Font(name='微软雅黑',size=10,bold=True,color='9C6500')
    else:rc.fill=gf;rc.font=Font(name='微软雅黑',size=10,bold=True,color='006100')
    ws.row_dimensions[row].height=72 if risk=='高' else 56

sr=len(issues)+3
ws.merge_cells(start_row=sr,start_column=1,end_row=sr,end_column=7)
sc=ws.cell(row=sr,column=1)
h=sum(1 for _,_,_,_,_,_,r in issues if r=='高')
m=sum(1 for _,_,_,_,_,_,r in issues if r=='中')
l=sum(1 for _,_,_,_,_,_,r in issues if r=='低')
sc.value=f'统计汇总：共发现 {len(issues)} 个问题 —— 高风险 {h} 个 | 中风险 {m} 个 | 低风险 {l} 个'
sc.font=Font(name='微软雅黑',size=11,bold=True,color='1F4E79');sc.alignment=Alignment(vertical='center');sc.border=border
ws.row_dimensions[sr].height=32
ws.freeze_panes='A2'
ws.auto_filter.ref=f'A1:G{len(issues)+1}'
wb.save('招标文件合规审查报告.xlsx')
print('OK')
