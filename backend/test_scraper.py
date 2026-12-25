
from app.scraper.wikipedia import scrape_wikipedia


url = "https://en.wikipedia.org/wiki/Machine_learning"

try:
    result = scrape_wikipedia(url)

    print("\n========== SCRAPING SUCCESSFUL ==========")

    print("\nTITLE:")
    print(result["title"])

    print("\nNUMBER OF SECTIONS:")
    print(len(result["sections"]))

    print("\nFIRST THREE SECTIONS:")

    for section in result["sections"][:3]:
        print("\nSECTION:", section["heading"])
        print(section["text"][:500])

    print("\nNUMBER OF LINKS:")
    print(len(result["links"]))

    print("\nTOTAL CHARACTERS:")
    print(len(result["full_text"]))

except Exception as error:
    print("SCRAPING FAILED:", error)
