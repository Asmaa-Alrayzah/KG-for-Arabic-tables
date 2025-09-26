from collections import defaultdict
import networkx as nx

def graph_to_table_from_semantic_graph(G: nx.DiGraph, headers: list):
    """
    Converts a semantic graph back into a table based on stored row_id in each node.

    Args:
        G (nx.DiGraph): Semantic graph built from table rows.
        headers (list): List of column headers.

    Returns:
        list of lists: Reconstructed table (first row is headers).
    """
    table_data = defaultdict(lambda: {h: "" for h in headers})

    for node, attrs in G.nodes(data=True):
        row_id = attrs.get("row_id")
        col_type = attrs.get("type")
        label = attrs.get("label", str(node))
        if row_id and col_type in headers:
            table_data[row_id][col_type] = label

    # Sort rows by numerical order of row_id
    def sort_key(row_id):
        try:
            return int(row_id.split("_")[1])
        except:
            return float("inf")

    sorted_row_ids = sorted(table_data.keys(), key=sort_key)

    table = [headers]
    for row_id in sorted_row_ids:
        row = [table_data[row_id].get(h, "") for h in headers]
        table.append(row)

    return table
from difflib import SequenceMatcher

def rows_are_similar(partial_row, ref_row, threshold=0.8):
    """
    Compares two rows and returns True if they are similar based on filled cells.
    Uses fuzzy matching only on filled (non-empty) cells.
    """
    match_count = 0
    total = 0

    for p_cell, r_cell in zip(partial_row, ref_row):
        if p_cell.strip() == "":
            continue
        total += 1
        if p_cell.strip() == r_cell.strip():
            match_count += 1
        else:
            # Fuzzy match (in case of minor variations)
            ratio = SequenceMatcher(None, p_cell.strip(), r_cell.strip()).ratio()
            if ratio >= threshold:
                match_count += 1

    if total == 0:
        return False
    return match_count / total >= threshold

def fill_missing_table_values_generic(partial_table, reference_table):
    """
    Fills missing cells in a partial table by matching each row to the closest row in a reference table.
    Matches are based on overlap and fuzzy similarity of existing (non-empty) cells.

    Args:
        partial_table (list of lists): Table with missing values.
        reference_table (list of lists): Fully filled reference table.

    Returns:
        list of lists: Table with values filled from the reference.
    """
    if not partial_table or not reference_table:
        return partial_table

    headers = partial_table[0]
    ref_headers = reference_table[0]

    if headers != ref_headers:
        raise ValueError("Headers of both tables must match exactly")

    filled_table = [headers]

    for p_row in partial_table[1:]:
        # Find best matching row from reference
        best_match = None
        for r_row in reference_table[1:]:
            if rows_are_similar(p_row, r_row):
                best_match = r_row
                break

        # Fill using best match if found
        new_row = []
        for i, cell in enumerate(p_row):
            if cell.strip():
                new_row.append(cell)
            elif best_match:
                new_row.append(best_match[i])
            else:
                new_row.append("")
        filled_table.append(new_row)

    return filled_table



def prompt_sub_table(question: str, sub_table: list):
    return f"""أنت AGENT_SYN، خبير في تحليل وتوليف الجداول ثنائية الأبعاد، ومسؤول عن تحليل المعلومات الموجودة في جدول فرعي (sub_table) والإجابة عن الأسئلة بناءً عليها.
سوف يتم تزويدك بجدول فرعي يحتوي على الصفوف والأعمدة ذات الصلة بالسؤال المطروح.

📌 التعليمات:
1. حلل السؤال:
   - السؤال: {question}
2. حلل رؤوس الأعمدة (Headers):
   - الرؤوس: {sub_table[0]}
3. حلل الجدول الفرعي صفًا بصف، واستخرج المعلومات المتعلقة بالسؤال:
   - الجدول الفرعي: {sub_table[1:]}
4. فكّر خطوة بخطوة، وخذ وقتك، وقيّم منطقك بدقة حتى تصل إلى إجابة مؤكدة.
5. إذا كانت الإجابة موجودة في إحدى الخلايا، فحاول استخدام نفس التسمية أو الصياغة كما هي في الجدول تمامًا.
6. التنسيق:
   - أخرج الإجابة بدون أي معلومات إضافية بين علامتي ## مثل: ##الإجابة##
"""
