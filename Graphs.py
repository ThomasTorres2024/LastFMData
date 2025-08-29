import random 
import pandas as pd 
class Node:

    """name of node"""
    name : str 

    """all of the nodes we are connected to, outgoing adjacency list"""
    genres : list[str]

    """mapping from each genre name to the value of each weight, normalizes weights"""
    val_list : dict[str,float]

    """the total number of nodes"""
    total_count : int 

    """The closest genre to current genre"""
    closest_genre : str 

    def __init__(self, name : str):
        self.name = name  
        self.genres={}
        self.val_list = {}
        self.total_count : int = 0 
        self.closest_genre : str = ""
        self.highest_val : float = 0 

    """Converts specialized CSV format into"""
    def read_in_info(self,genre_links : str, vals : str):
        genre_links_list : list[str] = genre_links.split(",")
        val_entries : list[float] = [float(v) for v in vals.split(",")]
        for i in range(len(genre_links_list)):
            self.genres[genre_links_list[i]]=val_entries[i]
            if(val_entries[i]>self.highest_val):
                self.highest_val=val_entries[i]
                self.closest_genre=genre_links_list[i]

    """Increments genre count"""
    def increment_genre(self, genre : str ) -> None:
        if genre in self.genres:
            self.genres[genre]+=1
        else:
            self.genres[genre]=1 
        self.total_count+=1

    """After reading in each genre from a dataset, we can normalize our outgoing connections"""
    def normalize_genre_vals(self) -> None:
        #account for divide by zero 
        
        if(len(self.genres)!=0):
            for genre in self.genres:
                self.val_list[genre]=self.genres[genre]/self.total_count
                if self.val_list[genre]>self.highest_val:
                    self.highest_val=self.val_list[genre]
                    self.closest_genre=genre

    """Returns the closest genre to our current genre"""
    def get_closest_genre(self) -> str:
        return self.closest_genre

    """Returns the normalized map from str to vals we point to"""
    def get_val_list(self) -> dict[str,float]:
        return self.val_list

    """Returns the genres that our node points to"""
    def get_genres(self) -> dict[str,int]:
        return self.genres 

    """Gets the name of the genre"""
    def get_name(self) -> str:
        return self.name 
    


class Graph:

    """map from str to each genre to count"""
    adj_list : dict[str,Node]
    all_genres : set 

    """Create adjacency list"""
    def __init__(self):
        self.adj_list= {} 
        self.all_genres = set()

    """Turns CSV File into Graph Object"""
    def read_in_csv(self,file_name : str):
        df =  pd.read_csv(file_name)
        names : list[str] = df["genre_name"][1:]
        genres : list[str] = df["assosciates_genres"][1:]
        vals : list[str] = df["vals"][1:]
        
        for i in range(1,len(names)):
            new_node : Node = Node(names[i])
            if(genres[i] and vals[i]):
                self.adj_list[names[i]]=new_node
                new_node.read_in_info(genres[i],vals[i])

        self.all_genres=set(names)

    """Adds node to the graph"""
    def add_node(self,node_new : str):
        if(node_new not in self.all_genres):
            self.adj_list[node_new] = Node(node_new)  
            self.all_genres.add(node_new)

    """When given a list of nodes, we want to compile all of the nodes together and add mutual references 
    to one another to our graph"""
    def add_nodes_mutual(self,list_nodes : list[str]):

        #first ensure each node is in our graph, if not add it 
        self.add_nodes(list_nodes)

        for i in range(len(list_nodes)):
            tag = list_nodes[i] 
            for j in range(len(list_nodes)):
                    if tag and i!=j:
                        self.adj_list[tag].increment_genre(list_nodes[j])


    """Enforces that the sum of the weights of each node is equivalent to one"""
    def normalize_graph(self):
        for node in self.adj_list.values():
            node.normalize_genre_vals()

    """Add node for each genre"""
    def add_nodes(self,list_nodes : list[str]):
        for node in list_nodes:
            if node not in self.all_genres:
                self.adj_list[node]=Node(node)
                self.all_genres.add(node)

    """Returns the adjacency lists"""
    def get_graph(self) -> dict[str,Node]:
        return self.adj_list
    
    """Go through each graph and see its neighbors and counts"""
    def print_graph_counts(self):
        for node in self.adj_list:
            print("*"*20)
            print(f"{node}: ")
            print(self.adj_list[node].get_genres())
            print("*"*20)
    
        """Go through each graph and see its neighbors and counts"""
    def print_graph_percents(self):
        for node in self.adj_list:
            print("*"*20)
            print(f"{node}: ")
            print(self.adj_list[node].get_val_list())
            print("*"*20)
    
    def get_random_highest(self):
        seen : set[Node] = set()
        genres_as_set : list[Node] = list(self.all_genres)
        while(len(seen) < 5):
            new_genre = random.choice(genres_as_set)
            if new_genre not in seen:
                seen.add(new_genre)
                print(f"Most similar genre to {new_genre} is : {self.adj_list[new_genre].get_closest_genre()}")
    



    """Exports a normalized version of the graph where the sum of the weights of the edges in the adjacency of a node sum to 1"""
    def export_graph(self,file_name : str,normalized : bool) -> None:
        out  = [["genre_name","assosciates_genres","vals"]]

        #convert graph into adjacency matrix 

        for node in self.adj_list:
            next_row = [node.strip()]
            assosciates_genres = ""
            vals = ""

            process = self.adj_list[node].get_val_list() 
            if not normalized:
                process=self.adj_list[node].get_genres()
            
            for node in process:
                assosciates_genres+=node.strip()+","
                vals+=str(process[node])+","
            assosciates_genres=assosciates_genres[0:-1]
            vals=vals[0:-1]
            if(len(assosciates_genres)>0 and len(vals)>0):
                next_row.append(assosciates_genres)
                next_row.append(vals)
                out.append(next_row)

        df = pd.DataFrame(out)
        df.to_csv(file_name,index=False,header=False)
         
