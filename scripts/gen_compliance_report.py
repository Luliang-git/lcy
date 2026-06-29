#!/usr/bin/env python3
"""生成「乌鲁木齐市秦剧团文创服务采购」磋商文件合规审查 Excel 报告"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import CellIsRule
import datetime

# ── 数据 ──────────────────────────────────────────────
issues = [
    # fmt: off
    # (序号, 风险等级, 问题类别, 问题描述, 文件位置, 法规依据, 风险影响, 整改建议)
    (1, "高风险", "文件获取收费",
     "磋商文件售价 200 元/份。本项目采用电子交易方式（小额招采专区平台），电子采购文件应当免费提供。",
     "竞争性磋商公告·三、获取采购文件；供应商须知前附表第6项",
     "《关于促进政府采购公平竞争优化营商环境的通知》（财库〔2019〕38号）第三条：实现电子化采购的，采购人、采购代理机构应当向供应商免费提供电子采购文件。",
     "违规收费可能导致供应商投诉、项目被责令整改或废标。",
     "取消电子采购文件收费，已收取的应退还供应商。"),

    (2, "高风险", "文件获取设置不合理前置条件",
     "获取采购文件须提供：法定代表人授权委托书、被授权人身份证、营业执照（加盖单位公章复印件一套）。电子交易项目不应设置线下纸质材料前置条件。",
     "竞争性磋商公告·三、获取采购文件",
     "《财政部关于促进政府采购公平竞争优化营商环境的通知》（财库〔2019〕38号）第一条：除法律法规规定外，不得按企业所有制形式、组织形式、股权结构、投资者国别等设置供应商资格限制条件。",
     "设置线下纸材料前置条件变相限制供应商参与，可能被认定为以不合理条件对供应商实行差别待遇或歧视待遇，面临投诉及行政处罚。",
     "取消线下纸质材料前置条件，改为供应商在平台注册后直接下载磋商文件。"),

    (3, "高风险", "磋商保证金收取",
     "要求供应商提交磋商保证金 2650 元。新疆已出台取消政府采购投标保证金政策，此要求不符合当地规定。",
     "供应商须知前附表第7项；第一章 3.4条款",
     "《关于进一步规范政府采购有关问题的通知》（新财购〔2021〕19号）：全面取消政府采购项目投标保证金。",
     "违反新疆地方规定收取保证金，可能被财政部门责令改正并通报。",
     "删除磋商保证金要求，或改为提供非现金形式的保函等替代方案，并明确新疆免收保证金政策。"),

    (4, "高风险", "质疑期限起算点存在歧义",
     "前附表第9项载明质疑期为'获取磋商文件或者磋商文件公告期限届满之日起7个工作日'，两个起算点并列存在歧义。",
     "供应商须知前附表第9项·采购答疑",
     "《政府采购质疑和投诉办法》（财政部令第94号）第十条：供应商认为采购文件使自己的权益受到损害的，可以在知道或者应知其权益受到损害之日起7个工作日内，以书面形式向采购人、采购代理机构提出质疑。采购文件质疑期起算点为'采购文件公告期限届满之日'。",
     "两种起算点可能导致供应商对质疑期限理解不一，引发质疑超期争议，增加投诉风险。",
     "删除'获取磋商文件'这一错误起算点，统一为'磋商文件公告期限届满之日起7个工作日内'。"),

    (5, "高风险", "代理服务费标准引用过时文件",
     "采购代理服务费参照'国家计委《招标代理服务费管理暂行办法》的通知（计价格[2002]1980号）'。该文件已被财综〔2016〕91号废止，且收费标准已过时。",
     "供应商须知前附表第17项·采购代理服务费",
     "《财政部关于印发〈政府采购代理机构管理暂行办法〉的通知》（财库〔2018〕2号）第十五条：代理费用可由中标、成交供应商支付，但应在采购文件中明示具体收费标准或金额。",
     "引用已废止文件存在法律效力风险，收费标准不确定性可能导致供应商质疑费用合理性。",
     "删除对计价格[2002]1980号的引用，改为明示具体金额或按中标金额分段计费标准。"),

    (6, "中风险", "合同履约期限表述过于模糊",
     "服务周期为'合同签订之日起至项目结束'，未明确具体终止节点或估算天数。虽第四章注明'预计60天'但前附表未体现。",
     "供应商须知前附表第1项·服务周期；第四章 服务标准和要求",
     "《中华人民共和国政府采购法实施条例》第十五条：采购人应当在采购文件中明确采购需求，包括采购标的需执行的标准、规范等要求。履约期限为核心合同条款，应具体明确。",
     "期限模糊可能导致履约争议，供应商报价难以准确估算成本，也可能影响合同法律效力。",
     "将服务周期明确为'合同签订之日起60日历日内完成'或类似具体表述，前附表与第四章保持一致。"),

    (7, "中风险", "中小企业声明函格式不完全合规",
     "提供的《中小企业声明函（工程、服务）》格式与财库〔2020〕46号附件标准格式存在差异，部分字段和表述不完全一致。",
     "第五章 响应文件格式·8.5 附表一",
     "《政府采购促进中小企业发展管理办法》（财库〔2020〕46号）第十一条：中小企业参加政府采购活动，应当出具本办法规定的《中小企业声明函》，否则不得享受相关中小企业扶持政策。",
     "格式不一致可能导致供应商声明函被认定无效，中小企业在资格审查中被判定不通过。",
     "将中小企业声明函格式替换为财库〔2020〕46号附件标准格式，确保字段完整、表述准确。"),

    (8, "中风险", "评审'内容缺陷'标准主观性过强",
     "详细评审标准列举11种'内容缺陷'情形（如'表述不清晰''凭空编造''逻辑混淆错误'），部分定义主观，评审自由裁量空间过大。",
     "第二章 评审办法·详细评审标准（说明部分）",
     "《政府采购竞争性磋商采购方式管理暂行办法》（财库〔2014〕214号）第二十三条：评审标准中的分值设置应当与评审因素的量化指标相对应。主观性过程标准可能导致评审不公。",
     "评审标准主观性强可能引发供应商对评审结果的质疑和投诉，增加行政复议/诉讼风险。",
     "将'内容缺陷'标准进一步量化和细化，减少主观判断空间，或改为客观可验证的评判标准。"),

    (9, "中风险", "未明示合同违约金比例等关键条款",
     "合同格式中违约金比例、争议解决方式等关键条款均为空白，未提供默认值或谈判范围。",
     "第三章 合同格式·1.6 违约责任；1.7 合同争议的解决",
     "《中华人民共和国民法典》第四百七十条：合同的内容由当事人约定……（包括）违约责任、解决争议的方法。磋商文件应给出明确的合同条件。",
     "关键条款空白使供应商无法评估合同风险，影响报价决策，也降低了磋商文件的完整性。",
     "在合同格式中填写默认违约金比例（如每日0.05%，上限10%）及默认争议解决方式，或给出明确的选择范围。"),

    (10, "中风险", "二轮报价规则存在歧义",
     "'若供应商未进行第二轮报价，视为以第一轮报价为准'与常规竞争性磋商实践不一致，可能影响评审公平性。",
     "第一章 供应商须知·3.2.2条款",
     "《政府采购竞争性磋商采购方式管理暂行办法》（财库〔2014〕214号）第二十一条：磋商小组应当要求所有实质性响应的供应商在规定时间内提交最后报价。未在规定时间内提交的，其响应文件有可能被否决。",
     "规则与其他项目惯例不一致，可能导致供应商误解，未提交最后一轮报价时如何处理的规则应在磋商文件中明确并符合规范。",
     "明确：未在规定时间内提交第二轮报价的，以第一轮报价为准；但应在评审办法中统一表述。或改为：未提交者视为无效响应。"),

    (11, "低风险", "采购文件获取时间跨周末未作说明",
     "获取文件时间'2024年06月28日至2024年07月05日'涵盖周末（6月29-30日），未说明周末是否可获取文件。",
     "竞争性磋商公告·三、获取采购文件",
     "一般规范性要求：采购文件提供期限不得少于5个工作日。若周末不可获取，实际工作日不足可能引起争议。",
     "若周末无法获取文件可能被质疑实际获取时间不足5个工作日，影响采购程序合规性。",
     "补充说明法定节假日除外，并确保工作日不少于5个；或直接开放线上自助下载。"),

    (12, "低风险", "CA证书办理时限提示不足",
     "要求供应商办理CA证书参与电子投标，但未明确提示CA证书办理所需时间及可能的延期风险。",
     "竞争性磋商公告·七、其他补充事宜 第2条",
     "行业最佳实践：电子化采购项目应在公告中充分提示供应商平台注册和CA办理的合理预期时间。",
     "供应商因CA办理超时而无法按时递交响应文件，可能引发争议。",
     "增加提示：'建议供应商至少提前X个工作日完成CA证书申领，以免影响投标'。"),

    (13, "低风险", "采购人联系电话为个人手机号",
     "公告中采购人联系电话为个人手机号（13999192252），缺乏单位办公电话。",
     "竞争性磋商公告·一、项目基本情况 联 系 人 及 电 话",
     "无硬性禁止规定，但建议政府采购公告使用单位办公电话以确保可追溯性和信息公开的规范性。",
     "使用个人手机号可能带来信息沟通可追溯性不足的问题，紧急情况下可能无法联系。",
     "增加采购人单位办公电话，与手机号并列提供。"),

    (14, "低风险", "前附表与正文优先适用条款表述欠严谨",
     "'本表内容如与后文内容不一致处，以本表为准'表述过于绝对。前附表与正文应协同一致，而非简单声明优先。",
     "供应商须知前附表第18项·说明",
     "行业良好实践：前附表是对正文的摘要和补充，两者应当一致。如有不一致应通过澄清或修改统一。",
     "简单声明'以本表为准'可能掩盖实质性的文件内部矛盾，增加后续争议。",
     "改为：'若前附表与后文存在不一致，请以书面形式向采购代理机构提出澄清。本文件各部分之间存在不一致的，以最后发出的修改文件为准。'"),

    (15, "低风险", "第四章服务标准和要求内容简略",
     "服务标准和要求仅列出6条，对文创服务的具体内容、验收标准、服务质量要求等核心内容描述不足。",
     "第四章 服务标准和要求",
     "《政府采购法实施条例》第十五条：采购需求应当完整、明确、合规。",
     "需求描述不充分可能导致供应商对服务范围理解偏差、投标报价差异过大、履约阶段产生争议。",
     "补充文创服务的详细内容清单、各子项服务标准、验收方法和考核指标。"),

    (16, "低风险", "未提供中小企业划型标准说明",
     "仅注明'本项目标的所属行业为其他未列明行业'，未附中小企业划型标准的具体指标。",
     "供应商须知前附表第16项·中小企业政策说明 第7条",
     "《政府采购促进中小企业发展管理办法》（财库〔2020〕46号）第十二条：采购项目涉及中小企业采购的，采购文件应当明确采购标的对应的中小企业划分标准所属行业。",
     "供应商无法准确判断自身是否符合划型标准，可能影响中小企业声明函的填报准确性。",
     "补充'其他未列明行业'的划型标准：从业人员300人以下的为中小微型企业。"),

    (17, "低风险", "成交结果公告期限仅1个工作日偏短",
     "成交结果公告期限为1个工作日，虽合法但偏短，不利于供应商充分行使质疑权。",
     "第一章 供应商须知·7.2.2条款",
     "《政府采购法实施条例》第四十三条：中标、成交结果公告期限为1个工作日。法规下限为1个工作日。",
     "公告期限短，供应商质疑准备时间紧张，可能错失合法质疑时机。",
     "适当延长公告期限至3个工作日，或保持1个工作日但加强公告内容的详尽程度。"),
    # fmt: on
]

# ── 样式 ──────────────────────────────────────────────
HEADER_FONT = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
HEADER_FILL = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
HEADER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)
CELL_ALIGN = Alignment(vertical="top", wrap_text=True)
CENTER_ALIGN = Alignment(horizontal="center", vertical="top", wrap_text=True)

HIGH_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")  # 红
HIGH_FONT = Font(color="9C0006")
MEDIUM_FILL = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")  # 黄
MEDIUM_FONT = Font(color="9C6500")
LOW_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")  # 绿
LOW_FONT = Font(color="006100")

THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin"),
)

TITLE_FONT = Font(name="微软雅黑", size=14, bold=True, color="2F5496")
SUBTITLE_FONT = Font(name="微软雅黑", size=10, color="666666")

COLUMNS = ["序号", "风险等级", "问题类别", "问题描述", "文件位置", "法规依据", "风险影响", "整改建议"]
COL_WIDTHS = [6, 10, 18, 52, 30, 45, 35, 42]  # 近似字符宽度


def apply_cell_style(cell, font=None, fill=None, alignment=None, border=None):
    if font:
        cell.font = font
    if fill:
        cell.fill = fill
    if alignment:
        cell.alignment = alignment
    if border:
        cell.border = border


# ── 创建工作簿 ─────────────────────────────────────────
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "合规审查报告"

# ── 标题行 ─────────────────────────────────────────────
ws.merge_cells("A1:H1")
ws["A1"] = "竞争性磋商文件合规性审查报告"
apply_cell_style(ws["A1"], font=TITLE_FONT, alignment=Alignment(horizontal="center", vertical="center"))
ws.row_dimensions[1].height = 36

ws.merge_cells("A2:H2")
ws["A2"] = f"项目：乌鲁木齐市秦剧团（新疆秦剧团）文创服务采购 | 项目编号：xsj20240628001 | 审查日期：{datetime.date.today().strftime('%Y-%m-%d')}"
apply_cell_style(ws["A2"], font=SUBTITLE_FONT, alignment=Alignment(horizontal="center", vertical="center"))
ws.row_dimensions[2].height = 22

ws.merge_cells("A3:H3")
ws["A3"] = f"共发现 {len(issues)} 项问题（高风险 5 项 / 中风险 5 项 / 低风险 7 项）"
apply_cell_style(ws["A3"], font=Font(name="微软雅黑", size=10, bold=True, color="C00000"), alignment=Alignment(horizontal="center", vertical="center"))
ws.row_dimensions[3].height = 24

# ── 表头 ───────────────────────────────────────────────
header_row = 5
for col_idx, col_name in enumerate(COLUMNS, 1):
    cell = ws.cell(row=header_row, column=col_idx, value=col_name)
    apply_cell_style(cell, font=HEADER_FONT, fill=HEADER_FILL, alignment=HEADER_ALIGN, border=THIN_BORDER)
ws.row_dimensions[header_row].height = 30

# ── 数据行 ─────────────────────────────────────────────
risk_fill_map = {
    "高风险": (HIGH_FILL, HIGH_FONT),
    "中风险": (MEDIUM_FILL, MEDIUM_FONT),
    "低风险": (LOW_FILL, LOW_FONT),
}

for row_idx, issue in enumerate(issues):
    r = header_row + row_idx + 1
    for col_idx, value in enumerate(issue, 1):
        cell = ws.cell(row=r, column=col_idx, value=value)
        if col_idx == 1:  # 序号
            apply_cell_style(cell, alignment=CENTER_ALIGN, border=THIN_BORDER)
        elif col_idx == 2:  # 风险等级
            fill, font = risk_fill_map.get(value, (None, None))
            apply_cell_style(cell, font=font, fill=fill, alignment=CENTER_ALIGN, border=THIN_BORDER)
        else:
            apply_cell_style(cell, alignment=CELL_ALIGN, border=THIN_BORDER)
    ws.row_dimensions[r].height = 72

# ── 列宽 ───────────────────────────────────────────────
for col_idx, width in enumerate(COL_WIDTHS, 1):
    ws.column_dimensions[get_column_letter(col_idx)].width = width

# ── 冻结首行 & 自动筛选 ────────────────────────────────
ws.freeze_panes = f"A{header_row + 1}"
ws.auto_filter.ref = f"A{header_row}:H{header_row + len(issues)}"

# ── 打印设置 ───────────────────────────────────────────
ws.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.tabColor = "2F5496"

# ── 汇总表 ─────────────────────────────────────────────
ws2 = wb.create_sheet(title="问题统计")
ws2.merge_cells("A1:C1")
ws2["A1"] = "问题统计汇总"
apply_cell_style(ws2["A1"], font=TITLE_FONT)

stats = [
    ("高风险", 5, "可能导致废标、投诉、行政处罚等严重后果"),
    ("中风险", 5, "可能导致质疑、评审争议或合同履约纠纷"),
    ("低风险", 7, "影响采购规范性，建议优化完善"),
]
for i, (label, count, desc) in enumerate(stats):
    r = 3 + i
    ws2.cell(row=r, column=1, value=label).font = Font(bold=True, size=11)
    ws2.cell(row=r, column=2, value=count).font = Font(bold=True, size=11)
    ws2.cell(row=r, column=3, value=desc)
    fill, font = risk_fill_map.get(label, (None, None))
    if fill:
        ws2.cell(row=r, column=1).fill = fill
    if font:
        ws2.cell(row=r, column=1).font = font

ws2.column_dimensions["A"].width = 12
ws2.column_dimensions["B"].width = 10
ws2.column_dimensions["C"].width = 50

# ── 保存 ───────────────────────────────────────────────
output_path = "/Users/luliangliang/Desktop/秦剧团文创服务采购_合规审查报告.xlsx"
wb.save(output_path)
print(f"✅ 报告已保存至: {output_path}")
