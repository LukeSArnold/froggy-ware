import yt_dlp
import os
from youtubesearchpython import VideosSearch
from engine.conversions import minutes_to_ms
import engine.scrubber as scrubber
import traceback

class YoutubeEngine:
    def __init__(self, log_bool=False):
        self.logging = log_bool

    def within_bounds(self, ms_1, ms_2, allowance):
        """ this class checks to see whether two time stamps are within 10 seconds of eachother """

        difference = abs(ms_1 - ms_2)
        if difference < (allowance * 1000):
            return True
        else:
            return False

    def search_from_list(self, songs):
        """This method takes in a list of dictionaries, where each dictionary consists of song info"""
        song_info = []
        for song in songs:
            artist = song['artist']
            track = song['track']
            track_length = song['duration_ms']
            search_string = "{} {} ".format(track, artist)
            search_depth = 6

            if self.logging:
                print("===========================")
                print(f"Attempting conversion for {track} by {artist}")

            link = self.vet_search_results(track_length, search_string, search_depth)

            if link is None:
                search_string = "{} {} lyrics".format(track, artist)
                link = self.vet_search_results(track_length, search_string, search_depth)

            track = {'link': link}
            for key in song:
                track[key] = song[key]

            song_info.append(track)

        return song_info


    def vet_search_results(self, track_length, search_string, search_depth):
        """searches for corresponding YouTube searches for an input song, if there exists
        an acceptable video, return the link. If there is not an acceptable string, return None"""

        # get all videos from YouTube
        videos_search = VideosSearch(search_string, limit=search_depth)

        link = None

        for index, video in enumerate(videos_search.result()['result']):
            title = video['title']
            video_length = minutes_to_ms(video['duration'])

            if self.logging:
                print("\n----------------------------------")
                print(f"Vetting result {title}")
                print(f"Video length of {title} is {video_length}")

            # music videos occasionally have additional noises, and an intro / outro. This checks to see
            # if a song is a music video, and if it is, impose tighter restrictions on time
            if ('video' in title) and (self.within_bounds(track_length, video_length, 1)):
                if self.logging:
                    print(f"Found result {title} within bounds, converting and returning {title}")

                link = video['link']
                break
            # music videos vetted out, now just see if the result is in acceptable bounds
            if self.within_bounds(track_length, video_length, 5):
                if self.logging:
                    print(f"Found result {title} within bounds, converting and returning {title}")

                link = video['link']
                break

        return link

    def download_track(self, url, artist, track, directory, sam_configuration=False, total_data=None):
        try:
            os.makedirs(directory, exist_ok=True)


            URLS = [url]

            ydl_opts = {
                'format': 'bestaudio/best',
                'cookiefile': os.path.expanduser(
                    '~/.config/yt-dlp/youtube-cookies.txt',
                ),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'm4a',
                }],
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                error_code = ydl.download(URLS)
            
            if self.logging:
                print("...CONVERTED {}.mp3".format(new_file[:-4]))

            os.remove(total_file)
        except Exception as e:
            if self.logging:
                print(f"\n\n=======================")
                print(f"| Something went wrong when converting {url}")
                print(f"| for {track} by {artist}")
                print(f"|-----------------------------")
                print(f"| ERROR INFORMATION: {traceback.format_exc()}")
                print(f"|-----------------------------")
                print(f"| Ignoring song")
                print(f"=======================")
