from db import OWNER, init_db, save_many_plays
from importer import plays_from_json
import glob

json_streamingfiles = glob.glob("my_spotify_data/Streaming_History_Audio_*.json")


def history_converter():
    skipped_episodes = 0
    init_db(OWNER)
    converted_plays = []

    for file_path in json_streamingfiles:
        with open(file_path, "rb") as file: # "rb" reads the raw bytes, the importer decodes them
            plays, skipped = plays_from_json(file.read())

        print(f"File: {file_path}, Data: {len(plays) + skipped}") # to keep track of how much data is occupying each file
        converted_plays += plays
        skipped_episodes += skipped

    saved_tracks = save_many_plays(OWNER, converted_plays)

    print(f"Saved {saved_tracks} new tracks, skipped {skipped_episodes} episodes.")


if __name__ == "__main__": # so importing this file never starts an import by accident
    history_converter()