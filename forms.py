#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generates the five request templates as .docx (RTL Arabic)."""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "assets", "forms")
os.makedirs(OUT, exist_ok=True)

FONT = "Arial"
NAVY = RGBColor(0x09, 0x12, 0x20)
GREY = RGBColor(0x55, 0x5F, 0x6D)

DISCLAIMER = "هذا نموذج للاستعمال الشخصي، يمكن تعديله حسب حالة كل شخص. وهو ليس استشارة قانونية."
DATE_LINE = "تاريخ الإعداد: 22 دجنبر 2026"


def _rtl_para(p):
    pPr = p._p.get_or_add_pPr()
    bidi = OxmlElement("w:bidi")
    pPr.append(bidi)


def _rtl_run(run, size=11.5, bold=False, italic=False, color=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rtl = OxmlElement("w:rtl")
    rPr.append(rtl)
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)
    szCs = OxmlElement("w:szCs")
    szCs.set(qn("w:val"), str(int(size * 2)))
    rPr.append(szCs)


def para(doc, text="", size=11.5, bold=False, italic=False, color=None,
         space_before=0, space_after=4, line=1.5, align=WD_ALIGN_PARAGRAPH.RIGHT,
         rule=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    _rtl_para(p)
    if text:
        _rtl_run(p.add_run(text), size=size, bold=bold, italic=italic, color=color)
    if rule:
        pPr = p._p.get_or_add_pPr()
        pbdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "4")
        bottom.set(qn("w:color"), "C9A227")
        pbdr.append(bottom)
        pPr.append(pbdr)
    return p


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(11.5)
    rPr = st.element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)
    szCs = OxmlElement("w:szCs")
    szCs.set(qn("w:val"), "23")
    rPr.append(szCs)
    bidi = OxmlElement("w:bidi")
    rPr.append(bidi)
    for s in doc.sections:
        s.page_width = Cm(21.0)
        s.page_height = Cm(29.7)
        s.top_margin = Cm(2.0)
        s.bottom_margin = Cm(2.0)
        s.left_margin = Cm(2.2)
        s.right_margin = Cm(2.2)
        # RTL section
        sPr = s._sectPr
        sect_bidi = OxmlElement("w:bidi")
        sPr.append(sect_bidi)
    return doc


def header_block(doc, title, subtitle=None):
    para(doc, DISCLAIMER, size=9, italic=True, color=GREY, space_after=1, line=1.3)
    para(doc, DATE_LINE, size=9, italic=True, color=GREY, space_after=10, line=1.3, rule=True)
    para(doc, title, size=17, bold=True, color=NAVY, space_before=6, space_after=2, line=1.4)
    if subtitle:
        para(doc, subtitle, size=10.5, color=GREY, space_after=12, line=1.4)


def sender_block(doc, extra_bank=False):
    para(doc, "من: [الاسم الكامل]", space_after=2)
    para(doc, "العنوان: [العنوان الكامل]", space_after=2)
    para(doc, "الهاتف: [رقم الهاتف]", space_after=2)
    para(doc, "البريد الإلكتروني: [البريد الإلكتروني]", space_after=2)
    para(doc, "بطاقة التعريف الوطنية رقم: [رقم البطاقة الوطنية]", space_after=12)


def signature_block(doc, attachments):
    para(doc, "المرفقات: " + attachments, space_before=10, space_after=4)
    para(doc, "حرر بـ[المدينة]، بتاريخ [التاريخ]", space_before=14, space_after=2)
    para(doc, "التوقيع: [التوقيع]", space_after=2)


# ------------------------------------------------------------------ forms
def form_talab():
    doc = new_doc()
    header_block(doc, "طلب", "نموذج طلب موجه إلى إدارة")
    para(doc, "إلى: السيد(ة) [اسم الإدارة أو المسؤول]", space_after=2)
    para(doc, "[عنوان الإدارة]", space_after=12)
    sender_block(doc)
    para(doc, "الموضوع: طلب [موضوع الطلب]", bold=True, space_after=12)
    para(doc, "السلام عليكم،", space_after=6)
    para(doc, "أتقدم إلى سيادتكم بطلب [وصف الطلب في سطر أو سطرين].", space_after=6)
    para(doc, "[اذكر الأسباب والسياق الذي يبرر الطلب].", space_after=6)
    para(doc, "وذلك من أجل [الغرض من الطلب].", space_after=6)
    para(doc, "وتفضلوا بقبول فائق عبارات التقدير والاحترام.", space_after=6)
    signature_block(doc, "[لائحة الوثائق المرفقة]")
    return doc, "talab"


def form_tazallum():
    doc = new_doc()
    header_block(doc, "تظلم إداري", "نموذج تظلم على قرار أو وضع إداري")
    para(doc, "إلى: السيد(ة) [المسؤول عن استقبال التظلمات]", space_after=2)
    para(doc, "[اسم الإدارة]", space_after=2)
    para(doc, "[عنوان الإدارة]", space_after=12)
    sender_block(doc)
    para(doc, "الموضوع: تظلم بخصوص [موضوع التظلم]", bold=True, space_after=12)
    para(doc, "السلام عليكم،", space_after=6)
    para(doc, "أتقدم إلى سيادتكم بهذا التظلم بخصوص [وصف القرار أو الوضع].", space_after=6)
    para(doc, "الوقائع: [ما وقع، وأين ومتى].", space_after=6)
    para(doc, "السبب: [لماذا تعتبرون هذا القرار أو الوضع غير مناسب لحالتكم].", space_after=6)
    para(doc, "الطلب: [ما تطلبون إعادة النظر فيه أو تصحيحه].", space_after=6)
    signature_block(doc, "[نسخة من الوثائق التي تدعم التظلم]")
    return doc, "tazallum-idari"


def form_watiqa():
    doc = new_doc()
    header_block(doc, "طلب الحصول على وثيقة", "نموذج طلب وثيقة من إدارة")
    para(doc, "إلى: السيد(ة) [اسم الإدارة أو المسؤول]", space_after=2)
    para(doc, "[عنوان الإدارة]", space_after=12)
    sender_block(doc)
    para(doc, "الموضوع: طلب الحصول على [اسم الوثيقة]", bold=True, space_after=12)
    para(doc, "السلام عليكم،", space_after=6)
    para(doc, "أتقدم إلى سيادتكم بطلب الحصول على [اسم الوثيقة]، المتعلقة بـ[الشخص المعني أو الموضوع]، وذلك لاستعمالها في [الغرض من الطلب].", space_after=8)
    para(doc, "المعلومات المتعلقة بالوثيقة:", bold=True, space_after=4)
    para(doc, "الاسم الكامل: [الاسم الكامل]", space_after=2)
    para(doc, "تاريخ ومكان الازدياد: [تاريخ ومكان الازدياد]", space_after=2)
    para(doc, "بطاقة التعريف الوطنية رقم: [رقم البطاقة الوطنية]", space_after=2)
    para(doc, "[معلومات أخرى مطلوبة]", space_after=8)
    para(doc, "طريقة التسليم: [بالحضور إلى مكتبكم / بالبريد إلى العنوان التالي].", space_after=6)
    signature_block(doc, "[نسخة من البطاقة الوطنية، والوثائق الأخرى]")
    return doc, "talab-watiqa"


def form_tasrih():
    doc = new_doc()
    header_block(doc, "تصريح شرفي", "نموذج تصريح بالشرف على معلومة")
    para(doc, "أنا الموقع(ة) أسفله، [الاسم الكامل]، الحامل(ة) لبطاقة التعريف الوطنية رقم [رقم البطاقة الوطنية]، الساكن(ة) في [العنوان الكامل]،", space_before=6, space_after=10)
    para(doc, "أصرح بشرفي أن: [مضمون التصريح].", bold=True, space_after=6)
    para(doc, "[تفاصيل إضافية، إن وجدت].", space_after=6)
    para(doc, "وقد تم تسليم هذا التصريح بناء على طلب [الجهة التي طلبته]، للاستعمال في [الغرض من التصريح].", space_after=6)
    para(doc, "حرر بـ[المدينة]، بتاريخ [التاريخ]", space_before=16, space_after=2)
    para(doc, "التوقيع: [التوقيع]", space_after=2)
    return doc, "tasrih-sharafi"


def form_istirjaa():
    doc = new_doc()
    header_block(doc, "طلب استرجاع مبلغ", "نموذج طلب استرجاع مبلغ مؤدى")
    para(doc, "إلى: [اسم الإدارة أو المؤسسة]", space_after=2)
    para(doc, "[عنوان الإدارة]", space_after=12)
    sender_block(doc)
    para(doc, "الموضوع: طلب استرجاع مبلغ [المبلغ] درهم", bold=True, space_after=12)
    para(doc, "السلام عليكم،", space_after=6)
    para(doc, "أتقدم إلى سيادتكم بطلب استرجاع مبلغ [المبلغ] درهم، الذي أديته بتاريخ [تاريخ الأداء] بخصوص [سبب الأداء]، حسب وصل رقم [رقم الوصل].", space_after=6)
    para(doc, "سبب الطلب: [لماذا تطلبون استرجاع المبلغ].", space_after=6)
    para(doc, "طريقة الاسترجاع: [تحويل بنكي إلى الحساب التالي / شيك / ...].", space_after=6)
    signature_block(doc, "[نسخة من وصل الأداء، نسخة من البطاقة الوطنية]")
    return doc, "istirjaa-mablagh"


def main():
    for fn in (form_talab, form_tazallum, form_watiqa, form_tasrih, form_istirjaa):
        doc, name = fn()
        path = os.path.join(OUT, name + ".docx")
        doc.save(path)
        print("wrote", path)


if __name__ == "__main__":
    main()
