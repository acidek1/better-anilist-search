import requests
import json
import time


def main():
    mediatoconsole(*askuser())

def request(page, mediatype, mediaformat):
    print(mediatype, mediaformat) 
    url = "https://graphql.anilist.co"
    if mediaformat:
        query = """
            query($page: Int, $type: MediaType, $format: MediaFormat) {
                Page(page: $page, perPage: 50) {
                    media(type: $type, format: $format, sort: SCORE_DESC) {
                        title { romaji }
                        averageScore
                        tags { name rank }
                    }
                }
            }
        """
    else:
        query = """
            query($page: Int, $type: MediaType) {
                Page(page: $page, perPage: 50) {
                    media(type: $type, sort: SCORE_DESC) {
                        title { romaji }
                        averageScore
                        tags { name rank }
                    }
                }
            }
        """
    myobj = {"query" : query, "variables" : {"page": page, "type" : mediatype, "format": mediaformat}}
    data = requests.post(url, json = myobj)
    return data.json()

def mediatoconsole(animetag, percent, mediatype, mediaformat=None):
    print(animetag, percent, mediatype, mediaformat)
    page = 1
    results = []
    while len(results) < 10:
        print(page)
        data = request(page, mediatype, mediaformat)
        print(data.get("errors"))
        if data.get("errors"):
            time.sleep(1)
            continue
        anime_list = data["data"]["Page"]["media"]
        if not anime_list:
            break
        for anime in anime_list:
            print(anime["tags"])
            if any(tag["rank"] >= percent and tag ["name"] == animetag for tag in anime["tags"]):
                print(anime["tags"], "in if")
                results.append(anime)
        page += 1
    for i, anime in enumerate(results[:10], start=1):
        print(anime["tags"])
        print(f"{i}. {anime['title']['romaji']}")
        print(f"Score: {anime["averageScore"]}")
        ftags = [tag for tag in anime["tags"] if tag["rank"] >= percent and tag["name"] == animetag]
        print(", ".join(f"{tag['name']}: {tag['rank']}%" for tag in ftags)) 
        print("---")
        
def askuser():
    animetag = input("What tag u want to look for: ").capitalize() or "Seinen"
    percent = int(input("How accurate in '%' should this tag be: ") or 0) 
    mediatype = input("What type of media would u like to look for: ").upper()
    mediaformat = None
    if mediatype in ["NOVEL", "LNOVEL", "LIGHTNOVEL", "LN", "MANHUA", "MANHWA"]:
        mediaformat = mediatype if mediatype in ["MANHUA", "MANHWA"] else "NOVEL"
        mediatype = "MANGA"
    return animetag, percent, mediatype, mediaformat
main()

        