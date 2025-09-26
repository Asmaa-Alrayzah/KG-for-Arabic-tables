# parse question with llms to extract entities , columns operation
from openai import OpenAI

# import re
# import json
#
# # Initialize the client with your API key
# client = OpenAI(api_key='''...''')  # Replace with your actual API key
#
#
# def parse_question_with_llm(sample,col_relations):
#     statement = sample["statement"]
#     print('statement :',statement)
#     table_headers = sample["table_text"][0]
#     print('table_headers --- ',table_headers)
#     print('col_relations --- ',col_relations)
#
#     col_re=[col_relations[i] for i in table_headers ]
#     print('col_re :',col_re)
#     prompt = f"""
# أنت مساعد ذكي لتحليل الأسئلة الموجهة إلى الجداول.
#
# بناءً على السؤال (البيان) ورؤوس الأعمدة في الجدول، استخرج ما يلي:
# 1. الكيانات المذكورة (مثل أسماء أو قيم موجودة في الجدول)
# 2. الأعمدة الأكثر صلة من الجدول
# 3. نوع العملية المطلوبة، اختر من: {col_re}
#
# أجب فقط باستخدام التنسيق التالي بصيغة JSON:
# {{
#   "entities": [...],
#   "columns": [...],
#   "operation": "..."
# }}
#
# Statement: "{statement}"
#
# Table headers: {table_headers}
# """
#
#     response = client.chat.completions.create(
#         model="gpt-4o",
#         messages=[{"role": "user", "content": prompt}],
#         temperature=0
#     )
#
#
#     content = response.choices[0].message.content.strip()
#     content=re.search(r"\{.*\}", content, re.DOTALL).group()
#     return json.loads(content)
#
# #

import re
import json

# Initialize the client with your API key
client = OpenAI(api_key='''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''')  # Replace with your actual API key
import re
import json
import unicodedata


def normalize_text(text):
    """Normalize Arabic/Unicode text for comparison."""
    text = unicodedata.normalize("NFKC", text)
    text = text.strip()
    text = re.sub(r'[ـ]', '', text)  # Remove tatweel
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s]', '', text)  # Remove punctuation
    text = text.replace("ي", "ى").replace("ة", "ه")  # Optional fuzzy
    return text


def align_headers_with_col_relations(headers, col_relations, default_relation="مرتبط بـ"):
    """Align real headers with normalized relations, using fallback if missing."""
    normalized_rel = {normalize_text(k): v for k, v in col_relations.items()}
    aligned = {}
    for h in headers:
        norm_h = normalize_text(h)
        if norm_h in normalized_rel:
            aligned[h] = normalized_rel[norm_h]
        else:
            print(
                f"⚠️ تحذير: لم يتم العثور على علاقة للعمود: '{h}'، سيتم استخدام العلاقة الافتراضية: '{default_relation}'")
            aligned[h] = default_relation
    return aligned


def parse_question_with_llm(sample, col_relations):
    statement = sample["statement"]
    table_headers = sample["table_text"][0]

    aligned_relations = align_headers_with_col_relations(table_headers, col_relations)

    col_re = [aligned_relations[h] for h in table_headers]

    prompt = f"""
أنت مساعد ذكي لتحليل الأسئلة الموجهة إلى الجداول.

بناءً على السؤال (البيان) ورؤوس الأعمدة في الجدول، استخرج ما يلي:
1. الكيانات المذكورة (مثل أسماء أو قيم موجودة في الجدول)
2. الأعمدة الأكثر صلة من الجدول
3. نوع العملية المطلوبة، اختر من: {col_re}

أجب فقط باستخدام التنسيق التالي بصيغة JSON:
{{
  "entities": [...],
  "columns": [...],
  "operation": "..."
}}

Statement: "{statement}"
Table headers: {table_headers}
"""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    content = response.choices[0].message.content.strip()
    match = re.search(r"\{.*\}", content, re.DOTALL)
    if not match:
        raise ValueError("❌ لم يتم العثور على تنسيق JSON صالح في رد النموذج.")

    return json.loads(match.group())

# parsed = parse_question_with_llm(sample,relations)
# print('parsed :',parsed)
