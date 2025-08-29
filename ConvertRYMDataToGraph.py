from Graphs import Node,Graph
import pandas as pd 

def main():
    DIR : str = "rym.csv"
    df = pd.read_csv(DIR)
    OUT_STR : str = "test_2.csv"

    #extract existing genres from lists 
    genres_primary = df["primary_genres"][1:-1]
    #genres_primary = df["primary_genres"][1:-1]
    genres_secondary = df["secondary_genres"][1:-1] 

    my_graph : Graph = Graph()
    #print(genres_primary)
    #feed into graph entry by entry 
    #for i in range(1,5):
    for i in range(1,len(genres_primary)):
        try:
            #genre_list : list[str] = genres_primary[i].split(",")
            genre_list : list[str] = (genres_primary[i]+","+genres_secondary[i]).split(",")
            # my_graph.add_nodes_mutual(genres_primary[i]+genres_secondary[i])
            my_graph.add_nodes_mutual(genre_list)
        except Exception as e:
            print(e)
            print(genres_primary[i])
            

    my_graph.normalize_graph()    
    #my_graph.get_random_highest()
    my_graph.export_graph(OUT_STR,True)


    # my_graph.add_nodes(["Rock","Rock2","ROck3"]) 
    # my_graph.get_graph()["Rock"].increment_genre("Rock2")
    # my_graph.get_graph()["Rock"].increment_genre("ROck3")
    # my_graph.get_graph()["Rock"].increment_genre("ROck3")
    # my_graph.get_graph()["Rock"].increment_genre("ROck3")
    # my_graph.get_graph()["Rock"].increment_genre("ROck3")
    # my_graph.get_graph()["Rock"].increment_genre("ROck3")
    # my_graph.get_graph()["Rock"].normalize_genre_vals()
    # #my_graph.print_graph_status()
    # print(my_graph.get_graph()["Rock"].get_val_list())

if __name__ == "__main__":
    main()