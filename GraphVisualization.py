import pandas as pd 
from Graphs import Graph,Node
import networkx as nx
import matplotlib.pyplot as plt

def highest_similarity():
    pass 

def do_ctr_dfs(networkx_graph, my_graph : Graph, s : str, v : str, ctr : float,sensitivity : float):
    if(3>ctr and my_graph.adj_list[s].genres[v]>sensitivity):
        networkx_graph.add_edge(s,v)
        ctr+=1
        for node in my_graph.adj_list[v].genres:
            do_ctr_dfs(networkx_graph, my_graph, v , node , ctr,sensitivity)

def do_dfs(networkx_graph, my_graph : Graph, s : str, v : str, ctr : float):
    if(my_graph.adj_list[s].genres[v]<allocated):
        print(allocated)
        networkx_graph.add_edge(s,v)
        allocated-=my_graph.adj_list[s].genres[v]
        for node in my_graph.adj_list[s].genres:
            do_dfs(networkx_graph, my_graph, s , node , allocated)

def networkx_subgraph(g : Graph, genres : list[str],sensitivity : float):
    G = nx.Graph()
    #perform dfs until we can't go any further 
    for node in genres:
        G.add_node(node)
        for connection in g.adj_list[node].genres:
            do_ctr_dfs(G,g,node,connection,1,sensitivity)
    return G 

def main():
    #read in graph info
    #GRAPH_INFO_NAME : str = "no_null_entry_normalized.csv"

    #larger data set idk if itll work 
    GRAPH_INFO_NAME = "test_2.csv"

    new_graph = Graph()
    new_graph.read_in_csv(GRAPH_INFO_NAME)

    target_genre :str = "Rock"

    sensitivity : float = 0.1 
    while(sensitivity > 0.03):

        networkx_graph = networkx_subgraph(new_graph,[target_genre],sensitivity)
        #nx.draw(networkx_graph, with_labels=True)
        networkx_graph.nodes[target_genre]['color'] = 'purple'
        networkx_graph.nodes[target_genre]['size'] = 400

        node_colors = ["lightgreen"]*len(networkx_graph.nodes)
        node_sizes = [100]*len(networkx_graph.nodes)
        node_sizes[0]=200
        node_colors[0]="yellow"
        #decrement 
        sensitivity-=0.01

        #render 
        nx.draw(networkx_graph, with_labels=True, node_color=node_colors, arrows=True,node_size=node_sizes,font_size=8,font_color="darkblue")
        plt.savefig(f"graph_{target_genre}_sens{sensitivity}.png", dpi=300, bbox_inches='tight')
        plt.clf()
    
    print("Rendereds completed.")

if __name__ == "__main__":
    main()