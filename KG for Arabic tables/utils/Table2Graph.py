
import networkx as nx
from pyvis.network import Network

DEFAULT_COLORS = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
    "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"
]

def build_semantic_graph_from_table_gpt(sample,relations):
    """
    Build a semantic knowledge graph from a table using inferred column relationships.
    Adds row_id to each node so the graph can be reversed into the original table.
    """
    table = sample["table_text"]
    headers = table[0]
    data_rows = table[1:]

    if len(headers) < 2 or len(data_rows) == 0:
        raise ValueError("Table must have at least 2 columns and 1 data row.")

    # Use first row to infer column-to-column relationship labels
    print("headers :", headers)
    print("data_rows[0] :", data_rows[0])
    # relations = infer_column_relationships_from_row(headers, data_rows[0])
    print("relations 00:", relations)

    G = nx.DiGraph()
    col_colors = {col: DEFAULT_COLORS[i % len(DEFAULT_COLORS)] for i, col in enumerate(headers)}

    for row_idx, row in enumerate(data_rows):
        row_id = f"row_{row_idx}"
        main_entity = row[0]
        G.add_node(main_entity, label=main_entity, type=headers[0], color=col_colors[headers[0]], row_id=row_id)

        for i, col in enumerate(headers):
            cell = row[i]
            G.add_node(cell, label=cell, type=col, color=col_colors[col], row_id=row_id)
            if col != headers[0]:
                rel = relations.get(col, "مرتبط بـ")
                G.add_edge(main_entity, cell, type=rel)
            else:
                rel = relations.get(col, "نوعه")
                G.add_edge(main_entity, cell, type=rel)

    print("- G_full  :", len(G.nodes), "nodes,", len(G.edges), "edges")
    return G





def sanitize(text):
    return str(text).strip()


def show_graph_interactive(G,name, notebook=False):
    """
    Display an interactive graph using pyvis, with:
    - Colored nodes
    - Edge labels (relationship types)
    """
    net = Network(notebook=notebook, directed=True)
    net.force_atlas_2based()

    for node, data in G.nodes(data=True):
        net.add_node(
            node,
            label=data.get("label", node),
            color=data.get("color", "gray"),
            title=f"{data.get('type', '')}: {data.get('label', node)}"
        )

    for source, target, data in G.edges(data=True):
        net.add_edge(
            source,
            target,
            label=data.get("type", ""),
            title=data.get("type", ""),
            arrows="to"
        )

    net.show(f"{name}.html")

