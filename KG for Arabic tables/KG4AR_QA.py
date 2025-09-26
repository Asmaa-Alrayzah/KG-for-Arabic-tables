
from utils.extract_relationship import *
from utils.Table2Graph import *
from utils.question_parser import *
from utils.sub_graph_extractor import *
from utils.Graph2Table import *
from tqdm import tqdm



path = 'datasets/data_01.jsonl'
output_file = f"outputs/result_data_01.jsonl"

show_html_graph=True
correct = 0
t_samples = 0
empty_error_ids = []

with open(path, encoding='utf-8') as f1, open(output_file, "w", encoding="utf-8") as outfile:


    for i, l in tqdm(enumerate(f1)):
        print('sample number -- ', i, "  : ", l)

        dic = json.loads(l) # convert json to dic
        ids = dic['ids']
        title = dic['title']
        original_table = dic['table_text']
        headers = dic['table_text'][0]
        table = dic['table_text'][1:]
        data_rows = table[1:]
        question = dic["statement"]
        answer = dic['answer']
        answer = ','.join(answer)
        answer = answer.lower()


        print("headers -------- : ", headers)
        print("data_rows[0] -------  : ", data_rows[0])
        print("--------------------------- \n", table, "\n----------------------------------------")

        relations = infer_column_relationships_from_row(headers, data_rows[0])
        print('relations cell colummns:', relations)

        # ========================== build graph from table using extracted relationship ========================="

        G = build_semantic_graph_from_table_gpt(dic, relations)
        print('G ------ :', G)

        # ============================= parsing questions using llm to extract relevant entities columns , operation ==========================#

        parsed_query = parse_question_with_llm(dic, relations)
        print('parsed_query :', parsed_query)

        ### ======================================== sub graph extraction =============================================#


        subgraph_entities, subgraph_columns, subgraph_operation = extract_subgraph_llm(G, parsed_query, relations, n=3)
        # Build combined graph = subgraph_entitie + subgraph_columns + subgraph_operation
        combined_graph = merge_graphs(subgraph_entities, subgraph_columns, subgraph_operation)

        # show_graph_interactive(G_sub)
        if show_html_graph:
            if subgraph_entities:
                show_graph_interactive(subgraph_entities, "subgraph_entities.html",
                                       notebook=True)  # or use subgraph_to_prompt() for LLM answering
            else:
                print("No matching subgraph_entities found.")

            if subgraph_columns:
                show_graph_interactive(subgraph_columns, "subgraph_columns.html",
                                       notebook=True)  # or use subgraph_to_prompt() for LLM answering
            else:
                print("No matching subgraph_columns found.")

            if subgraph_operation:
                show_graph_interactive(subgraph_operation, "subgraph_operation.html",
                                       notebook=True)  # or use subgraph_to_prompt() for LLM answering
            else:
                print("No matching subgraph_entities found.")

            if combined_graph:
                show_graph_interactive(combined_graph, "combined_graph.html",
                                       notebook=True)  # or use subgraph_to_prompt() for LLM answering
            else:
                print("No matching combined_graph found.")
        else:
            print("No graphs in HTML was created")


        # convert the combined graph to subtable
        sub_table = graph_to_table_from_semantic_graph(combined_graph, headers)

        filled_table = fill_missing_table_values_generic(sub_table, original_table)


        # print("--------------------------- \n",filled_table,"\n----------------------------------------")
        prompt = prompt_sub_table(question, filled_table)
        prompt
        response = query_llm(prompt)
        print("response === ", response)
        print('response : ', response)
        output_ans = re.findall(r"##(.*?)##", response)[0]

        print(" ---- the prediction is : ", output_ans, "Gold :", answer)

        print('\n final_output: ', output_ans.lower(), 'Gold: ', answer)

        prediction = {'key': ids, 'question': question, 'response': response, 'prediction': output_ans,
                      'answer': answer}
        outfile.write(json.dumps(prediction, ensure_ascii=False) + "\n")
        # json.dump(prediction, outfile, indent=4, ensure_ascii=False)

        ## This is not official evaluation. .....
        if output_ans.strip() == answer or output_ans.strip().find(answer) != -1 \
                or answer.strip().find(output_ans.strip()) != -1:
            correct += 1
            print("correct: ", correct)

        t_samples += 1

        print('Correcet: ', correct, 'total: ', t_samples, "Accuracy: ", correct / (t_samples + 0.0001))
