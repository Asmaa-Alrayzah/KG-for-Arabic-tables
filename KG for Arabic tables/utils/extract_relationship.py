from openai import OpenAI
import json

#[2] extracting relation type between cells and columns

client = OpenAI(api_key='''...''')  # Replace with your actual API key



def query_llm(prompt):
    client = OpenAI(
        api_key='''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''')  # Replace with your actual API key

    response = client.chat.completions.create(
        model="gpt-4o",
        temperature=0,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content.strip()



def infer_column_relationships_from_row(headers, row,):
    """
    Use GPT-4o to infer the relationship from the main entity (first column)
    to all other columns, based on one row.
    Returns: dict of {column_name: relationship}
    """
    main_col = headers
    main_val = row

    context = "\n".join(f"{headers[i]}: {row[i]}" for i in range(len(headers)))


    prompt = (
        f"أنت تساعد في بناء رسم بياني معرفي من صف جدول.\n"
        f"الكيان الرئيسي هو القيمة الموجودة في العمود '{main_col}'، وهي '{main_val}'.\n"
        f"إليك الصف الكامل:\n{context}\n\n"
        f"استنتج العلاقة الدلالية بين الكيان الرئيسي وكل عمود (بما في ذلك العمود الرئيسي).\n"
        f"مهم جدًا: لا تقم بتضمين قيمة '{main_val}' في الإخراج. فقط استخرج العلاقات بين أسماء الأعمدة.\n"
        f"أعد النتيجة بصيغة JSON بهذا الشكل:\n"
        '{"السفينة": "نوعها", "الآسر": "تم أسره بواسطة", "التاريخ": "وقع في", "الموقع": "كان في"}'
        "كل شيء بالغة عربية"
    )
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    reply = response.choices[0].message.content.strip()

    try:
        json_str = reply[reply.find("{"):reply.rfind("}")+1]
        relations = json.loads(json_str)
    except Exception as e:
        print("⚠️ Failed to parse GPT output. Full reply:\n", reply)
        relations = {}

    return relations

