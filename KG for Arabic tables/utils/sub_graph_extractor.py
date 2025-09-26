## sub graph extraction

from collections import deque
import networkx as nx


def extract_subgraph_llm(G, parsed_query, col_relations, n=0):
    """
    Extracts three separate subgraphs based on LLM-parsed query:
    - subgraph_entities: nodes/edges related to mentioned entities
    - subgraph_columns: nodes/edges related to parsed columns
    - subgraph_operation: nodes/edges related to parsed operation
    """

    parsed_entities = [e.strip().lower() for e in parsed_query.get("entities", [])]
    parsed_columns = [c.strip().lower() for c in parsed_query.get("columns", [])]
    parsed_operation = parsed_query.get("operation", "").strip().lower()

    graph_nodes_lc = {node.lower(): node for node in G.nodes}
    graph_edge_types = {data['type'].strip().lower() for _, _, data in G.edges(data=True) if 'type' in data}
    normalized_col_relation_map = {k.strip().lower(): (v.strip().lower() if isinstance(v, str) else "") for k, v in
                                   col_relations.items()}

    entities = [graph_nodes_lc[e] for e in parsed_entities if e in graph_nodes_lc]
    valid_relations = set(
        [normalized_col_relation_map.get(col, '') for col in parsed_columns if normalized_col_relation_map.get(col, '')]
    )
    operation = parsed_operation if parsed_operation in graph_edge_types else ""

    print("\n📌 Parsed and validated components in graph:")
    print("Entities  :", entities if entities else "❌")
    print("Columns   :", parsed_columns if parsed_columns else "❌")
    print("Operation :", operation if operation else "❌")
    print("Graph edge types:", graph_edge_types)
    print("Valid relations from columns:", valid_relations)

    def build_subgraph(match_func):
        matched_triples = []
        root_nodes = set()
        for u, v, data in G.edges(data=True):
            edge_type = data.get("type", "").strip().lower()
            u_lc, v_lc = u.lower(), v.lower()
            if match_func(u, v, u_lc, v_lc, edge_type):
                matched_triples.append((u, v, edge_type))
                root_nodes.update([u, v])

        subgraph = nx.DiGraph()
        for u, v, rel in matched_triples:
            subgraph.add_node(u, **G.nodes[u])
            subgraph.add_node(v, **G.nodes[v])
            subgraph.add_edge(u, v, type=rel)

        queue = deque([(node, 0) for node in root_nodes])
        visited = set(root_nodes)

        while queue:
            current_node, depth = queue.popleft()
            if depth >= n:
                continue
            neighbors = set(G.successors(current_node)).union(G.predecessors(current_node))
            for neighbor in neighbors:
                if neighbor not in visited:
                    edge_data = (
                            G.get_edge_data(current_node, neighbor)
                            or G.get_edge_data(neighbor, current_node)
                    )
                    if edge_data:
                        subgraph.add_node(neighbor, **G.nodes[neighbor])
                        if G.has_edge(current_node, neighbor):
                            subgraph.add_edge(current_node, neighbor, **edge_data)
                        else:
                            subgraph.add_edge(neighbor, current_node, **edge_data)
                        visited.add(neighbor)
                        queue.append((neighbor, depth + 1))

        return subgraph

    subgraph_entities = build_subgraph(lambda u, v, u_lc, v_lc, edge_type:
                                       any(e in [u_lc, v_lc] for e in parsed_entities))

    subgraph_columns = build_subgraph(lambda u, v, u_lc, v_lc, edge_type:
                                      edge_type in valid_relations and any(
                                          col in G.nodes[u].get("type", "").lower() or col in G.nodes[v].get("type",
                                                                                                             "").lower()
                                          for col in parsed_columns))

    subgraph_operation = build_subgraph(lambda u, v, u_lc, v_lc, edge_type:
                                        edge_type == operation)

    print("✅ Subgraphs created:")
    print("- Entities   :", len(subgraph_entities.nodes), "nodes,", len(subgraph_entities.edges), "edges")
    print("- Columns    :", len(subgraph_columns.nodes), "nodes,", len(subgraph_columns.edges), "edges")
    print("- Operation  :", len(subgraph_operation.nodes), "nodes,", len(subgraph_operation.edges), "edges")

    return subgraph_entities, subgraph_columns, subgraph_operation


def merge_graphs(*graphs):
    """
    Merge multiple NetworkX DiGraphs into one combined graph.

    Args:
        *graphs: Any number of nx.DiGraph instances.

    Returns:
        nx.DiGraph: Combined graph.
    """
    combined = nx.DiGraph()
    for G in graphs:
        combined.add_nodes_from(G.nodes(data=True))
        combined.add_edges_from(G.edges(data=True))
    print("- combined   :", len(combined.nodes), "nodes,", len(combined.edges), "edges")
    return combined










#
# def extract_subgraph_llm(G, parsed_query, col_relations, n=0):
#     """
#     Extracts a subgraph from G based on parsed LLM output (entities, columns, operation),
#     using flexible matching between entities, operations, and column-derived edge types.
#     """
#
#     # Normalize parsed query
#     parsed_entities = [e.strip().lower() for e in parsed_query.get("entities", [])]
#     parsed_columns = [c.strip().lower() for c in parsed_query.get("columns", [])]
#     parsed_operation = parsed_query.get("operation", "").strip().lower()
#
#     # Normalize graph
#     graph_nodes_lc = {node.lower(): node for node in G.nodes}
#     graph_edge_types = {data['type'].strip().lower() for _, _, data in G.edges(data=True) if 'type' in data}
#     # normalized_col_relation_map = {k.strip().lower(): v.strip().lower() for k, v in col_relations.items()}
#     normalized_col_relation_map = {}
#     for k, v in col_relations.items():
#         key = k.strip().lower()
#         if isinstance(v, str):
#             normalized_col_relation_map[key] = v.strip().lower()
#         else:
#             print(f"⚠️ تحذير: لم يتم العثور على علاقة للعمود: '{k}' ➤ سيتم استخدام 'مرتبط بـ'")
#             normalized_col_relation_map[key] = "مرتبط بـ"
#
#     # Extract usable components
#     entities = [graph_nodes_lc[e] for e in parsed_entities if e in graph_nodes_lc]
#     valid_relations = set(
#         [normalized_col_relation_map.get(col, '') for col in parsed_columns if normalized_col_relation_map.get(col, '')]
#     )
#     operation = parsed_operation if parsed_operation in graph_edge_types else ""
#
#     print("\n📌 Parsed and validated components in graph:")
#     print("Entities  :", entities if entities else "❌")
#     print("Columns   :", parsed_columns if parsed_columns else "❌")
#     print("Operation :", operation if operation else "❌")
#     print("Graph edge types:", graph_edge_types)
#     print("Valid relations from columns:", valid_relations)
#
#     # Match triples
#     matched_triples = []
#     answers = set()
#     root_nodes = set()
#
#     for u, v, data in G.edges(data=True):
#         edge_type = data.get("type", "").strip().lower()
#         u_norm, v_norm = u.lower(), v.lower()
#
#         # Flexible matching logic
#         matched = False
#
#         # Priority 1: entities + operation
#         if entities and operation and (u in entities or v in entities) and edge_type == operation:
#             matched = True
#
#         # Priority 2: entities + column relation
#         elif entities and edge_type in valid_relations and (u in entities or v in entities):
#             matched = True
#
#         # Priority 3: operation only
#         elif operation and edge_type == operation:
#             matched = True
#
#         # Priority 4: column relation only
#         elif edge_type in valid_relations:
#             matched = True
#
#         # Priority 5: entities only
#         elif entities and (u in entities or v in entities):
#             matched = True
#
#         if matched:
#             matched_triples.append((u, v, edge_type))
#             root_nodes.update([u, v])
#             answers.add(v)
#
#     # Build subgraph
#     subgraph = nx.DiGraph()
#     for u, v, rel in matched_triples:
#         subgraph.add_node(u, **G.nodes[u])
#         subgraph.add_node(v, **G.nodes[v])
#         subgraph.add_edge(u, v, type=rel)
#
#     # Expand with n-hop neighbors
#     queue = deque([(node, 0) for node in root_nodes])
#     visited = set(root_nodes)
#
#     while queue:
#         current_node, depth = queue.popleft()
#         if depth >= n:
#             continue
#         neighbors = set(G.successors(current_node)).union(G.predecessors(current_node))
#         for neighbor in neighbors:
#             if neighbor not in visited:
#                 edge_data = (
#                     G.get_edge_data(current_node, neighbor)
#                     or G.get_edge_data(neighbor, current_node)
#                 )
#                 if edge_data:
#                     subgraph.add_node(neighbor, **G.nodes[neighbor])
#                     if G.has_edge(current_node, neighbor):
#                         subgraph.add_edge(current_node, neighbor, **edge_data)
#                     else:
#                         subgraph.add_edge(neighbor, current_node, **edge_data)
#                     visited.add(neighbor)
#                     queue.append((neighbor, depth + 1))
#
#     print(f"\n✅ Final subgraph has {len(subgraph.nodes)} nodes and {len(subgraph.edges)} edges\n")
#     return subgraph, list(answers)
#
