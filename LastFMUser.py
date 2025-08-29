import requests
import json
import os
import io 
from PIL import Image,ImageFont,ImageDraw
import asyncio
import aiohttp
from queue import Queue
from datetime import date

import sys 

class LastFMQuery:

    """LastFM API Key"""
    API_KEY : str 

    """User agent"""
    USER_AGENT : str    

    def __init__(self, API_KEY : str, USER_AGENT : str):
        self.API_KEY = API_KEY
        self.URL= 'https://ws.audioscrobbler.com/2.0/'
        self.USER_AGENT=USER_AGENT

        """the top albums of an album, maps count to the total number of albums"""
        self.top_albums : dict = {}

        self.header = {'user-agent' : self.USER_AGENT}

        #map from name of genre to number of times it appears 
        self.genre_counts : dict[str,int] ={}

    """Get proper user data over period of 7 days"""
    def get_weekly_report(self,user_name : str):

        #load top albums 
        self.load_top_x_albums(50, user_name, self.USER_AGENT,"7day") 

        #do analysis on albums and their respective genres 

        #condense into grid of 7x7 albums 

    def album_analysis(self,album_list_ranked :list[dict]):
        pass         
        # for album in album_list_ranked:
        #     self.genre_counts[] 

        #self.genre_counts 
    
    def get_tasks(slf,session,album_list_ranked : list[dict]):
        tasks = []
        for album in album_list_ranked:
            IMAGE_URL : str = album['image'][3]['#text']
            #validate link 
            if IMAGE_URL:
                tasks.append(session.get(IMAGE_URL,ssl=False))
        return tasks

    async def download_images(self,album_list_ranked : list[dict],img_queue : Queue):
        async with aiohttp.ClientSession() as session:

            tasks = self.get_tasks(session,album_list_ranked)
            responses = await asyncio.gather(*tasks)
            for i in range(len(responses)):
                response = responses[i]
                img_queue.put(i)
                with open(f'image_temp/{i}.jpg', 'wb') as f:
                    content = await response.read()
                    f.write(content)

    """Verifies if a given user exists or does not on last.fm"""
    def verify_user(self,user : str) -> bool:
        payload = {
        'api_key': self.API_KEY,
        'user' : user,
        'method': 'user.getInfo',
        'format': 'json',
        } 

        info : dict = self.get_info_lastfm(payload)
        return not('error' in info and info['error']==6)
            

    # """Takes images and generates grid using them"""
    def generate_grid(self, user_name : str, period : str,OUT_DIR : str, debug=False) -> str:  

        #verify that user exists 
        if not(self.verify_user(user_name)):
            return "none"

        #get album from user info
        album_list_ranked=self.load_top_x_albums(50,user_name,period)

        heading_buffer : int = 50 
        side_buffer : int = 1080    
        image_size : int = 300
        buffer : int = 10
        repetitions : int = 7 
        width =  (image_size+buffer)*repetitions+buffer+side_buffer
        height = heading_buffer+(image_size+buffer)*repetitions
        im = Image.new(mode="RGB", size=(width,height))
        #im = Image.new(mode="RGB", size=(310*7+10, 310*7+heading_buffer))

        time_part : str = ""
        if period == "7day":
            time_part="Weekly"
        elif period == "1month":
            time_part="Monthly"

        #text info 
        USER_INFO_STR : str = f"{user_name}'s {time_part} Chart:"
        my_font = ImageFont.truetype("courbd.ttf", 24)
        my_color = (255, 255, 255) # white

        draw = ImageDraw.Draw(im)

        #calculate text dimensions
        bbox = draw.textbbox((0, 0), USER_INFO_STR, font=my_font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        draw.text(((width-text_width)//2,text_height//2), USER_INFO_STR, fill=my_color, font=my_font)

        x,y=10,heading_buffer
        img_queue = Queue()

        #downloads images from server 
        asyncio.run(self.download_images(album_list_ranked,img_queue))

        while not img_queue.empty():
            image = img_queue.get()
            img_name = f"image_temp/{image}.jpg"
            overlay = Image.open(img_name)
            im.paste(overlay,(x,y))

            x+=image_size+buffer
            if(x>=(image_size+buffer)*repetitions):
                x=buffer
                y+=image_size+buffer

        #add text on sidebar at starting position
        img_buffer :int = 30 
        side_bar_text_starting_x : int = buffer+(image_size+buffer)*repetitions
        side_bar_text_starting_y : int = heading_buffer
        side_bar_font = ImageFont.truetype("courbd.ttf", 30)

        for i in range(len(album_list_ranked)):
            album = album_list_ranked[i]
            artist_name = album['artist']['name']
            album_name = album['name']

            if artist_name and album_name:
                ALBUM_STRING : str = f"{artist_name} - {album_name}"
                draw.text((side_bar_text_starting_x,side_bar_text_starting_y),ALBUM_STRING  ,fill=my_color, font=side_bar_font)

            side_bar_text_starting_y+=img_buffer
        
            if (i%(repetitions-1))==0 and i!=0:
                side_bar_text_starting_y+=img_buffer

            #album_name : str = album[] 

        #print(OUT_DIR)

        #save resulting image
        im.save(OUT_DIR) 
        if debug:
            print(f"Image saved to: {OUT_DIR}")
        return OUT_DIR
    
    """Info from LastFM"""
    def get_info_lastfm(self,payload : dict) -> dict:
        payload['format'] = 'json'
        response = requests.get(self.URL, headers=self.header, params=payload)
        info : str = ""
        if response.text: 
            info = json.loads(response.text)
        return info 

    """Loads top artists from user"""
    def load_top_x_albums(self, x : int,user : str,period : str) -> dict:
        payload = {
        'api_key': self.API_KEY,
        'user' : user,
        'method': 'user.getTopAlbums',
        'format': 'json',
        'limit ' : x,
        'period' : period
        } 

        info : dict = self.get_info_lastfm(payload)

        #print(info)

        #turn info from the server into object info 
        self.top_albums[x]=info['topalbums']['album']

        return self.top_albums[x] 
    
    def get_top_user_tags(self, user : str,debug=False) -> dict:

        payload = {
        'api_key': self.API_KEY,
        'user' : user,
        'method': 'user.getTopTags',
        } 

        info : dict = self.get_info_lastfm(payload)

        #print(info)

        # if debug:
        #     print(info)

        #turn info from the server into object info 
        # self.top_albums[x]=info['topalbums']['album']
        # print(len(self.top_albums[x]))

        return info
        #return self.top_albums[x]  

    """Loads top artists from user"""
    def get_weekly_chart(self,user : str,) -> dict:
            payload = {
            'api_key': self.API_KEY,
            'user' : user,
            'method': 'user.getWeeklyChartList',
            'format': 'json',
            } 

            info : dict = self.get_info_lastfm(payload)

            #print(info)
            return info
            # #turn info from the server into object info 
            # self.top_albums[x]=info['topalbums']['album']

            # return self.top_albums[x]  

    def get_artists_by_country(self, user : str,country : str):
        payload = {
        'api_key': self.API_KEY,
        'user' : user,
        'country':country,
        'method': 'geo.getTopArtists',
        'format': 'json',
        } 

        info : dict = self.get_info_lastfm(payload)

        #print(info)
        return info
    
    def top_tag_count(self,user):
        payload = {
        'api_key': self.API_KEY,
        'user' : user,
        'method': 'geo.getTopArtists',
        'format': 'json',
        } 

        info : dict = self.get_info_lastfm(payload)

        #print(info)
        return info



        
def lastfm_get(payload,KEY : str ):
    # define headers and URL
    headers = {'user-agent': "giacier"}
    url = 'https://ws.audioscrobbler.com/2.0/'

    # Add API key and format to the payload
    payload['api_key'] = KEY
    payload['format'] = 'json'

    response = requests.get(url, headers=headers, params=payload)
    return response

def name_generator(USER_NAME : str, PERIOD : str):
    return f"public/img/{USER_NAME}_{PERIOD}_{date.today()}.png"

def main(args : list[str]):
    KEY_FILE : str = "LASTFMAPIKey.txt"
    with open(KEY_FILE) as file:
        API_KEY : str = file.read() 
        USER_AGENT : str = "giacier"
        PERIOD_MONTH : str = "1month"
        PERIOD_WEEK : str = "7day"
        USER_NAME : str = "giacier"

        OUT_DIR_MONTHLY : str = name_generator(USER_NAME,PERIOD_MONTH)
        OUT_DIR_WEEKLY : str = name_generator(USER_NAME,PERIOD_WEEK)

        #create querier object
        my_Querier : LastFMQuery = LastFMQuery(API_KEY,USER_AGENT)
        #my_Querier.get_top_user_tags(USER_NAME,True)
        #my_Querier.top_tag_count(USER_NAME)
        # s=my_Querier.verify_user("qheqwkequklwheqwhke")
        # d=my_Querier.verify_user("giacier")
        
        # print(s)
        # print(d)
        
        #print(OUT_DIR_MONTHLY)

        #tests to verify that 
        #my_Querier.generate_grid("q3oueyhqwklhewhjekwqjkeh",PERIOD,OUT_DIR,debug=False)
        #my_Querier.generate_grid(USER_NAME,PERIOD_MONTH,OUT_DIR_MONTHLY,debug=True)
        my_Querier.generate_grid(USER_NAME,PERIOD_WEEK,OUT_DIR_WEEKLY,debug=False)

        #my_Querier.get_weekly_chart(USER_NAME)
        #my_Querier.get_artists_by_country(USER_AGENT,'sweden')
        #my_Querier.load_top_x_albums(50,USER_AGENT,PERIOD)
        #my_Querier.get_top_user_tags(USER_NAME)
        
        #asyncio.run(my_Querier.download_images(out, Queue()))
    
# if __name__=="__main__":
#     main([])

# Suppress early prints

KEY_FILE : str = "LASTFMAPIKey.txt"
img_name : str = "none"
with open(KEY_FILE) as file:
    API_KEY : str = file.read() 
    USER_AGENT : str = "giacier"
    PERIOD : str = "1month"
    USER_NAME : str = sys.argv[1]


    OUT_DIR : str = name_generator(USER_NAME,PERIOD)

    #create querier object
    my_Querier : LastFMQuery = LastFMQuery(API_KEY,USER_AGENT)
        
    #render image chart and return its name 
    img_name : str = my_Querier.generate_grid(USER_NAME,PERIOD,OUT_DIR,debug=False)
    #we want the dir returned to not include the public part, it is implicit
    print(img_name[7:],end="")
    sys.stdout.flush()
    
    # my_Querier.load_top_x_albums(50,USER_AGENT,PERIOD)
    # my_Querier.get_top_user_tags(USER_NAME)
        
    # asyncio.run(my_Querier.download_images(out, Queue()))